"""Run independent Blood probes in throwaway packages and stores."""
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .extra_probes import EXTRA_PROBES, LOCATIONS
from .findings import publish, registry
from .fixtures import cases
from .report import render

ROOT = Path(__file__).resolve().parents[1]
PROBES = [
    ("01-linear", "Can a linear ticket go unused?", "linear_not_consumed"),
    ("02-move", "Can a caller read a moved vector?", "use_after_move"),
    ("03-effects", "Can a function write without a Stdio provider?", "service_wiring"),
    ("04-failure", "Does propagation preserve the error offset?", "pass"),
    ("05-arena", "Can a slice escape its arena?", "region_escape_return"),
    ("06-budget", "Can a borrowed sum run with a zero heap budget?", "pass"),
    ("07-utf8", "Does decoding reject a truncated scalar?", "pass"),
    ("08-parallel", "Does pool map match sequential order?", "pass"),
    ("09-visibility", "Is a private function hidden across namespaces?", "unbound_name"),
    ("10-diagnostic", "Does returning text as u64 identify the expression?", "type_mismatch"),
    *EXTRA_PROBES,
]


def doctor():
    versions = []
    for tool, pin in [("blood", "0.0.24"), ("moon", "2.6.9"), ("clang", None)]:
        line = subprocess.check_output([tool, "--version"], text=True, timeout=15).splitlines()[0]
        print(line)
        if pin and pin not in line.split():
            raise SystemExit(f"Expected {tool} {pin}")
        if tool == "clang" and int(re.search(r"version (\d+)", line)[1]) < 16:
            raise SystemExit("Clang 16+ required")
        versions.append(line)
    return versions


def blood(package, *args, allow_failure=False):
    result = subprocess.run(
        ["blood", "--no-color", *args], cwd=package, text=True, timeout=90,
        env={**os.environ, "BLOOD_DB": str(package.parent / "store")},
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    if result.returncode and not allow_failure:
        raise SystemExit(f"blood {args} failed:\n{result.stdout}")
    return result


def test(package):
    output = blood(package, "test").stdout
    if (not re.search(r"\bpassed=[1-9]\d*\b", output)
            or re.search(r"\bfailed=[1-9]\d*\b", output)):
        raise SystemExit(f"No passing tests:\n{output}")


def at_expression(output):
    return re.search(r"src/probe\.blood:2:30\b", output) is not None


def probe(key, question, expected):
    with tempfile.TemporaryDirectory() as tmp:
        package = Path(tmp) / "probe"
        src = package / "src"
        src.mkdir(parents=True)
        (package / "package.blood").write_text('Package { name: "probe" }\n')
        shutil.copy(ROOT / "experiments" / f"{key}.blood", src / "probe.blood")
        if key == "09-visibility":
            shutil.copy(ROOT / "experiments/internal.blood", src)
        result = blood(package, "load", ".", allow_failure=True)
        if result.returncode:
            codes = re.findall(r"\brejected (\w+):", result.stdout)
            observed = ", ".join(codes) or "unexpected failure"
            locations = re.findall(r"(?<![\w.-])src/probe\.blood:([1-9]\d*):([1-9]\d*)\b", result.stdout)
            if result.returncode < 0 or not locations:
                observed = "missing diagnostic location or crash"
            elif key in LOCATIONS and tuple(map(int, locations[0])) != LOCATIONS[key]:
                observed = "wrong location"
            elif key == "10-diagnostic" and not at_expression(result.stdout):
                observed = "wrong location"
        else:
            blood(package, "check")
            blood(package, "lint")
            test(package)
            observed = "pass"
        if observed != expected:
            raise SystemExit(f"{key}: expected {expected}, saw {observed}\n{result.stdout}")
        print(key, observed, flush=True)
        return dict(id=key, question=question, expected=expected, observed=observed,
                    verdict="Supported" if observed == "pass" else "Rejected by design")


def application(mode):
    with tempfile.TemporaryDirectory() as tmp:
        package = Path(tmp) / "app"
        shutil.copytree(ROOT / "applications/log-analyzer", package)
        blood(package, "load", ".")
        test(package)
        if mode == "quickcheck":
            return
        blood(package, "check")
        blood(package, "lint")
        if mode == "check":
            return
        binary = Path(tmp) / "log-analyzer"
        blood(package, "build", "-o", str(binary))
        samples = cases()
        for name, data, output, status in samples:
            result = subprocess.run([binary], input=data, capture_output=True, timeout=15)
            if (result.stdout, result.returncode) != (output, status):
                raise SystemExit(f"{name}: got {result.returncode} {result.stdout[:200]!r} {result.stderr[:200]!r}")
        print(f"CLI: {len(samples)} fixtures passed")
        (ROOT / ".build").mkdir(exist_ok=True)
        shutil.copy2(binary, ROOT / ".build/log-analyzer")


def main(mode):
    versions = doctor()
    if mode == "doctor":
        return
    subprocess.run([sys.executable, "-m", "tests.contract"], check=True, timeout=20)
    application(mode)
    if mode == "quickcheck":
        return
    rows = [probe(*spec) for spec in PROBES]
    host = f"{platform.system()} {platform.machine()}"
    evidence = registry(rows, host, versions[0])
    table = render(rows)
    print(table)
    if mode == "report":
        header = f"# Capability matrix\n\n{host} · " + " · ".join(versions)
        publish(ROOT, header + "\n\n" + table, evidence)


if __name__ == "__main__":
    main(sys.argv[1])

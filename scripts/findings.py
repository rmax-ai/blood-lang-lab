"""Build portable evidence from the same probe results as the matrix."""
import json
import re
import tempfile
from pathlib import Path


def registry(rows, host, compiler):
    findings = []
    seen = set()
    for row in rows:
        key = row["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in seen:
            raise ValueError(f"Invalid or duplicate probe ID: {key}")
        seen.add(key)
        observed = row.get("observed")
        if not observed or not observed.strip() or observed != row["expected"]:
            raise ValueError(f"{key}: missing or unexpected observation: {observed!r}")
        findings.append(dict(id=key, source=f"experiments/{key}.blood",
                             question=row["question"], prediction=row["expected"],
                             observation=observed, verdict=row["verdict"]))
    if not findings:
        raise ValueError("No probe results")
    return dict(schema_version=1, platform=host, compiler=compiler, findings=findings)


def publish(root, matrix, evidence):
    """Stage both files before replacing either. Undo the first rename on error."""
    markdown = root / "MATRIX.md"
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp)
        table = staged / markdown.name
        data = staged / "findings.json"
        table.write_text(matrix, encoding="utf-8")
        data.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        previous = markdown.read_bytes() if markdown.exists() else None
        table.replace(markdown)
        try:
            data.replace(root / data.name)
        except OSError:
            if previous is None:
                markdown.unlink()
            else:
                table.write_bytes(previous)
                table.replace(markdown)
            raise

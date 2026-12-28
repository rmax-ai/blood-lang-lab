"""Offline checks for the Linux quickcheck entry points."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/ci.sh"
WORKFLOW = ROOT / ".github/workflows/quickcheck.yml"


class QuickcheckTests(unittest.TestCase):
    def test_shell(self):
        subprocess.run(["bash", "-n", SCRIPT], check=True)
        lines = SCRIPT.read_text().splitlines()
        self.assertIn("set -euo pipefail", lines)
        self.assertEqual(lines[-5:], [
            "mise trust mise.toml",
            "mise trust toolchains/linux-x86_64/mise.toml",
            "./lab install",
            "./lab doctor",
            "./lab quickcheck",
        ])

    def test_workflow(self):
        # Allow only the reviewed steps and inputs, without a YAML dependency.
        lines = [line for line in WORKFLOW.read_text().splitlines() if line.strip()]
        self.assertRegex(lines[9], r"^      - uses: actions/checkout@[0-9a-f]{40}$")
        self.assertRegex(lines[12], r"^      - uses: jdx/mise-action@[0-9a-f]{40}$")
        self.assertEqual(lines, [
            "name: Linux x86-64 quickcheck",
            "on: [push, pull_request, workflow_dispatch]",
            "permissions:",
            "  contents: read",
            "jobs:",
            "  quickcheck:",
            "    runs-on: ubuntu-24.04",
            "    timeout-minutes: 20",
            "    steps:",
            lines[9],
            "        with:",
            "          persist-credentials: false",
            lines[12],
            "        with:",
            "          install: false",
            "          cache: false",
            "      - run: bash scripts/ci.sh",
        ])

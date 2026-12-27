import tempfile
import unittest
from pathlib import Path

from scripts.findings import registry, publish
from scripts.report import render


class Evidence(unittest.TestCase):
    row = dict(id="01", question="why?", expected="pass", observed="pass", verdict="Supported")

    def test_invalid(self):
        for rows in ([], [self.row]*2, [dict(self.row, observed="")], [dict(self.row, observed="oops")]):
            with self.assertRaises(ValueError):
                registry(rows, "host", "compiler")

    def test_parity(self):
        item = registry([self.row], "host", "compiler")["findings"][0]
        self.assertIn(" | ".join(item[k] for k in ("id", "question", "prediction", "observation", "verdict")),
                      render([self.row]))

    def test_rollback(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "MATRIX.md").write_text("prior")
            (root / "findings.json").mkdir()
            with self.assertRaises(OSError):
                publish(root, "new", {})
            self.assertEqual((root / "MATRIX.md").read_text(), "prior")

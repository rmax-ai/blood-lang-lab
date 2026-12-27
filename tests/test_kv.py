import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.lab import ROOT, blood, test as run_tests


class Journal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        package = Path(tmp.name) / "app"
        shutil.copytree(ROOT / "applications/kv-store", package)
        blood(package, "load", ".")
        run_tests(package)
        blood(package, "check")
        blood(package, "lint")
        cls.binary = package.parent / "kv"
        blood(package, "build", "-o", str(cls.binary))
        (ROOT / ".build").mkdir(exist_ok=True)
        shutil.copy2(cls.binary, ROOT / ".build/kv")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "log"

    def cli(self, *args, status=0, output=b""):
        r = subprocess.run([self.binary, self.path, *args], capture_output=True, timeout=10)
        self.assertEqual((r.returncode, r.stdout), (status, output), r.stderr)

    def test_restart(self):
        self.cli("get", "a", status=3)
        self.cli("put", "a", "1")
        self.cli("put", "b", "2")
        self.cli("put", "a", "three words")
        self.cli("get", "a", output=b"three words\n")
        self.cli("delete", "a")
        self.cli("get", "a", status=3)
        self.cli("get", "b", output=b"2\n")
        self.assertEqual(self.path.read_bytes(), b"P\ta\t1\nP\tb\t2\nP\ta\tthree words\nD\ta\n")

    def test_corruption(self):
        for suffix in (b"P\ta\t2", b"\n", b"bad\n", b"P\ta\tzero\0byte\n", b"P\tb\t\n", b"D\tx\ty\n", b"\xff"):
            original = b"P\ta\t1\n" + suffix
            self.path.write_bytes(original)
            self.cli("get", "a", status=4)
            self.cli("put", "b", "2", status=4)
            self.assertEqual(self.path.read_bytes(), original)

    def test_limits(self):
        for k, v in [("", "v"), ("x"*129, "v"), ("x", "v"*4097), ("a\tb", "v"), ("a", "v\n")]:
            self.cli("put", k, v, status=2)
        self.assertFalse(self.path.exists())
        self.path.mkdir()
        self.cli("put", "x", "y", status=1)

    def test_journal_limit(self):
        full = b"D\ta\n" * 262144
        self.path.write_bytes(full)
        self.cli("put", "x", "y", status=1)
        self.assertEqual(self.path.read_bytes(), full)

    def test_symlink(self):
        target = self.path.with_name("target")
        target.write_bytes(b"P\ta\tb\n")
        self.path.symlink_to(target)
        self.cli("put", "a", "new", status=1)
        self.assertEqual(target.read_bytes(), b"P\ta\tb\n")

    def test_utf8_byte_limits(self):
        key = "é" * 64
        value = "é" * 2048
        self.cli("put", key, value)
        self.cli("put", key + "x", value, status=2)
        self.cli("put", key, value + "x", status=2)
        self.cli("get", key, output=(value + "\n").encode())

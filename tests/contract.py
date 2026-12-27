from scripts.lab import at_expression
from scripts.fixtures import cases
from scripts.report import render

samples = cases()
assert len(samples) >= 6
assert all(isinstance(s, bytes) and isinstance(o, bytes) and isinstance(c, int)
           for _, s, o, c in samples)
row = dict(id="01", question="A|B?", expected="reject", observed="linear_copy", verdict="PASS")
assert "linear_copy" in render([row]) and render([row]).endswith("\n")

assert at_expression(" --> src/probe.blood:2:30 (expr 0)")
assert not at_expression(" --> src/probe.blood:2:300 (expr 0)")

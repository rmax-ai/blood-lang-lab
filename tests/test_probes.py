import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

from scripts import lab


class Probes(unittest.TestCase):
    def test_inventory(self):
        keys, questions, _ = zip(*lab.PROBES)
        self.assertEqual(len(keys), 30)
        self.assertEqual(len(set(questions)), 30)
        self.assertEqual([key[:3] for key in keys], [f"{i:02}-" for i in range(1, 31)])
        self.assertEqual(keys[10:], tuple(f"{i}-probe" for i in range(11, 31)))
        sources = {p.stem: p.read_text() for p in (lab.ROOT / "experiments").glob("[0-9]*.blood")}
        self.assertEqual(set(keys), set(sources))
        self.assertEqual(len(set(sources.values())), 30)
        for start, topic in enumerate(("Ownership", "Effects", "Allocation", "Concurrency")):
            group = lab.PROBES[10 + start * 5:15 + start * 5]
            self.assertEqual({code == "pass" for _, _, code in group}, {True, False})
            for key, question, code in group:
                self.assertIn(f"// {topic}:", sources[key])
                self.assertTrue(question.endswith("?"))
                self.assertEqual(key in lab.LOCATIONS, code != "pass")
                if code == "pass":
                    self.assertIn('test "', sources[key])
                    self.assertIn("assert ", sources[key])

    @patch.object(lab, "blood")
    def test_execution_required(self, run):
        for summary in ("", "passed=0", "bypassed=1", "passed=1 failed=1"):
            with self.subTest(summary=summary), self.assertRaises(SystemExit):
                run.side_effect = [CompletedProcess([], 0, "")] * 3 + [CompletedProcess([], 0, summary)]
                lab.probe(*lab.PROBES[10])
        self.assertEqual(run.call_args.args[1], "test")

    @patch.object(lab, "blood")
    def test_refusal_requires_code_and_position(self, run):
        spec = lab.PROBES[11]
        line, column = lab.LOCATIONS[spec[0]]
        message = f"rejected {spec[2]}:\n --> src/probe.blood:{line}:{column}"
        for status, output in [
            (-11, message), (1, message + "0"), (1, message.replace("probe.", "other.")),
            (1, message.replace(spec[2], "wrong")), (1, message.splitlines()[0]),
            (1, message + "\nrejected another:"),
        ]:
            with self.subTest(output=output), self.assertRaises(SystemExit):
                run.return_value = CompletedProcess([], status, output)
                lab.probe(*spec)
        run.return_value = CompletedProcess([], 1, message)
        self.assertEqual(lab.probe(*spec)["observed"], spec[2])

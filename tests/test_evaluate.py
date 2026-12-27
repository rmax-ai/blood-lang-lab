import unittest

from scripts.evaluate import summarize, trials


class Pilot(unittest.TestCase):
    def setUp(self):
        self.design = list(trials())
        self.rows = [dict(id=t["id"], source="synthetic", plan_sha256=t["plan_sha256"])
                     for t in self.design if t["arm"] == "no_skill"]

    def test_matched(self):
        self.assertEqual(len({t["id"] for t in self.design}), 8)
        for task in ("runs", "gap"):
            block = [t for t in self.design if t["task"] == task]
            self.assertEqual({t["arm"] for t in block},
                             {"no_skill", "upstream", "workspace", "evidence_enriched"})
            self.assertEqual([len(t["context"]) for t in block], [0, 1, 2, 3])
            for field in ("inputs", "prompt", "model", "scoring", "grader", "plan_sha256"):
                self.assertTrue(block[0][field])
                self.assertTrue(all(t[field] == block[0][field] for t in block))

    def test_rates_and_costs(self):
        a, b = self.rows
        a.update(first_compile=False, correctness=True, elapsed_ms=120, tokens=100)
        b.update(first_compile=True, correctness=False, elapsed_ms=80, tokens=50)
        report = summarize(self.rows)
        self.assertEqual(report["source"], "synthetic")
        arm = report["arms"]["no_skill"]
        self.assertEqual(arm["first_compile"]["mean"], 0.5)
        self.assertEqual(arm["correctness"]["mean"], 0.5)
        self.assertEqual(arm["recovery"], dict(n=1, missing=0, mean=1))
        self.assertEqual(arm["elapsed_ms"]["mean"], 100)
        self.assertEqual(arm["tokens"]["mean"], 75)
        a.update(correctness=False)
        self.assertEqual(summarize(self.rows)["arms"]["no_skill"]["recovery"]["mean"], 0)

    def test_missing(self):
        row = dict(self.rows[0], first_compile=False, correctness=None, tokens=0)
        arms = summarize([row])["arms"]
        self.assertEqual(arms["upstream"]["missing"], 2)
        self.assertEqual(arms["no_skill"]["missing"], 1)
        for field in ("recovery", "correctness", "elapsed_ms"):
            self.assertEqual(arms["no_skill"][field], dict(n=0, missing=1, mean=None))
        self.assertEqual(arms["no_skill"]["tokens"]["mean"], 0)
        self.assertIsNone(summarize([])["arms"]["workspace"]["first_compile"]["mean"])

    def test_reject_invalid_or_mixed_runs(self):
        for change in (dict(source="measured"), dict(source=None), dict(id="unknown"),
                       dict(plan_sha256="old"), dict(tokens=-1), dict(elapsed_ms=True),
                       dict(correctness="false"), dict(first_compile=0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                summarize([dict(self.rows[0], **change)])
        with self.assertRaises(ValueError):
            summarize(self.rows * 2)

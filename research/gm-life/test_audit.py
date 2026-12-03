from copy import deepcopy
import json
import unittest

from certificate import check
from elac_tm import verify
from exact import solve
from orbit_finite import decide


class Audit(unittest.TestCase):
    def model(self):
        return {"T": {"d": "e", "e": "h", "h": "h"}, "H": ["h"],
                "V": {"d": 1, "e": 1, "h": 0}, "c": "1/2"}

    def test_convergence_without_global_contraction_or_safety(self):
        m = self.model()
        self.assertFalse(verify(m)["model_verified"])
        result = decide(m, "d")
        self.assertEqual(result["transient"], ["d", "e"])
        self.assertEqual(result["cycle"], ["h"])
        self.assertTrue(result["model_elac"])
        self.assertFalse(result["model_elmsc"])
        self.assertEqual(result["clinical_elac"], "?")
        self.assertTrue(decide(m, "h")["model_elmsc"])

    def test_unhealthy_cycle_and_escape(self):
        m = self.model()
        m["T"]["e"] = "d"
        self.assertFalse(decide(m, "d")["model_elac"])
        m["T"]["e"] = "off_model"
        with self.assertRaises(ValueError):
            decide(m, "d")

    def test_report_replay_across_serialization(self):
        m = self.model()
        m["T"]["e"] = "e"
        xs = [{"parts": ["A"], "model": m}]
        r = solve(xs)
        self.assertEqual(r["rows"][0]["counterexamples"], ["d", "e"])
        self.assertTrue(check(json.loads(json.dumps(xs, sort_keys=True)), r))

    def test_report_full_replay_and_ties(self):
        m = self.model()
        m["T"]["d"] = "h"
        xs = [{"parts": [part], "model": m} for part in ("A", "B")]
        report = solve(xs)
        self.assertEqual(len(report["best"]), 2)
        self.assertTrue(check(xs, report))
        for key, value in (("model_verified", False), ("counterexamples", ["d"]),
                           ("size", True), ("clinical_status", "yes")):
            tampered = deepcopy(report)
            tampered["rows"][0][key] = value
            with self.assertRaises(ValueError):
                check(xs, tampered)
        xs[0]["parts"] = ["A", "A"]
        with self.assertRaises(ValueError):
            check(xs, report)

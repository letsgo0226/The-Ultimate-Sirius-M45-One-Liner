import copy
import itertools
import pathlib
import random
import unittest

from schema import load, validate
from tree import prove
from verify import evaluate, verify

HERE = pathlib.Path(__file__).parent


class TruthTreeTests(unittest.TestCase):
    def cases(self, stem):
        return load(HERE / "examples" / (stem + ".json"))

    def test_three_philosophy_cases(self):
        for name, status in [
            ("love_ethics", "valid"),
            ("uncertainty_not_absence", "invalid"),
            ("minority_safety", "valid"),
        ]:
            case = self.cases(name)
            cert = prove(case)
            with self.subTest(name=name):
                self.assertEqual(cert["status"], status)
                self.assertTrue(verify(case, cert))
        case = self.cases("uncertainty_not_absence")
        self.assertEqual(prove(case)["countermodel"], {"KnownLegitimate": False, "Legitimate": True})

    def test_forged_early_close(self):
        case = self.cases("love_ethics")
        c = prove(case)
        for forged in ({"close": "conclusion"}, {"close": "premise", "index": 0},
                       {"close": "premise", "index": True}):
            self.assertFalse(verify(case, {**c, "tree": forged}))

    def test_incomplete_or_mislabeled_branches(self):
        case = self.cases("love_ethics")
        c = prove(case)
        bad = copy.deepcopy(c)
        del bad["tree"]["true"]
        self.assertFalse(verify(case, bad))
        bad = copy.deepcopy(c)
        bad["tree"]["atom"] = "SomeOtherAtom"
        self.assertFalse(verify(case, bad))

    def test_tamper_premises_or_witness(self):
        case = self.cases("uncertainty_not_absence")
        c = prove(case)
        self.assertFalse(verify({**case, "premises": []}, c))
        for bad in (
            {"KnownLegitimate": True, "Legitimate": True},
            {"KnownLegitimate": 0, "Legitimate": True},
            {"Legitimate": True},
            {"KnownLegitimate": False, "Legitimate": True, "Unused": True},
        ):
            self.assertFalse(verify(case, {**c, "countermodel": bad}))

    def test_vacuous_closure_is_not_premise_truth(self):
        for case, expected in [
            ({"premises": [False], "conclusion": False}, "valid"),
            ({"premises": [], "conclusion": True}, "valid"),
            ({"premises": [], "conclusion": False}, "invalid"),
            ({"premises": [["or", "X", ["not", "X"]]], "conclusion": "X"}, "invalid"),
        ]:
            c = prove(case)
            self.assertEqual(c["status"], expected)
            self.assertTrue(verify(case,c))

    def test_input_bounds_and_connectives(self):
        deep = "A"
        for _ in range(25):
            deep = ["not", deep]
        for case in (
            {"premises": list("ABCDEFGHI"), "conclusion": True},
            {"premises": [1], "conclusion": True},
            {"premises": [["implies", "A"]], "conclusion": True},
            {"premises": [], "conclusion": deep},
        ):
            with self.assertRaises(ValueError):
                prove(case)

    def test_bounded_crosscheck_against_classical_truth_table(self):
        rng = random.Random(444)
        leaves = ("A", "B", "C", "D", True, False)

        def formula(depth):
            if depth <= 0 or rng.random() < 0.35:
                return rng.choice(leaves)
            op = rng.choice(("not", "and", "or", "implies"))
            return [op] + [formula(depth - 1) for _ in range(1 + (op != "not"))]

        for _ in range(300):
            case = {"premises": [formula(3), formula(3)], "conclusion": formula(3)}
            keys = validate(case)
            vals = [dict(zip(keys, values)) for values in itertools.product((False, True), repeat=len(keys))]
            is_valid = all(
                not all(evaluate(p, d) for p in case["premises"]) or evaluate(case["conclusion"], d)
                for d in vals
            )
            c = prove(case)
            self.assertEqual(c["status"] == "valid", is_valid)
            self.assertTrue(verify(case, c))


if __name__ == "__main__":
    unittest.main()

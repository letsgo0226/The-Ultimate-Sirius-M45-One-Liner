import itertools
import unittest

from mirror import REVIEW_REQUIREMENTS, reconcile


class TestMirrorReview(unittest.TestCase):
    def test_iterates_without_treating_hits_as_reviews(self):
        def discover(gaps, known):
            self.assertIn("population", gaps)
            return ["PMID:2", "PMID:1"] if not known else ["PMID:1"]

        report = reconcile([], discover)
        self.assertEqual(report["history"][0]["new_provenance"], ["PMID:1", "PMID:2"])
        self.assertEqual(report["unreviewed_provenance"], ["PMID:1", "PMID:2"])
        self.assertEqual(report["gaps"], list(REVIEW_REQUIREMENTS))
        self.assertEqual(len(report["history"]), 2)
        self.assertEqual(report["stop"], "no new provenance or reviews")

    def test_withdrawal_reopens_gap_after_prior_coverage(self):
        reviewed = [(k, "DOI:example", "accepted") for k in REVIEW_REQUIREMENTS]
        called = []
        report = reconcile(
            [reviewed, [("population", "DOI:example", "withdrawn")]],
            lambda gaps, known: called.append(gaps) or (),
        )
        self.assertFalse(report["history"][0]["gaps"])
        self.assertEqual(report["gaps"], ["population"])
        self.assertEqual(called[0], ("population",))
        change = report["history"][1]["changes"][0]
        self.assertEqual((change["previous"], change["status"]), ("accepted", "withdrawn"))
        self.assertEqual(report["clinical_elac"], "?")

    def test_global_retraction_masks_all_uses_but_not_other_sources(self):
        reviewed = [(k, "PMID:1", "accepted") for k in REVIEW_REQUIREMENTS]
        reviewed.append(("followup", "PMID:2", "accepted"))
        report = reconcile([reviewed, [("*", "PMID:1", "withdrawn")]], lambda *_: ())
        self.assertEqual(report["gaps"], [k for k in REVIEW_REQUIREMENTS if k != "followup"])
        self.assertEqual(report["clinical_elac"], "?")

    def test_rejected_and_unresolved_do_not_cover(self):
        report = reconcile([[("followup", "PMID:1", "rejected"),
                             ("followup", "PMID:2", "unresolved")]], lambda *_: ())
        self.assertIn("followup", report["gaps"])
        self.assertEqual(report["clinical_elmsc"], "?")

    def test_coverage_still_unknown(self):
        report = reconcile([[(k, "PMID:1", "accepted") for k in REVIEW_REQUIREMENTS]],
                           lambda *_: self.fail("no gaps to search"))
        self.assertEqual(report["gaps"], [])
        self.assertEqual(report["clinical_status"], "unknown")

    def test_rejects_overflow_and_malformed_data(self):
        with self.assertRaisesRegex(ValueError, "discovery batch budget"):
            reconcile([], lambda *_: itertools.repeat("PMID:1"))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            reconcile([[("population", "PMID:1", "accepted")] * 2], lambda *_: ())
        with self.assertRaisesRegex(ValueError, "identifier"):
            reconcile([], lambda *_: [" "])
        with self.assertRaisesRegex(ValueError, "iterable"):
            reconcile([], lambda *_: "PMID:1")

    def test_limit(self):
        report = reconcile([], lambda *_: iter(["PMID:1"]), limit=1)
        self.assertEqual(report["stop"], "round budget exhausted")

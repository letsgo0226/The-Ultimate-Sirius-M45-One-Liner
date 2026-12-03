import copy, unittest
from certificate import present, verify_trace_flags,ROOT
from peace_simulator import problem
from optimizer import load_json
class ReceiptTests(unittest.TestCase):
    def test_verified_fixture_and_mutation(self):
        p=problem(); r=present(ROOT,p)
        self.assertEqual(r["resource_usage"]["transitions"],54)
        self.assertTrue(verify_trace_flags(p,r))
        s=copy.deepcopy(r);s["transition_trace"]["baseline"][0][4]=257
        self.assertFalse(verify_trace_flags(p,s))
        s=copy.deepcopy(r);s["transition_trace"].pop("baseline")
        self.assertFalse(verify_trace_flags(p,s))
    def test_sdg_exact_mapping(self):
        raw=load_json(ROOT/"sources/sdg_framework_2026.json")
        mapping=raw["goal_target_indicator"]
        self.assertEqual(len(mapping),17)
        self.assertEqual(sum(map(len,mapping.values())),169)
        self.assertEqual(len(raw["unsd_indicator_codes"]),251)
        self.assertEqual(raw["counts"]["unique_framework_indicators"],234)
        self.assertNotEqual(raw["unsd_indicator_codes"]["13.2.1"],raw["unsd_indicator_codes"]["13.b.1"])

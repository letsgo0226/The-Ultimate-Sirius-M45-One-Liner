import copy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from independent import verify_certificate
from operators import IDS, exact_trace, score_events
from search import PROFILES, WEIGHTS, features, solve


class EjectFraudTests(unittest.TestCase):
    def test_bounded_complete_same_audible_window(self):
        cert = solve()
        self.assertEqual(len(IDS), 15)
        self.assertEqual({i.split("/")[0] for i in IDS},
                         {"prime-sqrt","golden-rotation","complex-field","log-spiral","recursive-grammar"})
        self.assertEqual(cert["evaluated"], cert["count"])
        for identifier in IDS:
            trace = exact_trace(identifier)
            self.assertEqual(len(trace), 32)
            self.assertTrue(all(type(v) is int and 0<=v<4096 for v in trace))
            notes = score_events(identifier)
            self.assertEqual(len(notes), len(trace))
            self.assertTrue(all(60<=p<=76 and 1<=d<=3 for p,d in notes))
        self.assertTrue(verify_certificate(cert))

    def test_all_profiles_and_weights_recompute(self):
        for profile in PROFILES:
            for weights in WEIGHTS:
                with self.subTest(profile=profile,weights=weights):
                    self.assertTrue(verify_certificate(solve(weights,profile)))

    def test_no_feasible_differs_from_unknown(self):
        impossible = solve(profile="infeasible")
        partial = solve(profile="infeasible",max_candidates=14)
        self.assertEqual(impossible["status"],"no-feasible")
        self.assertEqual(partial["status"],"unknown")
        for cert in (impossible,partial):
            self.assertTrue(verify_certificate(cert))
            self.assertNotIn("upper_bound",cert)
        partial["status"] = "no-feasible"
        self.assertFalse(verify_certificate(partial))

    def test_exact_boundary_and_sensitivity(self):
        self.assertEqual(solve()["maximizers"],["golden-rotation/2"])
        self.assertEqual(solve("bytes-only")["maximizers"],["prime-sqrt/0"])
        self.assertEqual(solve("bytes-only","low-memory")["maximizers"],["golden-rotation/2"])
        result = solve("tie-audit")
        self.assertEqual(result["maximizers"],["prime-sqrt/0","golden-rotation/2"])
        self.assertEqual(result["upper_bound"],"159781/19821648")
        self.assertEqual(result["delta"],"0")
        self.assertTrue(verify_certificate(result))
        result["maximizers"].pop()
        self.assertFalse(verify_certificate(result))

    def test_features_do_not_accept_an_index_or_label(self):
        repeated = ((60,1),)*32
        self.assertEqual(features(repeated)[2],Fraction(1,29))
        mixed = tuple((60+i%8,1+i%3) for i in range(32))
        self.assertGreater(features(mixed)[2],features(repeated)[2])
        self.assertEqual(features(tuple(repeated)),features(repeated))

    def test_tamper_candidates_proxies_bound_and_frontier(self):
        baseline = solve()
        mutations = (
            lambda c:c["rows"].pop(),
            lambda c:c["rows"][0].update(score_sha256="0"*64),
            lambda c:c["rows"][7].update(E="1"),
            lambda c:c["rows"][1].update(L=True),
            lambda c:c["rows"][1].update(operator='["made-up",[0]]'),
            lambda c:c.update(upper_bound="1"),
            lambda c:c.update(delta="1"),
            lambda c:c.update(maximizers=["prime-sqrt/0"]),
            lambda c:c["frontier"].append("recursive-grammar/0"),
            lambda c:c["frontier"].pop(),
            lambda c:c.update(alpha_beta=["0","0"]),
        )
        for mutate in mutations:
            t=copy.deepcopy(baseline)
            mutate(t)
            self.assertFalse(verify_certificate(t))

    def test_custom_bounds_and_rational_canonicalization(self):
        c=solve(caps=(18,386,6),alpha_beta=("0002/4","0"))
        self.assertEqual(c["alpha_beta"],["1/2","0"])
        self.assertEqual(c["caps"],[18,386,6])
        self.assertEqual(set(c["objectives"]),{f"prime-sqrt/{i}" for i in range(3)})
        self.assertTrue(verify_certificate(c))
        for knobs in ({"max_candidates":16},{"caps":(1,2,-1)},{"alpha_beta":("-1","0")},
                      {"alpha_beta":("0.5","1")},{"alpha_beta":[True,"1"]}):
            with self.assertRaises(ValueError):
                solve(**knobs)

    def test_cli_round_trip_reject_duplicate_fields(self):
        here=Path(__file__).parent
        with tempfile.TemporaryDirectory() as tmp:
            cert=Path(tmp)/"result.json"
            cmd=[sys.executable,"-B",str(here/"search.py"),"--weights","tie-audit"]
            report=subprocess.check_output(cmd)
            cert.write_bytes(report)
            check=[sys.executable,"-B",str(here/"independent.py"),str(cert)]
            self.assertEqual(subprocess.check_output(check).strip(),b"verified")
            cert.write_text(json.dumps(json.loads(report))[:-1]+',"status":"optimal-within-grammar"}')
            self.assertEqual(subprocess.run(check,capture_output=True).returncode,1)


if __name__=="__main__":
    unittest.main()

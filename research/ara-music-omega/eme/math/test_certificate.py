import copy
from fractions import Fraction
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from certificate import make_certificate, verify_certificate
from independent import verify_certificate as independent_verify
from audibility import beat_code


class CertificateTest(unittest.TestCase):
    def test_exact_at_zero_and_sharp_tail(self):
        cert = make_certificate(["0"], 4, digits=5)
        self.assertEqual(cert["first_primes"], [2,3,5,7])
        self.assertEqual(cert["weight_sum"], "15/16")
        self.assertEqual(cert["analytic_complex_tail"], "1/16")
        self.assertEqual(cert["samples"][0]["partial"], [[93750,93750], [0,0]])
        self.assertEqual(cert["samples"][0]["limit"], [[87500,100000], [-6250,6250]])
        self.assertTrue(independent_verify(cert))
        self.assertIs(independent_verify, verify_certificate)

    def test_empty_finite_sum(self):
        cert = make_certificate(["0","1/7"],0,digits=2)
        self.assertEqual([row["partial"] for row in cert["samples"]], [[[0,0],[0,0]]]*2)
        self.assertTrue(verify_certificate(cert))

    def test_odd_even_against_negative_time(self):
        cert = make_certificate(["1/3","-1/3"],12, digits=10)
        a,b = cert["samples"]
        self.assertEqual(a["partial"][0],b["partial"][0])
        self.assertEqual(a["partial"][1],[-b["partial"][1][1],-b["partial"][1][0]])
        self.assertTrue(verify_certificate(cert))

    def test_all_limits_precision_and_bounds(self):
        times = ["-1000000", "1000000", "1/999999999999999999999999", "-27/89", "0", "518091/9923"]
        for n,d in [(1,2),(12,8),(64,12)]:
            c = make_certificate(times,n,d)
            self.assertTrue(verify_certificate(c))
            self.assertEqual(Fraction(c["weight_sum"])+Fraction(c["analytic_complex_tail"]),1)
            for row in c["samples"]:
                for lo,hi in row["partial"]:
                    self.assertLessEqual(hi-lo,2)

    def test_refuses_forged_claims(self):
        cert = make_certificate(["1/17"],16)
        variants = [
            lambda c: c.update(analytic_complex_tail="1/131072"),
            lambda c: c.update(weight_sum="1"),
            lambda c: c["first_primes"].__setitem__(1,5),
            lambda c: c["weights"].reverse(),
            lambda c: c["samples"][0].update(partial=[[0,0],[0,0]]),
            lambda c: c["samples"][0].update(limit=[[0,0],[0,0]]),
            lambda c: c["samples"][0].update(t="2/34"),
            lambda c: c["samples"].append(c["samples"][0]),
            lambda c: c.update(N=True),
        ]
        for f in variants:
            obj = copy.deepcopy(cert)
            f(obj)
            self.assertFalse(verify_certificate(obj))

    def test_resource_caps(self):
        for times,n,d in [([0],65,8),([0],-1,8),([True],16,8),([0.1],16,8),
                          (["1/3","2/6"],16,8),([0],16,99),([1000001],16,8),
                          (list(range(25)),16,8)]:
            with self.assertRaises(ValueError):
                make_certificate(times,n,d)

    def test_cli_verify(self):
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("certificate.py"))]
        data = subprocess.check_output(cmd+["make","8","0","2/5","7/9","--digits","8"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"receipt.json"
            path.write_bytes(data)
            self.assertEqual(subprocess.check_output(cmd+["verify",str(path)]).strip(),b"verified")
            forged = json.loads(data)
            forged["analytic_complex_tail"]="0"
            path.write_text(json.dumps(forged))
            self.assertEqual(subprocess.run(cmd+["verify",str(path)],capture_output=True).returncode,1)

    def test_variable_length_injection_and_boundaries(self):
        codes = [beat_code(n) for n in range(1024)]
        self.assertEqual(len(set(codes)),len(codes))
        self.assertLess(len(codes[0]),len(codes[-1]))
        for seq in codes:
            self.assertEqual(seq[:4],(1,0,0,0))
            self.assertEqual(seq[-4:],(1,1,1,0))
            self.assertNotIn((1,1,1,0),[seq[i:i+4] for i in range(4,len(seq)-4,4)])


if __name__ == "__main__":
    unittest.main()

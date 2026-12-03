import copy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from optimize import optimize
from verify import audit, decode


class ProofTests(unittest.TestCase):
    def test_ties_and_no_lost_minimizer(self):
        data = b"aaaa"
        cert = optimize(data, ["0"] * 4)
        self.assertEqual([r["label"] for r in cert["minimizers"]], ["L", "P/1", "P/2", "R"])
        self.assertEqual(audit(data, cert), "verified")
        cert["minimizers"].pop()
        self.assertEqual(audit(data, cert), "invalid")

    def test_period_is_not_always_shortest_program(self):
        self.assertEqual(optimize(b"abab", ["1", "0", "0", "0"])["minimizers"][0]["label"], "L")
        self.assertEqual(optimize(b"abcd"*32, ["1", "0", "0", "0"])["minimizers"][0]["label"], "P/4")
        self.assertEqual(optimize(b"a"*40 + b"b"*40, ["1", "0", "0", "0"])["minimizers"][0]["label"], "R")

    def test_exact_rational_and_constant_quality(self):
        cert = optimize(b"a", ["1/3", "2/3", "1/10", "17/3"])
        self.assertEqual(cert["minimum"], "83/30")
        self.assertEqual(audit(b"a", cert), "verified")

    def test_arbitrary_bytes_and_zero(self):
        for w in (b"", bytes(range(256)), bytes(range(256))*31, "音樂 🎵".encode(), b"\xff\x80\0"):
            with self.subTest(length=len(w)):
                report = optimize(w)
                self.assertEqual(audit(w, report), "verified")
                for p in report["minimizers"]:
                    self.assertEqual(decode(bytes.fromhex(p["program_hex"])), w)

    def test_tampered_receipts(self):
        w = b"ab" * 20
        cert = optimize(w)
        for field, val in (("lower_bound", "-1"), ("target_sha256", "0"*64),
                           ("candidate_count", True), ("minimum", "1"), ("language", "wrong")):
            c = dict(cert, **{field: val})
            self.assertEqual(audit(w, c), "invalid")
        c = copy.deepcopy(cert)
        c["minimizers"][0]["program_hex"] = (b"L\0\0\0(" + w).hex()  # feasible but suboptimal
        self.assertEqual(audit(w, c), "invalid")
        self.assertEqual(audit(w + b"x", cert), "invalid")

    def test_decoder_rejects_bad_grammar(self):
        for p in (b"", b"L", b"L\0\0\0\1", b"Z\0\0\0\0", b"P\0\0\0\1\0\0\0\1a",
                  b"R\0\0\0\1a\0\0\0\0", b"R\0\0\0\2a\0\0\0\1a\0\0\0\1"):
            with self.subTest(p=p), self.assertRaises(ValueError):
                decode(p)

    def test_scope_cap(self):
        within, beyond = b"z"*65536, b"z"*65537
        report = optimize(within, ["0"]*4)
        self.assertEqual(audit(within, report), "verified")
        self.assertEqual(audit(beyond, optimize(beyond)), "unknown")
        self.assertEqual(audit(beyond, optimize(within)), "invalid")

    def test_exhaustive_small_family(self):
        u = lambda x: x.to_bytes(4, "big")
        # Independently generate every canonical candidate with binary outputs of length <= 4.
        words = [bytes(x) for n in range(5) for x in product(range(2), repeat=n)]
        candidates = []
        for w in words:
            candidates.append((b"L"+u(len(w))+w, 1, len(w)))
            if 1 <= len(w) <= 2:
                for q in range(2, 4//len(w)+1):
                    candidates.append((b"P"+u(len(w))+u(q)+w, len(w)+1, len(w)+len(w)*q+q))
        for r in range(1, 5):
            for counts in product(range(1,5), repeat=r):
                n = sum(counts)
                if n <= 4:
                    for initial in range(2):
                        p = b"R"+u(r)+b"".join(bytes(((initial+i)%2,))+u(c) for i,c in enumerate(counts))
                        candidates.append((p, 5, n+5*r))
        for w in words:
            expected = {p.hex() for p, _, _ in candidates if decode(p) == w}
            report = optimize(w, ["0"]*4)
            self.assertEqual({x["program_hex"] for x in report["minimizers"]}, expected)
            self.assertEqual(audit(w, report), "verified")
            cost_expected = min(Fraction(len(p)) + Fraction(m,3) + Fraction(c,5)
                                for p,m,c in candidates if decode(p) == w)
            self.assertEqual(Fraction(optimize(w, ["1","1/3","1/5","0"])["minimum"]), cost_expected)

    def test_cli_and_replay(self):
        path = Path(__file__).parent
        w = b"ab" * 75 + b"\xff\x00"
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp)/"raw"
            cert = Path(temp)/"receipt.json"
            target.write_bytes(w)
            cert.write_bytes(subprocess.check_output([sys.executable, str(path/"optimize.py"), str(target)]))
            check = [sys.executable, str(path/"verify.py"), str(target), str(cert)]
            self.assertEqual(subprocess.check_output(check).strip(), b"verified")
            self.assertEqual(subprocess.check_output(check+["--replay"]), w)
            faulty = json.loads(cert.read_bytes())
            faulty["minimum"] = "0"
            cert.write_text(json.dumps(faulty), encoding="utf-8")
            self.assertEqual(subprocess.run(check, capture_output=True).returncode, 1)
            target.write_bytes(b"z"*65537)
            cert.write_bytes(subprocess.check_output([sys.executable, str(path/"optimize.py"), str(target)]))
            self.assertEqual(subprocess.run(check, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()

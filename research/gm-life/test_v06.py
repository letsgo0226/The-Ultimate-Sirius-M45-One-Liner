import unittest,subprocess,sys
from pathlib import Path
from exact import solve
from certificate import check
from mirror import iterate
class V06(unittest.TestCase):
    def test_quine(self):
        p=Path(__file__).with_name("quine.py")
        self.assertEqual(subprocess.check_output([sys.executable,str(p)]),p.read_bytes())
    def test_cert(self):
        x=[{"parts":["synthetic"],"model":{"V":{"h":0,"d":1},"T":{"h":"h","d":"h"},"H":["h"],"c":"1/2"}}]
        r=solve(x);self.assertTrue(check(x,r))
        r["best"]=[]
        with self.assertRaises(ValueError):check(x,r)
    def test_gap(self):
        self.assertEqual(len(iterate({})["history"][0]["gaps"]),6)

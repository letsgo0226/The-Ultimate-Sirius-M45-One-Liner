import unittest
from exact import G,D,E,B,trace,solve
class Exact(unittest.TestCase):
    def test_bytes(self):
        for b in (b"",bytes(range(256)),b"abc"):
            self.assertEqual(D(G(b)),b)
    def test_invalid(self):
        with self.assertRaises(ValueError): D(2)
    def test_json(self):
        self.assertEqual(B(E({"b":1,"a":2})),{"a":2,"b":1})
    def test_search(self):
        m={"V":{"h":0,"d":1},"T":{"h":"h","d":"h"},"H":["h"],"c":"1/2"}
        self.assertTrue(trace(m,"d",3)["restored"])
        x={"parts":["A"],"model":m}
        y={"parts":["A","B"],"model":m}
        self.assertEqual(solve([x,y])["best"],[hex(E(x))])
        m["T"]["d"]="d"
        self.assertEqual(solve([x])["best"],[])

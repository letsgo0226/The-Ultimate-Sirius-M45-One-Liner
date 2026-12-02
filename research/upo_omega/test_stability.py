import unittest
from itertools import product
from stability import audit,repair
class Stability(unittest.TestCase):
    def test_exhaustive(self):
        n=feasible=0
        for f in product(range(3),repeat=3):
            for g in product((False,True),repeat=3):
                r=repair(f,g);n+=1
                if r is None:self.assertFalse(audit(f,g)[0])
                else:
                    feasible+=1
                    self.assertEqual(repair(r,g),r)
                    self.assertTrue(all(x is not None for x in audit(r,g)[1]))
        self.assertEqual((n,feasible),(216,91))

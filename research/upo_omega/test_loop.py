import unittest
from itertools import product
from loop import trace,verify
class Tests(unittest.TestCase):
    def test_fixed(self): self.assertEqual(trace([1,1],[True,True],0,2),{'status':'fixed','path':[0,1]})
    def test_cycle(self): self.assertEqual(trace([1,0],[True,True],0,2)['status'],'cycle')
    def test_blocked(self): self.assertEqual(trace([1,1],[True,False],0,2)['status'],'blocked')
    def test_budget(self): self.assertEqual(trace([1,1],[True,True],0,0)['status'],'budget')
    def test_tamper(self): self.assertFalse(verify([0],[True],0,1,{'status':'fixed','path':[0,0]}))
    def test_exhaustive(self):
        for t in product(range(3),repeat=3):
            for g in product((False,True),repeat=3):
                for s in range(3):
                    r=trace(t,g,s,3)
                    self.assertNotEqual(r['status'],'budget')
                    self.assertTrue(verify(t,g,s,3,r))
                    if r['status']=='fixed': self.assertTrue(g[r['path'][-1]] and t[r['path'][-1]]==r['path'][-1])

import unittest
from gap import analyze
from itertools import product
class Tests(unittest.TestCase):
    def test_conflict(self):
        r=analyze(1,[True],{}, {'a':set(),'b':set()});self.assertEqual(r['cores'],[('a',),('b',)]);self.assertEqual(r['repairs'],[('a','b')])
    def test_hard(self):self.assertTrue(analyze(1,[True],{'rights':set()},{})['hard_infeasible'])
    def test_feasible(self):self.assertEqual(analyze(1,[True],{}, {})['repairs'],[()])
    def test_ties(self):
        r=analyze(2,[True,True],{}, {'a':{(0,0),(1,0)},'b':{(0,1),(1,1)}});self.assertEqual(r['cores'],[('a','b')]);self.assertEqual(r['repairs'],[('a',),('b',)])
    def test_exhaustive(self):
        edges=list(product(range(2),repeat=2))
        masks=[{e for i,e in enumerate(edges) if m>>i&1} for m in range(16)]
        for a,b in product(masks,repeat=2):
            r=analyze(2,[True,True],{}, {'a':a,'b':b})
            feasible=[{(0,x),(1,y)} for x,y in edges if x==0 or y==1]
            costs=[tuple(k for k,s in [('a',a),('b',b)] if not g<=s) for g in feasible]
            self.assertEqual(r['repairs'],sorted({c for c in costs if len(c)==min(map(len,costs))}))
    def test_invalid(self):
        with self.assertRaises(ValueError):analyze(1,[True],{'a':set()},{'a':set()})

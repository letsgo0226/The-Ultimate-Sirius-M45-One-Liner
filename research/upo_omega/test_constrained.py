import unittest
from itertools import product
from constrained import solve
class Tests(unittest.TestCase):
    def test_exhaustive(self):
        for f in product(range(2),repeat=2):
            for a in product(((),(0,),(1,),(0,1)),repeat=2):
                for good in product((False,True),repeat=2):
                    candidates=[]
                    for g in product(range(2),repeat=2):
                        if any(g[i] not in a[i] for i in range(2)):continue
                        if all(g[g[i]]==g[i] and good[g[i]] for i in range(2)):
                            candidates.append(g)
                    costs=lambda g:sum(x!=y for x,y in zip(f,g))
                    expected=[g for g in candidates if costs(g)==min(map(costs,candidates))]
                    self.assertEqual(solve(f,a,good),expected)
                    for g in expected:self.assertEqual(solve(g,a,good),[g])
    def test_ties(self):self.assertEqual(solve((1,0),((0,1),(0,1)),(True,True)),[(0,0),(1,1)])
    def test_locked_cycle(self):self.assertEqual(solve((1,0),((1,),(0,)),(True,True)),[])
    def test_new_fixed(self):self.assertEqual(solve((1,0),((0,1),(0,)),(True,False)),[(0,0)])
    def test_invalid(self):
        with self.assertRaises(ValueError):solve((0,),((1,),),(True,))

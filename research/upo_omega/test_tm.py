import unittest,subprocess,json,random
from pathlib import Path
from tm import compile_rows,decode

def run(rows):
    d=compile_rows(rows)
    r=json.loads(subprocess.check_output(['sh',str(Path(__file__).with_name('mirror.sh'))],input=json.dumps(d).encode()))
    return decode(rows,r)
class Tests(unittest.TestCase):
    def test_empty(self):self.assertEqual(run([]),[])
    def test_infeasible(self):self.assertEqual(run([('a',True,True,[(1,0,0,0)])]),[])
    def test_tie(self):self.assertEqual(run([(n,True,True,[(0,1,1,1)]) for n in ['b','a']]),['a','b'])
    def test_robust(self):self.assertEqual(run([('a',True,True,[(0,0,0,0),(0,9,0,0)]),('b',True,True,[(0,2,2,2)])]),['b'])
    def test_invalid(self):
        with self.assertRaises(ValueError):compile_rows([('a',True,True,[(0,-1,0,0)])])
    def test_random(self):
        rng=random.Random(80)
        for _ in range(20):
            rows=[(str(j),rng.choice([True,False]),True,[(rng.randrange(2),*[rng.randrange(11) for _ in range(3)]) for _ in range(2)]) for j in range(5)]
            scores=[(max(sum(s[1:]) for s in ss),n) for n,l,r,ss in rows if l and r and all(s[0]==0 for s in ss)]
            self.assertEqual(run(rows),sorted(n for v,n in scores if v==min(x[0] for x in scores)))
if __name__=='__main__':unittest.main()

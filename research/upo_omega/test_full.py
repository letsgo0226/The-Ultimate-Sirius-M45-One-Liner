import unittest,json,subprocess,random
from pathlib import Path
from full_tm import extend,decode
from tm import compile_rows

def run(rows):
    d=extend(compile_rows(rows)); r=json.loads(subprocess.check_output(['sh',str(Path(__file__).with_name('mirror.sh'))],input=json.dumps(d).encode()));return decode(rows,r)
class Tests(unittest.TestCase):
    def test_empty(self):self.assertEqual(run([]),[])
    def test_none(self):self.assertEqual(run([('x',False,True,[(0,0,0,0)])]),[])
    def test_ties(self):self.assertEqual(run([(n,True,True,[(0,10,10,10)]) for n in ['b','a']]),['b','a'])
    def test_zero(self):self.assertEqual(run([('x',True,True,[(0,0,0,0)]),('y',True,True,[(0,0,0,1)])]),['x'])
    def test_random(self):
        rng=random.Random(803)
        for _ in range(20):
            rows=[(str(j),rng.choice([True,False]),True,[(rng.randrange(2),*[rng.randrange(11) for _ in range(3)]) for _ in range(2)]) for j in range(5)]
            scores=[(max(sum(s[1:]) for s in ss),n) for n,l,r,ss in rows if l and r and all(s[0]==0 for s in ss)]
            self.assertEqual(run(rows),[n for v,n in scores if v==min(x[0] for x in scores)])

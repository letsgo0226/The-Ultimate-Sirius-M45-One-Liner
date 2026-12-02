import unittest, subprocess, json
from pathlib import Path
from peace import choose
class Tests(unittest.TestCase):
    def test_mirror(self):
        p=Path(__file__).with_name('mirror.sh'); self.assertLessEqual(len(p.read_bytes()),2048)
        for limit in (0,1,2):
            d=dict(start='a',blank=0,input=[1],rules=[['a',1,'b',0,1],['b',0,'c',2,-1]],limit=limit)
            r=json.loads(subprocess.check_output(['sh',str(p)],input=json.dumps(d).encode()))
            self.assertTrue(r['restored']); self.assertEqual(r['steps'],limit); self.assertEqual(r['halted'],limit==2)
    def test_constraints(self):
        self.assertEqual(choose([('unsafe',True,False,[(0,0,0,0)]),('ongoing',True,True,[(1,0,0,0)]),('aid',True,True,[(0,2,1,1)])]),['aid'])
    def test_ties(self):
        self.assertEqual(choose([(n,True,True,[(0,1,1,1)]) for n in ('b','a')]),['a','b'])
    def test_infeasible(self):self.assertEqual(choose([]),[])
    def test_robust(self):self.assertEqual(choose([('a',True,True,[(0,0,0,0),(0,9,0,0)]),('b',True,True,[(0,2,2,2)])]),['b'])
    def test_invalid(self):
        with self.assertRaises(ValueError):choose([('a',True,True,[(0,-1,0,0)])])
if __name__=='__main__':unittest.main()

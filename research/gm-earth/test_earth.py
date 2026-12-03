import unittest
from earth import encode,decode,solve
from certificate import verify
class Tests(unittest.TestCase):
    def test_encoding(self):
        for b in [b'',bytes(range(256))]+[bytes([i]) for i in range(256)]: self.assertEqual(decode(encode(b)),b)
    def test_invalid(self):
        with self.assertRaises(ValueError): decode(2)
    def test_front(self):
        rows=[dict(delta=[x]*17,cost=c,allowed=a) for x,c,a in [(0,0,True),(1,1,True),(0,1,True),(9,0,False)]]
        r=solve(rows,1); self.assertEqual(r['front'],[0,1]); self.assertTrue(verify(rows,1,r)); r['front']=[3]; self.assertFalse(verify(rows,1,r))
    def test_stop(self): self.assertEqual(solve([],0,True),{'status':'stopped'})
    def test_empty(self): self.assertEqual(solve([],0)['front'],[])

from verify8 import verify_trace
from itertools import product
import unittest
class Tests(unittest.TestCase):
 def test_exhaustive(self):
  count=0
  for t in product(range(3),repeat=3):
   for g in product((False,True),repeat=3):
    for s in range(3):
     for limit in range(4):
      p=[s]
      while True:
       x=p[-1];y=t[x]
       if not g[x] or not g[y]: status='blocked';break
       if x==y:status='fixed';break
       if y in p:status='cycle';break
       if len(p)-1==limit:status='budget';break
       p.append(y)
      self.assertTrue(verify_trace(t,g,s,limit,dict(status=status,path=p)))
      self.assertFalse(verify_trace(t,g,s,limit,dict(status='bogus',path=p)))
      count+=1
  self.assertEqual(count,2592)
 def test_bad(self):
  self.assertFalse(verify_trace([0],[True],0,1,{'status':'fixed','path':[0,0]}))
if __name__=='__main__':unittest.main()

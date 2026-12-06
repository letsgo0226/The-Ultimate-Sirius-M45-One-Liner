import hashlib,json,subprocess
from pathlib import Path
core=Path(__file__).resolve().parents[1]/'v06/gai.sh'
A='17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91'
def h(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def run(n,s=None):return subprocess.check_output(['sh',str(core),str(n)]+([] if s is None else [s]),timeout=10).decode().strip()
def verify(chain):
 if hashlib.sha256(core.read_bytes()).hexdigest()!=A or not 1<=len(chain)<=16:raise ValueError('anchor or bound')
 parent=None;s=None;total=0
 for c in chain:
  if set(c)!={'core','parent','steps','state'} or type(c['steps']) is not int or not 1<=c['steps']<=20:raise ValueError('schema')
  n=c['steps'];total+=n;s=run(n,s)
  if c!=dict(core=A,parent=parent,steps=n,state=s):raise ValueError('replay')
  parent=h(c)
 if s!=run(total):raise ValueError('direct replay')
 return s
def make(ns):
 out=[];s=None
 for n in ns:
  s=run(n,s);out.append(dict(core=A,parent=h(out[-1]) if out else None,steps=n,state=s))
 return out
if __name__=='__main__':
 import copy
 for ns in ([1],[10,10,10],[1]*16,[3,7,2,8]):verify(make(ns))
 a=make([3,7,2]);bad=[[],a[::-1],a[1:],a+a]
 for k,v in [('core','bad'),('parent','bad'),('steps',True),('steps',0),('state','bad')]:
  b=copy.deepcopy(a);b[1][k]=v;bad.append(b)
 for b in bad:
  try:verify(b)
  except ValueError:pass
  else:raise AssertionError('accepted invalid chain')
 print('PASS: 4 chain layouts, 9 counterexamples, max tested depth 16')

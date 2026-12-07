import json,hashlib,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
core=p.parent/'cl.sh'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def simulate(t,x,k):
 if not isinstance(x,str) or set(x)-set('01') or type(k)!=int or not 0<=k<=256:raise ValueError('input')
 tape={i:c for i,c in enumerate(x)};q=0;h=0
 for i in range(k+1):
  if q==-1:return ''.join(tape.get(j,'_') for j in range(min(tape,default=0),max(tape,default=-1)+1))
  if i==k or str(q)+':'+tape.get(h,'_') not in t:return None
  q,w,d=t[str(q)+':'+tape.get(h,'_')]
  if type(q)!=int or q< -1 or not isinstance(w,str) or len(w)!=1 or type(d)!=int or d not in (-1,0,1):raise ValueError('transition')
  tape[h]=w;h+=d
def verify(t,y,c):
 if set(c)!={'input','budget','index','diagonal','problem','core'}:raise ValueError('schema')
 if c['problem']!=hashlib.sha256(canon([t,y])).hexdigest() or c['core']!=hashlib.sha256(core.read_bytes()).hexdigest():raise ValueError('anchor')
 x=c['input'];n=0
 for a in x:
  if a not in '01':raise ValueError('alphabet')
  n=2*n+int(a)+1
 if n!=c['index'] or c['budget']+n!=c['diagonal'] or simulate(t,x,c['budget'])!=y:raise ValueError('witness')
 return True
def search(t,y,lo,hi):
 a=json.loads(subprocess.check_output(['sh',str(core),str(lo),str(hi)],input=canon([t,y]),timeout=10))
 if isinstance(a,dict):return a
 x,k,n=a
 c=dict(input=x,budget=k-n,index=n,diagonal=k,problem=hashlib.sha256(canon([t,y])).hexdigest(),core=hashlib.sha256(core.read_bytes()).hexdigest())
 verify(t,y,c);return c
if __name__=='__main__':
 t={'0:0':[1,'1',1],'1:_':[-1,'0',-1]}
 c=search(t,'10',0,8);assert verify(t,'10',c)
 assert simulate(t,'0',1) is None and simulate(t,'0',2)=='10'
 for bad in (dict(c,input='1'),dict(c,budget=0),dict(c,problem='bad'),dict(c,core='bad'),dict(c,index=9)):
  try:verify(t,'10',bad)
  except ValueError:pass
  else:raise AssertionError('accepted invalid witness')
 print('PASS: independent multi-step simulation, witness certificate, 5 counterexamples')

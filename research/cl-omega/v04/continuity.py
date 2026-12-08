import sys,json,hashlib,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'v02'))
from certificate import search,verify,canon,core
def sha(b):return hashlib.sha256(b).hexdigest()
anchor='9b0763b432c9d96952b17e146ecf2ca51251ce6f14ff73927731bb26a280293f'
t={'0:0':[1,'1',1],'1:_':[-1,'0',-1]}
y='10'
def record(lo,hi,parent):
 return dict(lo=lo,hi=hi,parent=parent,core=anchor,problem=sha(canon([t,y])),result=search(t,y,lo,hi))
def replay(chain):
 if not 1<=len(chain)<=16:raise ValueError('length')
 lo=0;parent=None
 for i,c in enumerate(chain):
  if type(c.get('hi'))!=int or not lo<c['hi']<=256 or c!=record(lo,c['hi'],parent):raise ValueError('replay')
  if 'next' not in c['result'] and i!=len(chain)-1:raise ValueError('after solution')
  lo=c['hi'];parent=sha(canon(c))
 return chain[-1]['result']
assert sha(core.read_bytes())==anchor
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='produce':
  c=record(0,2,None);assert c['result']=={'next':2};print('CHECKPOINT='+canon(c).decode())
 elif mode=='consume':
  c=json.loads((p/'checkpoint.json').read_text())
  assert sha(canon(c))==(p/'tip.txt').read_text().strip()
  assert replay([c])=={'next':2}
  d=record(2,8,sha(canon(c)));assert replay([c,d])==search(t,y,0,8)
  assert verify(t,y,d['result'])
  for bad in ([d],[dict(c,hi=3),d],[c,dict(d,parent='bad')],[c,dict(d,result={})]):
   try:replay(bad)
   except ValueError:pass
   else:raise AssertionError('invalid chain')
  g=p.parents[1]/'gai-omega'/'omega'/'recover.py'
  subprocess.run([sys.executable,str(g),'consume'],check=True,timeout=30)
  print('PASS: CL cross-workflow resume, 4 chain counterexamples, GAI recovery')
 else:raise ValueError('mode')

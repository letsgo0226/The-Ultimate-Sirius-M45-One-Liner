import hashlib,json,subprocess,sys
from pathlib import Path
core=Path(__file__).resolve().parents[1]/'v06/gai.sh'
ANCHOR='17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91'
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def run(n,s=None):
 assert digest(core.read_bytes())==ANCHOR
 return subprocess.check_output(['sh',str(core),str(n)]+([] if s is None else [s]),timeout=10).decode().strip()
def record(parent,n):
 if type(n)!=int or not 0<=n<=20:raise ValueError('bound')
 return dict(core=ANCHOR,parent=None if parent is None else digest(canonical(parent)),steps=n,state=run(n,None if parent is None else parent['state']))
def verify(r,parent):
 if r!=record(parent,r['steps']):raise ValueError('invalid replay')
if __name__=='__main__':
 mode,path=sys.argv[1:];p=Path(path)
 if mode=='produce':p.write_bytes(canonical(record(None,10)))
 elif mode=='consume':
  a=json.loads(p.read_bytes());verify(a,None);b=record(a,10);verify(b,a);assert b['state']==run(20)
  for key,value in [('state','bad'),('parent','bad'),('core','bad'),('steps',9)]:
   try:verify(dict(b,**{key:value}),a)
   except ValueError:pass
   else:raise AssertionError(key)
  print('PASS: anchored replay, 20 steps, 4 tamper cases')
 else:raise ValueError('mode')

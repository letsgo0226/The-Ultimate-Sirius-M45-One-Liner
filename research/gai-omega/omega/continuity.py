import hashlib,json,subprocess,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]
core=p/'v06/gai.sh'
anchor=json.loads((p/'v12/ANCHOR.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def run(n,s=None):return subprocess.check_output(['sh',str(core),str(n)]+([] if s is None else [s]),timeout=10).decode().strip()
def digest(c):return sha(json.dumps(c,sort_keys=True,separators=(',',':')).encode())
def make():
 s=None;out=[]
 for n in (3,7,10):
  s=run(n,s);out.append(dict(parent=digest(out[-1]) if out else None,steps=n,state=s))
 return out
def verify(c,tip):
 if len(c)!=3 or digest(c[-1])!=tip:raise ValueError('tip')
 s=None;parent=None
 for a in c:
  if set(a)!={'parent','steps','state'} or type(a['steps']) is not int or not 1<=a['steps']<=20:raise ValueError('schema')
  s=run(a['steps'],s)
  if a!=dict(parent=parent,steps=a['steps'],state=s):raise ValueError('replay')
  parent=digest(a)
 if s!=run(20):raise ValueError('direct')
 return s
assert len(core.read_bytes())<=2048
assert sha(core.read_bytes())=='17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91'
if __name__=='__main__':
 c=make();tip=digest(c[-1]);assert verify(c,tip)==run(20)
 for bad in (c[:-1],c[::-1],[dict(c[0],state='bad'),*c[1:]]):
  try:verify(bad,tip)
  except ValueError:pass
  else:raise AssertionError('invalid chain')
 subprocess.run([sys.executable,str(p/'v06/hierarchy_nondegenerate.py')],check=True)
 print('PASS: anchored core, bounded chain, 3 counterexamples, nondegenerate projection')

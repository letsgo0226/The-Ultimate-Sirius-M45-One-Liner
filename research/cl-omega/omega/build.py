import subprocess,json,hashlib,base64,zlib,tempfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HEAD='195ab5132b7dde3799d67f6f457c7e75bde03809'
BASE='8c94c684ee13a6e1db34ac4ef23e90e7be64611a'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,timeout=20)
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def scoped(c):
 return [p for p in git('ls-tree','-r','--name-only',c).decode().splitlines() if p.startswith(('research/cl-omega/','research/gai-omega/','.github/workflows/cl-omega','.github/workflows/gai-omega'))]
commits=[BASE]+git('rev-list','--reverse',BASE+'..'+HEAD).decode().splitlines()
history={};blobs={}
for c in commits:
 m={}
 for p in scoped(c):
  b=git('show',c+':'+p);k=sha(b);m[p]=k
  if k not in blobs:blobs[k]=base64.b64encode(zlib.compress(b,9)).decode()
 history[c]=m
P=dict(history=history,blobs=blobs)
S="""import sys,json,base64,zlib,hashlib
from pathlib import Path
d=Path(sys.argv[1]);d.mkdir()
for c,m in P['history'].items():
 for p,k in m.items():
  b=zlib.decompress(base64.b64decode(P['blobs'][k],validate=True))
  assert hashlib.sha256(b).hexdigest()==k
  q=d/c/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
(d/'quine.py').write_text('P='+repr(P)+'\\nS='+repr(S)+'\\nexec(S)\\n')
"""
q=('P='+repr(P)+'\nS='+repr(S)+'\nexec(S)\n').encode()
with tempfile.TemporaryDirectory() as t:
 d=Path(t);f=d/'q.py';f.write_bytes(q);out=d/'out'
 subprocess.run([sys.executable,str(f),str(out)],check=True,timeout=45,env={'PATH':'/nonexistent'})
 assert (out/'quine.py').read_bytes()==q
 for c,m in history.items():
  assert {str(x.relative_to(out/c)):sha(x.read_bytes()) for x in (out/c).rglob('*') if x.is_file()}==m
 final=out/HEAD
 for p,args in [('research/cl-omega/v04/continuity.py',['consume']),('research/cl-omega/v05/higher_order.py',[]),('research/gai-omega/omega/restore_quine.py',[])]:
  subprocess.run([sys.executable,str(final/p),*args],check=True,timeout=45)
 assert len((final/'research/cl-omega/cl.sh').read_bytes())<=2048
 print('PASS: unified scoped historical quine',len(history),sum(map(len,history.values())),len(blobs),sha(q))
 Path(sys.argv[1]).write_bytes(q)

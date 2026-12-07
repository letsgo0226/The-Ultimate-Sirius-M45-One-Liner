import base64,zlib,hashlib,subprocess,tempfile,sys
from pathlib import Path
p=Path(__file__).resolve().parent
b=zlib.decompress(base64.b64decode((p/'historical_quine.zlib.b64').read_text().strip(),validate=True))
assert len(b)==347343
assert hashlib.sha256(b).hexdigest()=='d96af45238786501548bac5c25e078e88eecd79484e852259ff5631369ce7c6b'
with tempfile.TemporaryDirectory() as t:
 d=Path(t);q=d/'q.py';q.write_bytes(b);out=d/'out'
 subprocess.run([sys.executable,str(q),str(out)],check=True,timeout=60,env={'PATH':'/nonexistent'})
 assert (out/'quine.py').read_bytes()==b
 f=out/'195ab5132b7dde3799d67f6f457c7e75bde03809'
 for path,args in [('research/cl-omega/v04/continuity.py',['consume']),('research/cl-omega/v05/higher_order.py',[]),('research/gai-omega/omega/restore_quine.py',[])]:
  subprocess.run([sys.executable,str(f/path),*args],check=True,timeout=60)
 assert len((f/'research/cl-omega/cl.sh').read_bytes())==1210
 print('PASS: Git payload fixed SHA256, exact offline quine, CL and GAI replay')

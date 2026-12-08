import sys,subprocess,tempfile
from pathlib import Path
from archive import pack,verify,canon
import json
p=Path(__file__).resolve().parent
h=json.loads((p.parent/'v11/history_sha256.json').read_text())
S='import base64,sys\nfrom pathlib import Path\nq=Path(sys.argv[1]);q.mkdir(exist_ok=True)\nfor k,v in P.items():\n (q/k).write_bytes(base64.b64decode(v))\n(q/"historical_quine.py").write_text("P="+repr(P)+"\\nS="+repr(S)+"\\nexec(S)\\n")\n'
import base64
raw=pack(h,lambda c,k:subprocess.check_output(['git','show',c+':'+k],timeout=20))
P={k:base64.b64encode(v).decode() for k,v in {'archive.json':raw,'archive.py':(p/'archive.py').read_bytes(),'history_sha256.json':(p.parent/'v11/history_sha256.json').read_bytes(),'build_quine.py':Path(__file__).read_bytes()}.items()}
q='P='+repr(P)+'\nS='+repr(S)+'\nexec(S)\n'
out=Path(sys.argv[1]);out.write_text(q)
with tempfile.TemporaryDirectory() as t:
 subprocess.run([sys.executable,str(out),t],check=True,timeout=20)
 d=Path(t)
 assert (d/'historical_quine.py').read_bytes()==out.read_bytes()
 assert all((d/k).read_bytes()==base64.b64decode(v) for k,v in P.items())
 subprocess.run([sys.executable,str(d/'archive.py'),'verify',str(d/'history_sha256.json'),str(d/'archive.json')],check=True,timeout=30,env={'PATH':'/nonexistent'},cwd=d)
 print('PASS: historical quine exact self-reconstruction')

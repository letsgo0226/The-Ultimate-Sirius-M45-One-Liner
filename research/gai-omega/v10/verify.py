import subprocess,tempfile,sys
from pathlib import Path
root=Path(__file__).resolve().parents[3]
base=Path('research/gai-omega')
def call(*a):return subprocess.run(a,check=True,timeout=30)
with tempfile.TemporaryDirectory() as d:
 dst=Path(d)
 call(sys.executable,str(root/base/'v09/bundle.py'),d)
 call(sys.executable,str(dst/base/'v09/verify_bundle.py'))
 sys.path.insert(0,str(dst/base/'v08'))
 from chain import make,verify
 c=make([2,3,5])
 assert verify(c)==verify(make([10]))
 for i in range(len(c)):
  bad=[dict(x) for x in c];bad[i]['parent']='invalid'
  try:verify(bad)
  except ValueError:pass
  else:raise AssertionError('invalid parent accepted')
 print('PASS: reconstructed verifier rejects 3 invalid parent links')

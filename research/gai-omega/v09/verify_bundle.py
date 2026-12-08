import subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[3]
base=Path('research/gai-omega/v09')
with tempfile.TemporaryDirectory() as d:
 dst=Path(d)
 subprocess.run(['python3',str(root/base/'bundle.py'),d],check=True)
 files=[p.relative_to(dst) for p in dst.rglob('*') if p.is_file()]
 assert len(files)==21
 for p in files:assert (root/p).read_bytes()==(dst/p).read_bytes(),p
 for p in ['v06/verify_bundle.py','v08/verify.py','v08/chain.py','v09/policy.py']:
  subprocess.run(['python3',str(dst/'research/gai-omega'/p)],check=True)
 print('PASS: 21-file reconstruction and replay')

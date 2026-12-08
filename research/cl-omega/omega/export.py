import hashlib,subprocess,sys
from pathlib import Path
p=Path(__file__).resolve().parent
q=p/'historical_quine.py'
expected='d96af45238786501548bac5c25e078e88eecd79484e852259ff5631369ce7c6b'
subprocess.run([sys.executable,str(p/'build.py'),str(q)],check=True,timeout=180)
assert hashlib.sha256(q.read_bytes()).hexdigest()==expected
print('PASS: fixed unified quine digest',q.stat().st_size)

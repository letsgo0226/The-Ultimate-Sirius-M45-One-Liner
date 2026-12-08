import hashlib,json,subprocess,tempfile
from pathlib import Path
p=Path(__file__).resolve().parent
H=json.loads((p/'history_sha256.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(files,expected):
 if {k:sha(v) for k,v in files.items()}!=expected:raise ValueError('digest mismatch')
def git(*a):return subprocess.check_output(['git',*a],timeout=20)
assert len(H)==53 and sum(map(len,H.values()))==1409
for c,m in H.items():
 files={k:git('show',c+':'+k) for k in m}
 verify(files,m)
 k=next(iter(files))
 for bad in ({x:y for x,y in files.items() if x!=k},dict(files,**{k:files[k]+b'!'}),dict(files,extra=b'')):
  try:verify(bad,m)
  except ValueError:pass
  else:raise AssertionError('invalid snapshot accepted')
print('PASS: stored manifest, 1409 entries, 159 counterexamples')

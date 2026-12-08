import hashlib,json,subprocess,tempfile
from pathlib import Path
M=json.loads(Path(__file__).with_name('manifest.json').read_text())
def git(*a):return subprocess.check_output(['git',*a],timeout=20)
def scope(p):return p.startswith('research/gai-omega/') or (p.startswith('.github/workflows/gai-omega-') and p.endswith('.yml'))
def sha(b):return hashlib.sha256(b).hexdigest()
commits=git('rev-list','--reverse',M['base']+'..'+M['head']).decode().splitlines()
assert len(commits)==53
history={}
for c in commits:
 paths=[p for p in git('ls-tree','-r','--name-only',c).decode().splitlines() if scope(p)]
 history[c]={p:sha(git('show',c+':'+p)) for p in paths}
 with tempfile.TemporaryDirectory() as t:
  d=Path(t)
  for p in paths:
   f=d/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(git('show',c+':'+p))
  assert {p.relative_to(d).as_posix():sha(p.read_bytes()) for p in d.rglob('*') if p.is_file()}==history[c]
assert sorted(history[M['head']])==M['paths']
print(json.dumps(history,sort_keys=True,separators=(',',':')))
print('PASS: 53 scoped historical snapshots')

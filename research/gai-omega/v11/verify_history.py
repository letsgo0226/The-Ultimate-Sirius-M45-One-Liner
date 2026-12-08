import hashlib,json,subprocess,tempfile
from pathlib import Path
M=json.loads(Path(__file__).with_name('manifest.json').read_text())
def git(*a):return subprocess.check_output(['git',*a],timeout=30)
def scope(p):return p.startswith('research/gai-omega/') or (p.startswith('.github/workflows/gai-omega-') and p.endswith('.yml'))
paths=M['paths']
assert len(paths)==len(set(paths))==51
assert sorted(p for p in git('diff','--name-only',M['base'],M['head']).decode().splitlines() if scope(p))==paths
assert int(git('rev-list','--count',M['base']+'..'+M['head']))==M['commits']
def digest(b):return hashlib.sha256(b).hexdigest()
expected={p:digest(git('show',M['head']+':'+p)) for p in paths}
def verify(d):
 actual={p.relative_to(d).as_posix():digest(p.read_bytes()) for p in d.rglob('*') if p.is_file()}
 if actual!=expected:raise ValueError('manifest mismatch')
with tempfile.TemporaryDirectory() as t:
 d=Path(t)
 for p in paths:
  f=d/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(git('show',M['head']+':'+p))
 verify(d)
 f=d/paths[0];b=f.read_bytes()
 for mode in ('missing','modified','extra'):
  if mode=='missing':f.unlink()
  elif mode=='modified':f.write_bytes(b+b'!')
  else:(d/'extra').write_bytes(b)
  try:verify(d)
  except ValueError:pass
  else:raise AssertionError(mode)
  f.write_bytes(b)
  if mode=='extra':(d/'extra').unlink()
 verify(d)
assert len(git('show',M['head']+':research/gai-omega/v06/gai.sh'))<=2048
print('PASS: 51 snapshot files, 53 reachable commits, 3 manifest counterexamples')

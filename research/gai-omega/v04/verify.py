import subprocess,json,itertools,sys
from pathlib import Path
p=Path(__file__).with_name('gai.sh')
def run(*a):return subprocess.check_output(['sh',str(p),*map(str,a)]).strip()
def decode(h):
 n=int(h,16); b=[]
 while n>1:
  n,r=divmod(n,257);assert r;b.append(r-1)
 assert n==1
 return json.loads(bytes(reversed(b)))
assert subprocess.check_output(['sh',str(p)])==p.read_bytes()
assert len(p.read_bytes())<=2048
if sys.argv[1:]==['produce']:
 Path('checkpoint.txt').write_bytes(run(17));sys.exit()
full=run(40)
if sys.argv[1:]==['consume']:assert run(23,Path('checkpoint.txt').read_text())==full
for a in [0,1,17,39,40]:assert run(40-a,run(a).decode())==full
q,h,t,R,K,L=decode(full)
assert q=='a' and h==40 and t=={str(i):'1' for i in range(40)}
for x in itertools.product(range(2),repeat=3):assert any(all(x[i] for i in r) for r in L[-1])==bool(x[0] and max(x[1:]))
assert run(0,full.decode())==full
print('PASS: quine, size, 5 splits, tape, 8 truth assignments')

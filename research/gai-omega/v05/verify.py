import subprocess,json,itertools,sys
from pathlib import Path
p=Path(__file__).with_name('gai.sh')
def run(*a):return subprocess.check_output(['sh',str(p),*map(str,a)]).strip().decode()
assert subprocess.check_output(['sh',str(p)])==p.read_bytes()
assert len(p.read_bytes())<=2048
if sys.argv[1:]==['produce']:
 Path('checkpoint.txt').write_text(run(8));sys.exit()
full=run(10)
if sys.argv[1:]==['consume']:assert run(2,Path('checkpoint.txt').read_text())==full
for i in range(11):assert run(10-i,run(i))==full
h,c=full.split(':'); n=int(h,16); b=[]
while n>1:
 n,r=divmod(n,257);assert r;b.append(r-1)
q,h,t,R,K,L=json.loads(bytes(b[::-1]));assert h==10 and len(t)==10
for x in itertools.product(range(2),repeat=3):assert any(all(x[i] for i in r) for r in L[-1])==bool(x[0] and max(x[1:]))
assert subprocess.run(['sh',str(p),'0',full[:-1]+('0' if full[-1]!='0' else '1')],capture_output=True).returncode!=0
print('PASS: quine, size, 11 splits, truth table, digest rejection')

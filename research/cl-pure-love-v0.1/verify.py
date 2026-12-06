import subprocess,json,itertools
from pathlib import Path
p=Path(__file__).with_name('Pure-Love.sh')
def run(*a):return subprocess.check_output(['sh',str(p),*a],timeout=10)
assert len(p.read_bytes())<=2048 and run()==p.read_bytes()
for y in itertools.product(range(2),repeat=2):
 r=json.loads(run(json.dumps(y),'4'));T=r['table'];assert r['states']==1
 for x in range(2):
  q,w,d=T[x];assert q==-1 and w==y[x] and d in (-1,1)
 b=json.dumps(T,separators=(',',':')).encode();assert int(r['code'])==257**len(b)+sum((v+1)*257**(len(b)-i-1) for i,v in enumerate(b))
 print(y,T)
print('PASS',len(p.read_bytes()))

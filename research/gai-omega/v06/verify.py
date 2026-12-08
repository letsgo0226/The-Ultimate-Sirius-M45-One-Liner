import hashlib,itertools,json,subprocess,sys
from pathlib import Path
p=Path(__file__).with_name('gai.sh')
def run(*a):return subprocess.check_output(['sh',str(p),*map(str,a)]).decode().strip()
def decode(s):
 h,d=s.split(':');n=int(h,16);b=[]
 while n>1:
  n,r=divmod(n,257);assert r;b.append(r-1)
 b=bytes(b[::-1]);assert n==1 and hashlib.sha256(b).hexdigest()==d
 return json.loads(b)
assert subprocess.check_output(['sh',str(p)])==p.read_bytes() and len(p.read_bytes())<=2048
full=run(20)
for i in (0,10,20):assert run(20-i,run(i))==full
q,h,t,R,K,L,j=decode(full);assert h==20 and j==3 and len(t)==20
cert=[]
for k in (5,11,17):
 a=decode(run(k));b=decode(run(k+1))
 if b[-1]>a[-1]:
  r=b[-2][-1];i=a[-1]%3
  assert all(any(all(x[z] for z in term) for term in r)==bool(x[i] and any(x[z] for z in range(3) if z!=i)) for x in itertools.product(range(2),repeat=3))
  cert.append({'step':k+1,'goal':i,'rules':r})
assert len(cert)==3
if sys.argv[1:]==['produce']:Path('checkpoint.txt').write_text(run(10))
if sys.argv[1:]==['consume']:assert run(10,Path('checkpoint.txt').read_text())==full
print(json.dumps(cert))

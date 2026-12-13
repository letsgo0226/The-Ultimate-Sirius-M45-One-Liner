import zlib,base64,shlex
s=r'''import sys as S,shlex
from itertools import product as P
B=range
def D(W,n):return [d for d in P(B(n),repeat=n) if all(d[y]==x for e in W for x,y in enumerate(e))]
def C(b):assert b
if len(S.argv)==1:print("exec python3 -I -c "+shlex.quote("s="+repr(s)+u)+' "$@"')
elif S.argv[1:]==["test"]:
 for n in B(1,5):
  r=0
  for e in P(B(n),repeat=n):
   k=len(D([e],n))
   C(k==(len(set(e))==n))
   r+=k
  print(f"{n} states: {r}/{n**n} reversible")
 w=[(0,1),(1,0)]
 C(all(len(D([e],2))==1 for e in w) and not D(w,2))
 print("Unknown identity or flip: 0 shared decoders")
 C(not D([(0,2,0,2)],4) and D([(0,2,1,3)],4)==[(0,2,1,3)])
 print("Parity: constant key fails, high bit restores all four states")
else:
 import json as j
 L=j.loads;l=list
 m,*a=S.argv[1:]
 if m=="rec":
  for h in S.stdin:
   t=L(h);n=len(t)
   C(type(t)==l and n and all(type(i)==int and 0<=i<n for i in t))
   d=set();c=[]
   for i in B(n):
    p={}
    while i not in d:p[i]=len(p);d.add(i);i=t[i]
    if i in p:c.append(l(p)[p[i]:])
   print(j.dumps(c))
 elif m in ("hidden","xref"):
  X=m=="xref"
  from itertools import combinations
  def H(t):
   C(type(t)==l and t)
   for r in t:C(type(r)==l and len(r)==len(t[0])>=2 and all(type(v)==int for v in r[:2]) and all(type(v)==str if X else type(v)==int and v in (0,1) for v in r[2:]))
   n=len(t[0])-2
   for i,x in enumerate(t):
    for h,y in enumerate(t[:i]):
     if x[0]==y[0] and x[1]!=y[1] and x[2:]==y[2:]:return [None,[h,i]]
   for k in B(n+1):
    for p in combinations(B(n),k):
     d={}
     if all(d.setdefault((r[0],*(r[i+2] for i in p)),r[1])==r[1] for r in t):return [p,l(d.items()) if X else None]
  for line in S.stdin:print(j.dumps(H(L(line))))
 elif m in ("bits","clue"):
  d={};c=[]
  rows=L(a[0])
  C(type(rows)==list and rows)
  for row in rows:
   C(type(row)==list and len(row)==2+(m=="clue") and all(type(x)==int for x in row))
   o,r=row[:2]
   if m=="clue":o=(o,row[2])
   b=d.setdefault(o,{})
   c.append(b.setdefault(r,len(b)))
  print(j.dumps([(max(map(len,d.values()))-1).bit_length(),c]))
 elif m=="K":
  x='e="x="+ascii(x)+chr(10)+x\n'+S.stdin.read()
  S.stdout.write("x="+ascii(x)+chr(10)+x)
 elif m=="G":
  n=1
  for b in S.stdin.buffer.read():n=257*n+b+1
  print(hex(n))
 elif m=="D":
  n=int(a[0],16);b=[]
  while n>1:
   n,r=divmod(n,257)
   C(r);b.append(r-1)
  C(n==1);S.stdout.buffer.write(bytes(b[::-1]))
 elif m=="fix":
  e=L(a[0]);C(type(e)==l and all(type(x)==int and 0<=x<len(e) for x in e))
  print([i for i,x in enumerate(e) if i==x])
 elif m=="solve":
  d={}
  W=L(a[0]);C(type(W)==l and all(type(e)==l and len(e)==len(W[0]) for e in W))
  for e in W:
   for i,x in enumerate(e):
    C(type(x)==int)
    if d.setdefault(x,i)!=i:S.exit("conflict")
  print(j.dumps(d))
 elif m=="tm":
  R,q,h,t,N=L(a[0]);r={}
  I=lambda x:type(x)==int
  C(I(q) and I(h) and I(N) and all(str(int(x))==x and I(t[x]) for x in t))
  for u,v,z,w,d in R:
   C(all(map(I,[u,v,z,w,d])))
   C((u,v) not in r and d in [-1,0,1])
   r[u,v]=z,w,d
  C(N>=0)
  for i in B(N+1):
   k=q,t.get(str(h),0)
   if k not in r or i==N:break
   q,w,d=r[k]
   if w:t[str(h)]=w
   else:t.pop(str(h),None)
   h+=d
  print(j.dumps([k not in r,i,q,h,t]))
 else:S.exit(1)'''
u=';import base64,zlib;exec(zlib.decompress(base64.b85decode(s)))'
# reconstruct suffix from loader
s=s.replace('repr(s)+u','repr(s)+'+repr(u))
z=base64.b85encode(zlib.compress(s.encode(),9)).decode()
print("exec python3 -I -c "+shlex.quote("s="+repr(z)+u)+' "$@"')

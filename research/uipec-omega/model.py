import json,sys
def N(x):return type(x)==int and x>=0
def F(x):
 h,v=x
 if not all(map(N,h)) or len(v)!=len(h)+1 or not v[0] or any(len(r)!=len(v[0]) or any(type(y)!=int for y in r) for r in v):raise ValueError()
 return tuple(h),tuple(map(tuple,v))
def E(e,n):
 if len(e)!=n or any(not N(j) or j>=n for a in e for j in a):raise ValueError()
 return e
a=sys.argv[1:]
if not a:sys.stdout.buffer.write(B)
else:
 c,=a;x=json.load(sys.stdin)
 if c=='risk':
  h,k=x
  if not k or not all(map(N,h+k)):raise ValueError()
  z=[sum(h),None if any(k) else sum(h),not any(h+k)]
 elif c=='compare':
  (h,v),(k,w)=map(F,x)
  same=len(h)==len(k)
  z=[same and sum(h)==sum(k),h==k,v==w,h==k and v==w]
 elif c in ('transfer','bisim'):
  A,C,*e=x
  A,C=[list(map(F,a)) for a in (A,C)]
  if c=='transfer':
   if e:raise ValueError()
   d={v:j for j,v in reversed(list(enumerate(C)))}
   m=[d.get(v) for v in A];z=[m,all(j is not None for j in m),set(A)==set(C)]
  else:
   e,f=e;e=E(e,len(A));f=E(f,len(C))
   r={(i,j) for i,a in enumerate(A) for j,b in enumerate(C) if a==b}
   while 1:
    q={(i,j) for i,j in r if all(any((k,l) in r for l in f[j]) for k in e[i]) and all(any((k,l) in r for k in e[i]) for l in f[j])}
    if q==r:break
    r=q
   z=sorted(r)
 elif c=='kernel':
  m,e=x
  if not all(type(i)==bool for i in m):raise ValueError()
  e=E(e,len(m));r={i for i,b in enumerate(m) if b}
  while 1:
   q={i for i in r if r.intersection(e[i])}
   if r==q:break
   r=q
  z=sorted(r)
 else:raise ValueError()
 print(json.dumps(z,separators=(',',':')))

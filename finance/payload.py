import sys,shlex,json
a=sys.argv[1:]
if not a:print("exec python3 -I -c "+shlex.quote("s="+repr(s)+";exec(s)")+' "$@"')
else:
 b=sys.stdin.buffer.read(100001)
 def C(x):
  if not x:raise ValueError
 C(len(b)<=100000)
 if a==["G"]:
  C(len(b)<=4096)
  n=1
  for x in b:n=n*257+x+1
  r=[]
  while n>1:n,x=divmod(n-1,257);r.append(x)
  C(n==1 and bytes(r[::-1])==b)
  print(len(b))
 elif a==["L"]:
  d={}
  e=json.loads(b)
  C(type(e)==list)
  for i,o,t,u,v in e:
   C(type(i)==str and i and o=="demo" and u=="USD" and type(v)==int and 0<v<=900 and t in ["PAID","REFUND"] and d.setdefault(i,(t,v))==(t,v))
  z=sum(v for t,v in d.values() if t=="REFUND")
  C(z<=900 and [v for t,v in d.values() if t=="PAID"]==[900])
  print(900-z)
 else:
  C(a==["B"])
  r,f,p=json.loads(b)
  C(type(p)==type(r)==list and type(f)==int and f in [0,10,30] and 20<len(r)==len(p)+20<=1200)
  for o,c in r:C(all(type(x) in (int,float) and .01<=x<=1e7 for x in (o,c)))
  m=h=1000
  q=l=n=0
  g=1-f/10000
  for i,k in enumerate(p,20):
   C(type(k)==int and k in [-20,-1,0,5,20])
   o,c=r[i]
   y=r[i-1][1]
   w=y>r[i-20][1] if k==-20 else k==0 or k>0 and sum(y-x[1] for x in r[i-k:i])>0
   if w and m:q,m,n=m*g/o,0,n+1
   if q and (not w or i+1==len(r)):m,q,n=q*(c if w else o)*g,0,n+1
   v=m+q*c
   C(0<v<1e100)
   h=max(h,v);l=min(l,v/h-1)
  print(json.dumps([m,l,n]))

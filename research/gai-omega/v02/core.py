import json, hashlib

def pack(s):
 b=json.dumps(s,sort_keys=True,separators=(',',':')).encode(); n=1
 for x in b:n=257*n+x+1
 return json.dumps([hex(n),hashlib.sha256(b).hexdigest()])
def unpack(p):
 h,d=json.loads(p); n=int(h,16); b=[]
 while n>1:
  n,r=divmod(n,257)
  if not r:raise ValueError('digit')
  b.append(r-1)
 b=bytes(reversed(b))
 if n!=1 or hashlib.sha256(b).hexdigest()!=d:raise ValueError('checkpoint')
 return json.loads(b)
def run(s,k):
 if not 0<=k<=1000:raise ValueError('budget')
 s=json.loads(json.dumps(s))
 for _ in range(k):
  q,h,t=s['q'],s['h'],s['t']; a=t.get(str(h),'_'); r=s['rules'].get(q,{}).get(a)
  if r is None:break
  q,w,d=r
  if d not in (-1,0,1):raise ValueError('move')
  if w=='_':t.pop(str(h),None)
  else:t[str(h)]=w
  s['q'],s['h']=q,h+d
 return s

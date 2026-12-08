import json, hashlib, sys
from pathlib import Path
TABLE={('scan','1'):('scan','1',1),('scan','_'):('halt','1',0)}
def encode(b):
    n=1
    for x in b:n=n*257+x+1
    return n
def decode(n):
    b=[]
    while n>1:
        n,r=divmod(n,257)
        if not r:raise ValueError('digit')
        b.append(r-1)
    if n!=1:raise ValueError('prefix')
    return bytes(reversed(b))
def initial():return ['scan',0,{'0':'1','1':'1'}]
def step(s):
    q,h,t=s; t=dict(t)
    if q=='halt':return s
    q,w,d=TABLE[q,t.get(str(h),'_')];t[str(h)]=w
    return [q,h+d,t]
def run(s,n):
    if not 0<=n<=1000:raise ValueError('budget')
    for _ in range(n):s=step(s)
    return s
def closure(facts,rules):
    facts=set(facts)
    for _ in range(len(rules)+1):
        new=facts|{b for a,b in rules if set(a)<=facts}
        if new==facts:return facts
        facts=new
    raise ValueError('closure')
def mirror(rules):return sorted(set((tuple(sorted(set(a))),b) for a,b in rules))
def save(s,p):
    b=json.dumps(s,sort_keys=True).encode();Path(p).write_text(json.dumps([hex(encode(b)),hashlib.sha256(b).hexdigest()]))
def load(p):
    n,h=json.loads(Path(p).read_text());b=decode(int(n,16))
    if hashlib.sha256(b).hexdigest()!=h:raise ValueError('digest')
    return json.loads(b)
if __name__=='__main__':
    p=Path(sys.argv[1]);save(run(load(p) if p.exists() else initial(),int(sys.argv[2])),p)

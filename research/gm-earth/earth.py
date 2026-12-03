import json

def encode(b):
    n=1
    for x in b: n=257*n+x+1
    return n

def decode(n):
    if type(n)!=int or n<1: raise ValueError('code')
    b=[]
    while n>1:
        n,x=divmod(n-1,257); b.append(x)
    if n!=1: raise ValueError('code')
    return bytes(reversed(b))

def solve(rows,budget,stop=False):
    if stop: return {'status':'stopped'}
    if type(budget)!=int or budget<0 or len(rows)>256: raise ValueError('budget')
    for r in rows:
        if len(r['delta'])!=17 or any(type(x)!=int for x in r['delta']) or type(r['cost'])!=int or r['cost']<0 or type(r['allowed'])!=bool: raise ValueError('row')
    f=[i for i,r in enumerate(rows) if r['allowed'] and r['cost']<=budget]
    def dominates(a,b):
        x,y=rows[a],rows[b]
        u=[-x['cost']]+x['delta']; v=[-y['cost']]+y['delta']
        return all(i>=j for i,j in zip(u,v)) and u!=v
    return {'status':'synthetic','front':[i for i in f if not any(dominates(j,i) for j in f)],'checked':len(rows)}

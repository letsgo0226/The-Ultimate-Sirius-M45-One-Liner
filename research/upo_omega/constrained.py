from itertools import product

def solve(f, allowed, good):
    n=len(f)
    if not 1<=n<=5 or len(allowed)!=n or len(good)!=n: raise ValueError('invalid size')
    if any(type(x)!=int or not 0<=x<n for x in f): raise ValueError('invalid map')
    if any(type(x)!=bool for x in good): raise ValueError('invalid mask')
    if any(type(x)!=int or not 0<=x<n for a in allowed for x in a): raise ValueError('invalid edge')
    best=n+1; out=[]
    for g in product(*(sorted(set(a)) for a in allowed)):
        cost=sum(x!=y for x,y in zip(f,g))
        if cost>best: continue
        valid=True
        for i in range(n):
            for _ in range(n): i=g[i]
            if g[i]!=i or not good[i]: valid=False; break
        if valid:
            if cost<best: best=cost; out=[]
            out.append(g)
    return out

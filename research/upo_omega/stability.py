"""Finite synthetic institutional correction, not policy advice."""
def audit(f, good):
    n=len(f)
    if len(good)!=n or any(type(x)!=int or not 0<=x<n for x in f):raise ValueError('invalid finite model')
    fixed=[i for i in range(n) if f[i]==i and good[i]]
    basins=[]
    for i in range(n):
        seen=set(); j=i
        while j not in seen and j not in fixed:seen.add(j);j=f[j]
        basins.append(j if j in fixed else None)
    return fixed,basins

def repair(f,good):
    fixed,basins=audit(f,good)
    if not fixed:return None
    return tuple(f[i] if b is not None else fixed[0] for i,b in enumerate(basins))

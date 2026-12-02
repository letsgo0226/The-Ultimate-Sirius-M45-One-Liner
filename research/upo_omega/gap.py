from itertools import combinations, product

def analyze(n, good, hard, soft):
    if type(n) is not int or not 1<=n<=5 or len(good)!=n or any(type(x)!=bool for x in good): raise ValueError('invalid model')
    if len(soft)>10 or set(hard)&set(soft): raise ValueError('invalid constraints')
    for group in (hard,soft):
        for edges in group.values():
            if any(len(e)!=2 or any(type(x)!=int or not 0<=x<n for x in e) for e in edges): raise ValueError('invalid edge')
    names=tuple(sorted(soft)); maps=[]
    for g in product(range(n),repeat=n):
        edges=set(enumerate(g))
        if any(not edges<=set(a) for a in hard.values()): continue
        def terminal(i):
            for _ in range(n): i=g[i]
            return g[i]==i and good[i]
        if all(terminal(i) for i in range(n)):
            maps.append((g,frozenset(k for k in names if not edges<=set(soft[k]))))
    if not maps: return {'hard_infeasible':True,'cores':[],'repairs':[]}
    cores=[]
    for size in range(len(names)+1):
        for c in combinations(names,size):
            s=set(c)
            if not any(set(old)<=s for old in cores) and all(s&v for _,v in maps): cores.append(c)
    cost=min(len(v) for _,v in maps)
    repairs=sorted({tuple(sorted(v)) for _,v in maps if len(v)==cost})
    return {'hard_infeasible':False,'cores':cores,'repairs':repairs}

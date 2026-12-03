"""Bounded synthetic operator iteration; no external actions."""
def trace(table, good, start, limit):
    n=len(table)
    if not n or n>32 or len(good)!=n or any(type(x)!=bool for x in good) or any(type(x)!=int or not 0<=x<n for x in table) or type(start)!=int or not 0<=start<n or type(limit)!=int or not 0<=limit<=1024:
        raise ValueError('invalid finite model')
    path=[start]
    for _ in range(limit+1):
        x=path[-1]; y=table[x]
        if not good[x] or not good[y]: status='blocked'; break
        if x==y: status='fixed'; break
        if y in path: status='cycle'; break
        if len(path)-1==limit: status='budget'; break
        path.append(y)
    return {'status':status,'path':path}

def verify(table,good,start,limit,certificate):
    return trace(table,good,start,limit)==certificate

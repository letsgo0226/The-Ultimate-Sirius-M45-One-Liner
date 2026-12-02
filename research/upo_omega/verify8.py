def verify_trace(table, good, start, limit, cert):
    if not isinstance(cert,dict) or set(cert)!={'status','path'}: return False
    p=cert['path']; n=len(table)
    if not isinstance(p,list) or not p or p[0]!=start or len(p)>limit+1 or any(type(x)!=int or not 0<=x<n for x in p) or len(set(p))!=len(p): return False
    if any(not good[x] or not good[y] or table[x]!=y for x,y in zip(p,p[1:])): return False
    x=p[-1]; y=table[x]
    expected='blocked' if not good[x] or not good[y] else 'fixed' if x==y else 'cycle' if y in p else 'budget' if len(p)==limit+1 else None
    return expected is not None and cert['status']==expected

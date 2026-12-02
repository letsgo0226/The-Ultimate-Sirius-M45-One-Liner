"""Synthetic, offline policy comparison; not a real-world decision system."""
def choose(rows):
    valid=[]
    for name, lawful, rights, scenarios in rows:
        if not scenarios or not all(len(s)==4 and all(type(x)==int and 0<=x<=10 for x in s) for s in scenarios):
            raise ValueError('invalid synthetic scores')
        if lawful is True and rights is True and all(s[0]==0 for s in scenarios):
            valid.append((max(sum(s[1:]) for s in scenarios),name))
    if not valid:return []
    return sorted(n for v,n in valid if v==min(x[0] for x in valid))

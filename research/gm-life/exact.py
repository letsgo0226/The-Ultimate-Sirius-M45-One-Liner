"""Exact finite synthetic model search; no clinical inference."""
import json
from elac_tm import verify
def G(b):
    n=1
    for x in b: n=257*n+x+1
    return n
def D(n):
    if type(n)!=int or n<1: raise ValueError("invalid code")
    b=[]
    while n>1:
        n,x=divmod(n-1,257); b.append(x)
    if n!=1: raise ValueError("invalid code")
    return bytes(reversed(b))
def E(x):
    return G(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode())
def B(n):
    x=json.loads(D(n))
    if E(x)!=n: raise ValueError("noncanonical code")
    return x
def trace(model,q,steps):
    if type(steps)!=int or not 0<=steps<=10000: raise ValueError("step budget")
    if q not in model["T"]: raise ValueError("unknown state")
    g=E(q); history=[]
    for _ in range(steps):
        h=E(model["T"][B(g)])
        history.append((g,h));g=h
    end=g
    for old,new in reversed(history):
        if g!=new or E(model["T"][B(old)])!=new: raise ValueError("invalid history")
        g=old
    return {"end":hex(end),"restored":g==E(q),"history":[[hex(a),hex(b)] for a,b in history]}
def solve(candidates):
    if len(candidates)>1000: raise ValueError("candidate budget")
    rows=[]
    for x in candidates:
        parts=x["parts"]
        if not isinstance(parts,list) or any(not isinstance(a,str) for a in parts) or len(set(parts))!=len(parts): raise ValueError("invalid parts")
        result=verify(x["model"])
        rows.append({"code":hex(E(x)),"size":len(parts),**result})
    good=[r for r in rows if r["model_verified"]]
    best=min((r["size"] for r in good),default=None)
    return {"checked":len(rows),"rows":rows,"best":[r["code"] for r in good if r["size"]==best],"clinical_status":"unknown","scope":"supplied finite synthetic candidates only"}
if __name__=="__main__":
    m={"V":{"h":0,"d":1},"T":{"h":"h","d":"h"},"H":["h"],"c":"1/2"}
    print(json.dumps({"search":solve([{"parts":["synthetic-A"],"model":m}]),"trace":trace(m,"d",3)}))

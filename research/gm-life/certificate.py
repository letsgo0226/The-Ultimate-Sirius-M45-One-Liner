"""Independent certificate replay for supplied synthetic candidates."""
from fractions import Fraction
import json
def encode(x):
    n=1
    for a in json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode(): n=n*257+a+1
    return hex(n)
def check(candidates,report):
    good=[]
    for x in candidates:
        m=x["model"];v={k:Fraction(a) for k,a in m["V"].items()};t=m["T"];c=Fraction(m["c"])
        if not v or not 0<c<1 or not m["H"] or set(t)!=set(v) or any(a<0 for a in v.values()) or set(m["H"])!={k for k,a in v.items() if a==0}: raise ValueError("invalid model")
        if all(t[k] in v and v[t[k]]<=c*v[k] for k in v): good.append((len(x["parts"]),encode(x)))
    best=min((n for n,g in good),default=None)
    if report["checked"]!=len(candidates) or report["best"]!=[g for n,g in good if n==best] or report["clinical_status"]!="unknown": raise ValueError("certificate mismatch")
    return True

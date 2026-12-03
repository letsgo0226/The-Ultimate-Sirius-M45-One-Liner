#!/usr/bin/env python3
"""Standalone finite search verifier; intentionally imports no search/generator code."""
import argparse
from fractions import Fraction as F
import hashlib
from itertools import pairwise
import json
from math import isqrt
import re

MODEL = "emoc-finite-operator/1"
UNITS = 4096
DOMAINS = [
    ("prime-sqrt",[(1,),(3,),(5,)]),
    ("golden-rotation",[(1,0),(2,1043),(3,2137)]),
    ("complex-field",[(1,1,2),(3,4,5),(4,-3,5)]),
    ("log-spiral",[(17,16,1),(33,32,2),(65,64,3)]),
    ("recursive-grammar",[("AB","AAB"),("AB","ABA"),("BA","ABB")]),
]
BOUNDS = {"default":[64,1000,128],"small":[28,550,8],
          "low-memory":[64,1000,5],"infeasible":[1,10,1]}
COST_WEIGHT = {"balanced":["1/16","1/16"],"cpu-heavy":["1","0"],
               "ram-heavy":["0","16"],"bytes-only":["0","0"],
               "tie-audit":["8483/159781","0"]}
BENCH = ((1,1,1,1,-1,-1,-1), (1,1,1,-1,-1,-1,-1), (-1,-1,-1,-1,-1,1,-1))


def _canonical(obj):
    return json.dumps(obj,ensure_ascii=True,separators=(",", ":"),sort_keys=True,allow_nan=False)


def _primes():
    return [n for n in range(2,132) if not any(n%d==0 for d in range(2,isqrt(n)+1))]


def _trace(kind, p):
    if kind == "prime-sqrt":
        period = p[0]*UNITS
        return [isqrt(n*period*period)%UNITS for n in _primes()], 386, 6
    if kind == "golden-rotation":
        # Find the exact largest step for which (2*step+4096)^2≤5*4096^2.
        step = max(g for g in range(UNITS) if (2*g+UNITS)**2<=5*UNITS**2)
        phase = p[1]
        result = []
        for _ in range(32):
            result.append(phase)
            phase = (phase + p[0]*step)%UNITS
        return result, 389, 5
    if kind == "complex-field":
        a,b,d = p
        state = [2048,585]
        matrix = [[a,-b],[b,a]]
        result = []
        for _ in range(32):
            result.append((sum(state)//2)%UNITS)
            state = [sum(q*v for q,v in zip(row,state))//d for row in matrix]
        return result, 674, 7
    if kind == "log-spiral":
        a,b,w = p
        result = []
        for n in range(32):
            quadrant = w*n%4
            projection = 0 if quadrant%2 else (1 if quadrant==0 else -1)
            x = 2048 + (512 * projection * a**n)//(b**n)
            result.append(x%UNITS)
        return result, 546, 7
    rules = dict(zip("AB",p))
    levels = [("A",)]
    while len(levels[-1]) < 32:
        levels.append(tuple(c for ch in levels[-1] for c in rules[ch]))
    state = levels[-1]
    # Pad right, not left: slot 0's substring starts at 0 by definition.
    extended = state+("A","A")
    out = []
    for n in range(32):
        left,right = max(0,n-1),n+2
        bits = [int(c=="B") for c in extended[left:right]]
        out.append(256 + 512*sum(int(b)*(2**k) for k,b in enumerate(bits)))
    sizes = [len(a)+len(b) for a,b in pairwise(levels)]
    return out, 512+sum(sizes), max(sizes)+5


def _score(t):
    pitch = (60,62,64,67,69,72,74,76)
    return [(pitch[v//512],1+(v*19//4096+t[max(0,i-1)]*7//4096)%3)
            for i,v in enumerate(t)]


def _proxies(s):
    def step(a,b):
        return 0 if a==b else (1 if a<b else -1)
    movement = [step(x[0],y[0]) for x,y in pairwise(s)]
    d = sum(min(sum(x!=y for x,y in zip(movement[i:i+7],m)) for m in BENCH)
            for i in (0,8,16,24))
    E = F(28-d,28)
    contrast = sum(abs(x[0]-y[0])<=7 for x,y in pairwise(s))
    contrast += sum(x[1]!=y[1] for x,y in pairwise(s))
    cadences = sum(s[i][0] in {60,67,72} for i in (7,15,23,31))
    Q = F(contrast,93) + F(cadences,12)
    windows = set(zip(s,s[1:],s[2:],s[3:]))
    return E,Q,F(len(windows),29)


def _reference():
    for label,variants in DOMAINS:
        for i,arguments in enumerate(variants):
            trace,c,m = _trace(label,arguments)
            events = _score(trace)
            e,q,n = _proxies(events)
            spec = _canonical([label,list(arguments)])
            output = _canonical(events).encode("ascii")
            yield {"id":f"{label}/{i}","operator":spec,
                   "score_sha256":hashlib.sha256(output).hexdigest(),
                   "E":str(e),"Q":str(q),"N":str(n),"L":len(spec.encode("ascii")),"C":c,"M":m}


def _caps(name,data):
    if type(name) is not str or type(data) is not list or len(data)!=3:
        raise ValueError("cap schema")
    if any(type(c) is not int or not 0<=c<=10**6 for c in data):
        raise ValueError("cap scope")
    if name!="custom" and BOUNDS.get(name)!=data:
        raise ValueError("wrong profile")
    return data


def _weights(name,raw):
    if type(name) is not str or type(raw) is not list or len(raw)!=2:
        raise ValueError("weight schema")
    if any(type(w) is not str or re.fullmatch(r"[0-9]{1,12}(/[1-9][0-9]{0,11})?",w) is None for w in raw):
        raise ValueError("weight scope")
    if name!="custom" and COST_WEIGHT.get(name)!=raw:
        raise ValueError("wrong regime")
    a,b=map(F,raw)
    if [str(a),str(b)]!=raw:
        raise ValueError("weight noncanonical")
    return a,b


def _dominates(u,v):
    anystrict=False
    for k in "EQN":
        if F(u[k])<F(v[k]): return False
        anystrict |= F(u[k])>F(v[k])
    for k in "LCM":
        if u[k]>v[k]: return False
        anystrict |= u[k]<v[k]
    return anystrict


def verify_certificate(cert):
    try:
        if type(cert) is not dict or cert.get("scheme") != MODEL:
            return False
        B,T,M = _caps(cert["profile"],cert["caps"])
        alpha,beta = _weights(cert["weights"],cert["alpha_beta"])
        count=cert["evaluated"]
        if type(count) is not int or not 0<=count<=15:
            return False
        frozen=list(_reference())
        rows=frozen[:count]
        valid={"scheme":MODEL,"profile":cert["profile"],"caps":[B,T,M],
               "weights":cert["weights"],"alpha_beta":[str(alpha),str(beta)],
               "count":len(frozen),"evaluated":count,"rows":rows}
        if count!=len(frozen):
            valid.update(status="unknown",reason="enumeration budget not complete")
        else:
            chosen=[r for r in rows if r["L"]<=B and r["C"]<=T and r["M"]<=M]
            if not chosen:
                valid.update(status="no-feasible",frontier=[],maximizers=[])
            else:
                obj=[]
                for r in chosen:
                    objective = F(r["E"])*F(r["Q"])*F(r["N"])/(r["L"]+alpha*r["C"]+beta*r["M"])
                    obj.append((r["id"], objective))
                top=max(v for k,v in obj)
                excluded={v["id"] for u in chosen for v in chosen if _dominates(u,v)}
                valid.update(status="optimal-within-grammar",upper_bound=str(top),
                             candidate_value=str(top),delta="0",
                             maximizers=[k for k,v in obj if v==top],
                             objectives={k:str(v) for k,v in obj},
                             frontier=[r["id"] for r in chosen if r["id"] not in excluded])
        return _canonical(valid)==_canonical(cert)
    except (ValueError,TypeError,KeyError,RecursionError,ZeroDivisionError):
        return False


def _unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate JSON key")
        d[k]=v
    return d


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("certificate")
    a=parser.parse_args()
    try:
        with open(a.certificate,"rb") as f:
            raw=f.read(65537)
        if len(raw)<=65536 and verify_certificate(json.loads(raw,object_pairs_hook=_unique)):
            print("verified")
            return 0
    except (ValueError,OSError,RecursionError):
        pass
    print("invalid")
    return 1


if __name__=="__main__":
    raise SystemExit(main())

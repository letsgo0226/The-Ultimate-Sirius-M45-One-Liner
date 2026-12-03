"""Finite robust Pareto search over fully supplied synthetic scenario losses."""
from fractions import Fraction
import hashlib,json,re
from pathlib import Path
from tm.turing_machine import run,machine_rules
from tm.transition_compiler import SEP,compile_machine,SPEC
IDENT=re.compile(r"[a-z][a-z0-9_-]{0,31}",re.ASCII)
TM=json.loads((Path(__file__).resolve().parent/"tm/machine.json").read_bytes())
if TM!=compile_machine(SPEC):
    raise ValueError("compiled immutable table mismatch")
TABLE=machine_rules(TM)
ETHICS_KEYS=("dignity","rights","freedom","non_coercion","justice","care","accountability","legality")
LOSSES=("sdg_gap","avoidable_harm","conflict_proxy","inequality","environmental_damage","long_term_cost")
LIMIT_BYTES=131072

def identity(s):
    return type(s) is str and bool(IDENT.fullmatch(s))
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON key")
        out[k]=v
    return out
def no_constant(x):raise ValueError("non-JSON constant")
def load_json(path):
    with open(path,"rb") as f:b=f.read(LIMIT_BYTES+1)
    if len(b)>LIMIT_BYTES:raise ValueError("JSON cap")
    return json.loads(b,object_pairs_hook=unique_pairs,parse_constant=no_constant)

def ration(x):
    if type(x) is not str or not 1<=len(x)<=24:raise ValueError("rational type/limit")
    q=Fraction(x)
    if q<0 or str(q)!=x:raise ValueError("noncanonical or negative loss")
    return q

def validate(p):
    if type(p) is not dict or set(p)!={"schema","scenarios","actions","budget"} or p["schema"]!="upo-synthetic/1":
        raise ValueError("problem schema")
    if type(p["budget"]) is not int or not 0<=p["budget"]<=64:
        raise ValueError("budget")
    names=p["scenarios"]
    if type(names) is not list or not 1<=len(names)<=8 or not all(map(identity,names)) or len(set(names))!=len(names):
        raise ValueError("scenarios")
    if type(p["actions"]) is not list or len(p["actions"])>64:
        raise ValueError("actions")
    seen=set()
    for act in p["actions"]:
        if type(act) is not dict or set(act)!={"id","ethics","losses"} or not identity(act["id"]) or act["id"] in seen:
            raise ValueError("action schema")
        seen.add(act["id"])
        if type(act["ethics"]) is not list or len(act["ethics"])!=8 or any(x not in ("T","F","U") for x in act["ethics"]):
            raise ValueError("ethics")
        if type(act["losses"]) is not dict or set(act["losses"])!=set(names):
            raise ValueError("loss scenarios")
        for row in act["losses"].values():
            if type(row) is not list or len(row)!=6:raise ValueError("loss dimension")
            for x in row:
                if x is not None:ration(x)

def _run(flags):
    return run(TM,[*map(ord,flags),SEP],9,validated=TABLE)

def solve(p):
    validate(p)
    e,r,h,v=[],[],[],[]
    for a in p["actions"][:p["budget"]]:
        i=a["id"];e.append(i); record=_run(a["ethics"])
        if record["status"]!="HALT":raise ValueError("invalid VM result")
        flag=chr(dict(record["tape"])[8])
        if flag=="F":r.append(i)
        elif flag=="U" or any(x is None for z in a["losses"].values() for x in z):
            h.append(i)
        else:
            vs=[tuple(map(ration,row)) for row in a["losses"].values()]
            worst=tuple(max(col) for col in zip(*vs))
            v.append((i,worst))
    if len(e)<len(p["actions"]):
        st="UNRESOLVED";frontier=[]
    else:
        frontier=[i for i,q in v if not any(q!=z and all(x<=y for x,y in zip(z,q)) for j,z in v)]
        st="REQUIRE_HUMAN_REVIEW" if h else "COMPLETE_FINITE_FRONTIER" if v else "NO_FEASIBLE_SOLUTION"
    return {"schema":"upo-certificate/1","input_hash":digest(p),"examined":e,"rejected":r,"review":h,
            "ready":[{"id":i,"worst":list(map(str,w))} for i,w in v],"frontier":frontier,"status":st}

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("problem")
    a=p.parse_args()
    print(json.dumps(solve(load_json(a.problem)),indent=2,ensure_ascii=True))

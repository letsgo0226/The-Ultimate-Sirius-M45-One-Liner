#!/usr/bin/env python3
"""Finite exact search in EMOC's frozen operator grammar, no audio execution."""
import argparse
from fractions import Fraction as R
import hashlib
import json
import re

from operators import IDS, descriptor, resources, score_events

SCHEME = "emoc-finite-operator/1"
# (B, tau, M): descriptor bytes, abstract operation budget, abstract workspace slots.
PROFILES = {"default": (64,1000,128), "small": (28,550,8),
            "low-memory": (64,1000,5), "infeasible": (1,10,1)}
WEIGHTS = {"balanced": ("1/16","1/16"), "cpu-heavy": ("1","0"),
           "ram-heavy": ("0","16"), "bytes-only": ("0","0"),
           "tie-audit": ("8483/159781","0")}
CORPUS = ((60,62,64,67,69,67,64,62),
          (67,69,72,74,72,69,67,64),
          (74,72,69,67,64,62,64,60))


def features(score):
    p = [v[0] for v in score]
    dur = [v[1] for v in score]
    # Shape imitation: contours of three whole motifs as a public reproducible set.
    # Best match per 8-event section; 7 adjacent contour directions per section.
    ref_signs = [[(b>a)-(b<a) for a,b in zip(m,m[1:])] for m in CORPUS]
    evolution = 0
    for k in range(0,32,8):
        signs = [(b>a)-(b<a) for a,b in zip(p[k:k+7],p[k+1:k+8])]
        evolution += max(sum(a==b for a,b in zip(r,signs)) for r in ref_signs)
    E = R(evolution,28)
    # Bounded interval, rhythmic contrast, and cadential landing are explicit proxies.
    steps = R(sum(abs(a-b)<=7 for a,b in zip(p,p[1:])),31)
    contrasts = R(sum(a!=b for a,b in zip(dur,dur[1:])),31)
    resolution = R(sum(p[k] in (60,67,72) for k in (7,15,23,31)),4)
    Q = (steps+contrasts+resolution)/3
    N = R(len({score[k:k+4] for k in range(29)}),29)
    return E,Q,N


def vector(row):
    return tuple(R(row[k]) for k in ("E","Q","N")) + tuple(-row[k] for k in ("L","C","M"))


def _sha(d):
    return hashlib.sha256(d).hexdigest()


def _row(identifier):
    score = score_events(identifier)
    e,q,n = features(score)
    l,c,m = resources(identifier)
    packed = json.dumps(score, separators=(",", ":")).encode("ascii")
    return {"id":identifier, "operator":descriptor(identifier).decode("ascii"),
            "score_sha256":_sha(packed), "E":str(e),"Q":str(q),"N":str(n),
            "L":l,"C":c,"M":m}


def _feasible(row,profile):
    return all(row[k] <= limit for k,limit in zip(("L","C","M"),profile))


def _objective(row,x,y):
    return R(row["E"])*R(row["Q"])*R(row["N"])/(row["L"]+x*row["C"]+y*row["M"])


def solve(weights="balanced", profile="default", max_candidates=None, *, caps=None, alpha_beta=None):
    """None means complete; a smaller iteration budget reports 'unknown'."""
    if weights not in WEIGHTS or profile not in PROFILES:
        raise ValueError("unknown named profile or weight regime")
    profile_name = profile if caps is None else "custom"
    weight_name = weights if alpha_beta is None else "custom"
    bounds = PROFILES[profile] if caps is None else caps
    raw_weights = WEIGHTS[weights] if alpha_beta is None else alpha_beta
    if type(bounds) not in (list,tuple) or len(bounds)!=3 or any(
        type(c) is not int or not 0 <= c <= 10**6 for c in bounds
    ):
        raise ValueError("three nonnegative integer caps, each ≤10^6, required")
    if type(raw_weights) not in (list,tuple) or len(raw_weights)!=2 or any(
        type(w) is not str or not re.fullmatch(r"[0-9]{1,12}(?:/[1-9][0-9]{0,11})?",w)
        for w in raw_weights
    ):
        raise ValueError("two nonnegative rational weights required")
    x,y=map(R,raw_weights)
    if max_candidates is not None and (type(max_candidates) is not int or not 0 <= max_candidates <= len(IDS)):
        raise ValueError("bad maximum candidate count")
    count = len(IDS) if max_candidates is None else max_candidates
    rows = [_row(i) for i in IDS[:count]]
    base = {"scheme":SCHEME,"profile":profile_name,"caps":list(bounds),
            "weights":weight_name,"alpha_beta":[str(x),str(y)],"count":len(IDS),
            "evaluated":len(rows),"rows":rows}
    if count < len(IDS):
        return {**base, "status":"unknown", "reason":"enumeration budget not complete"}
    feasible = [row for row in rows if _feasible(row,bounds)]
    if not feasible:
        return {**base,"status":"no-feasible","frontier":[],"maximizers":[]}
    points = [(row["id"],vector(row)) for row in feasible]
    frontier = []
    for a,u in points:
        if not any(u!=v and all(l<=r for l,r in zip(u,v)) for b,v in points):
            frontier.append(a)
    objectives = {row["id"]:_objective(row,x,y) for row in feasible}
    upper = max(objectives.values())
    return {**base,"status":"optimal-within-grammar","frontier":frontier,
            "upper_bound":str(upper),"candidate_value":str(upper),"delta":str(R(0)),
            "objectives":{k:str(v) for k,v in objectives.items()},
            "maximizers":[k for k,v in objectives.items() if v==upper]}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--weights",choices=tuple(WEIGHTS),default="balanced")
    parser.add_argument("--profile",choices=tuple(PROFILES),default="default")
    parser.add_argument("--max-candidates",type=int)
    parser.add_argument("--caps",type=int,nargs=3,metavar=("B","TAU","M"))
    parser.add_argument("--alpha-beta",nargs=2,metavar=("ALPHA","BETA"))
    a=parser.parse_args()
    try:
        result=solve(a.weights,a.profile,a.max_candidates,caps=a.caps,alpha_beta=a.alpha_beta)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()

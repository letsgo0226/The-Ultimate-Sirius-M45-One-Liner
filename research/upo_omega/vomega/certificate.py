"""Provenance envelope and structural trace replay; primary search verifier is separate."""
import hashlib
from pathlib import Path
from optimizer import TM, TABLE, ETHICS_KEYS, LOSSES, digest, solve, _run, load_json
from evidence_graph import make
from verification.independent import verify
ROOT=Path(__file__).resolve().parent

def source_pins(root):
    out={}
    for name in ("alaje_manifest.json","sdg_framework_2026.json"):
        p=Path(root)/"sources"/name
        b=p.read_bytes()
        if len(b)>262144:raise ValueError("source local cap")
        out[name]=hashlib.sha256(b).hexdigest()
    return out

def present(root,problem):
    pins=source_pins(root)
    graph=make(root)
    s=load_json(Path(root)/"sources"/"sdg_framework_2026.json")
    if (s["counts"]["goals"],s["counts"]["targets"],s["counts"]["placements"])!=(17,169,251):
        raise ValueError("unreviewed official-source version")
    core=solve(problem)
    if not verify(problem,core):raise ValueError("independent optimization verification failed")
    histories={a["id"]:_run(a["ethics"])["trace"] for a in problem["actions"][:problem["budget"]]}
    return {"schema":"upo-research-receipt/1",
            "machine_version":{"id":"vOmega-m1","machine_hash":digest(TM)},
            "input_hash":core["input_hash"],
            "source_manifest":{"local_pins":pins,"evidence_graph_hash":digest(graph)},
            "transition_trace":histories,
            "candidate_domain":{"ids":[a["id"] for a in problem["actions"]],
                                "scenarios":problem["scenarios"],"type":"one-period synthetic exact-rational"},
            "constraints":{"ethics_order":list(ETHICS_KEYS),"external_intervention":False},
            "objective":{"vector":list(LOSSES),"robust":"componentwise max over listed scenarios",
                         "selection":"componentwise Pareto minimization; no aggregation"},
            "result":core,
            "optimality_scope":"ready finite candidates only; empty frontier on incomplete enumeration",
            "optimality_gap":None,
            "counterexample_fixtures":["coercive_fixture","missing_review","budget_incomplete"],
            "uncertainty":{"observed_policy_effects":False,"official_sdg_observations_included":False,
                           "alaje_audiovisual_complete":False},
            "resource_usage":{"actions_examined":len(core["examined"]),
                              "transitions":sum(len(x) for x in histories.values())},
            "termination_status":core["status"]}
def verify_trace_flags(problem,receipt):
    """No call to run/solve. Replay compiled rows for each expected immutable input."""
    hs=receipt.get("transition_trace")
    actions=problem["actions"][:problem["budget"]]
    if not isinstance(hs,dict) or set(hs)!={a["id"] for a in actions}:return False
    for a in actions:
        rows=hs[a["id"]]
        if not isinstance(rows,list) or len(rows)!=9:return False
        p=list(map(ord,a["ethics"]))+[257]
        q=TM["q0"];h=0
        for event in rows:
            if h>=len(p):return False
            read=p[h]; transition=TABLE.get((q,read))
            if transition is None:return False
            new,write,d=transition
            if event!=[q,h,read,new,write,d]:return False
            p[h]=write;h+=d;q=new
        if q!="HALT":return False
        f=chr(p[8]); core=receipt["result"]; i=a["id"]
        if f=="F" and i not in core["rejected"]:return False
        if f=="U" and i not in core["review"]:return False
    return True

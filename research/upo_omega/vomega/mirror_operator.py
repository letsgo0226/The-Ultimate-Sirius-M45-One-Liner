"""Content-addressed local research checkpoints: no automatic model/policy action."""
import argparse,json,os,tempfile
from pathlib import Path
from optimizer import canonical,digest,load_json,solve,validate
from verification.independent import verify

def material(problem,cert,parent=None):
    if not verify(problem,cert):raise ValueError("unverified result")
    gaps=[]
    if cert["status"]=="UNRESOLVED":gaps.append("CANDIDATE_BUDGET_INCOMPLETE")
    if cert["review"]:gaps.append("EVIDENCE_OR_ETHICAL_REVIEW")
    if cert["status"]=="NO_FEASIBLE_SOLUTION":gaps.append("NO_KNOWN_FEASIBLE_CASE")
    gaps.extend(["MODEL_IS_SYNTHETIC","POLICY_NOT_AUTHORIZED"])
    return {"schema":"upo-checkpoint/1","parent":parent,"problem":problem,
            "certificate":cert,"gaps":gaps,"real_world_actions_allowed":False}

def restore(root,pin):
    if type(pin) is not str or len(pin)!=64 or any(c not in "0123456789abcdef" for c in pin):
        raise ValueError("malformed checkpoint pin")
    x=load_json(Path(root)/(pin+".json"))
    if digest(x)!=pin:raise ValueError("checkpoint integrity")
    if x!=material(x["problem"],x["certificate"],x["parent"]):
        raise ValueError("checkpoint validation")
    return x

def save(root,problem,cert,parent=None):
    root=Path(root).resolve(strict=True)
    if not root.is_dir():raise ValueError("expected existing checkpoint directory")
    if parent is not None:restore(root,parent)
    x=material(problem,cert,parent)
    pin=digest(x); dst=root/(pin+".json")
    fd,tmp=tempfile.mkstemp(dir=root,prefix=".upo-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(canonical(x)+b"\n");f.flush();os.fsync(f.fileno())
        try:os.link(tmp,dst)
        except FileExistsError:
            if restore(root,pin)!=x:raise ValueError("unexpected checkpoint content")
        directory=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(directory)
        finally:os.close(directory)
    finally:
        os.unlink(tmp)
    return pin

def cli():
    p=argparse.ArgumentParser(description="Explicit local, synthetic checkpoint only.")
    sub=p.add_subparsers(dest="cmd",required=True)
    w=sub.add_parser("save")
    w.add_argument("folder");w.add_argument("problem");w.add_argument("--parent")
    r=sub.add_parser("restore");r.add_argument("folder");r.add_argument("pin")
    a=p.parse_args()
    if a.cmd=="save":
        data=load_json(a.problem); print(save(a.folder,data,solve(data),a.parent))
    else:print(json.dumps(restore(a.folder,a.pin),ensure_ascii=True,indent=2))
if __name__=="__main__":cli()

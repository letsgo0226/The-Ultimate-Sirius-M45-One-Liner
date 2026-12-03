"""One explicit bounded offline execution, optional verified local checkpoint."""
import argparse,json
from pathlib import Path
from optimizer import load_json
from certificate import present,verify_trace_flags
from mirror_operator import save
ROOT=Path(__file__).resolve().parent
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("problem")
    p.add_argument("--checkpoint-directory")
    p.add_argument("--parent")
    a=p.parse_args()
    problem=load_json(a.problem)
    report=present(ROOT,problem)
    if not verify_trace_flags(problem,report):raise ValueError("invalid compiled ethics trace")
    if a.checkpoint_directory:
        report["checkpoint_pin"]=save(a.checkpoint_directory,problem,report["result"],a.parent)
    elif a.parent:
        p.error("--parent requires --checkpoint-directory")
    print(json.dumps(report,indent=2,ensure_ascii=True))

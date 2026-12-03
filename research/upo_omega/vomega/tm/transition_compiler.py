"""Compile bounded fold-flag DSL to finite single-tape transition table."""
import argparse,json
from pathlib import Path
BLANK,SEP=256,257
T,F,U=map(ord,"TFU")
FLAGS=(T,F,U)
TERMINALS=("HALT","REJECT")
SPEC={"instruction":"fold-ethics-flags","arity":8}

def compile_machine(spec):
    """One record contains arity flags and one explicitly supplied separator."""
    if (type(spec) is not dict or set(spec)!=set(SPEC) or spec.get("instruction")!=SPEC["instruction"]
            or type(spec.get("arity")) is not int or not 1<=spec["arity"]<=16):
        raise ValueError("unsupported finite DSL")
    n=spec["arity"]
    states=[f"q{i}/{flag}" for i in range(n+1) for flag in FLAGS]
    rules=[]
    for i in range(n+1):
        for mode in FLAGS:
            q=f"q{i}/{mode}"
            for x in (*FLAGS,BLANK,SEP):
                if i<n and x in FLAGS:
                    y=F if F in (mode,x) else U if U in (mode,x) else T
                    rules.append([q,x,f"q{i+1}/{y}",x,1])
                elif i==n and x==SEP:
                    rules.append([q,x,"HALT",mode,0])
                else:
                    rules.append([q,x,"REJECT",x,0])
    return {"schema":"upo-byte-tm/1","q0":"q0/84","blank":BLANK,"separator":SEP,
            "final":list(TERMINALS),"states":states+list(TERMINALS),
            "rules":rules}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("spec",type=Path)
    p=parser.parse_args()
    raw=p.spec.read_bytes()
    if len(raw)>512:raise ValueError("spec cap")
    machine=compile_machine(json.loads(raw))
    print(json.dumps(machine,ensure_ascii=True,separators=(",",":"),sort_keys=True))

if __name__=="__main__":main()

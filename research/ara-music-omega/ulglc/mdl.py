"""Research-only finite MDL for observed binary annotations; no media fetching."""
import argparse, hashlib, itertools, json, math, re
from pathlib import Path
MODELS=("literal","constant","two-phase","three-phase","golden-Q64","sqrt-prime-Q64","spiral-Q64","grammar-parity")
WORDS=(r"\bEnglish\b",r"\bmeditat(?:ion|ions|e)\b",r"\blight[\s-]*work\b")
PS=(2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131)

def dataset(meta):
    rows=meta["episodes"]
    if not 6<=len(rows)<=32:raise ValueError("episode count")
    if any(r["uploader"]!="777ALAJE" for r in rows):
        raise ValueError("expected first-party title labels")
    return [tuple(int(bool(re.search(w,r["title"],re.I))) for w in WORDS) for r in rows]

def predict(name,theta,t,j):
    if name in MODELS[1:4]:
        p=MODELS.index(name);return theta[(t%p)*3+j]
    if name=="golden-Q64":return int((t*39+11*j)%64>=32)
    if name=="sqrt-prime-Q64":return int((math.isqrt(4096*PS[t])+11*j)%64>=32)
    if name=="spiral-Q64":
        return int(64+j*11+20*17**t*(1,0,-1,0)[t%4]//16**t>=72)
    if name=="grammar-parity":return (t+j).bit_count()%2
    raise ValueError("model")

def bits(n):
    return max(0,(n-1).bit_length())

def cost(rows,start,name,theta):
    if name=="literal":return 3*len(rows)
    b=0
    for j in range(3):
        k=sum(row[j]!=predict(name,theta,t,j) for t,row in enumerate(rows,start))
        b+=bits(len(rows)+1)+bits(math.comb(len(rows),k))
    return b

def digest(rows):
    return hashlib.sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()

def certificate(rows,split):
    if type(split) is not int or not 3<=split<=len(rows)-2:raise ValueError("split")
    if not 6<=len(rows)<=32 or any(len(row)!=3 or any(type(b) is not int or b not in (0,1) for b in row) for row in rows):
        raise ValueError("rows")
    probs=[]
    for idx,name in enumerate(MODELS):
        length=idx*3 if 1<=idx<=3 else 0
        for theta in itertools.product((0,1),repeat=length):
            c=cost(rows[:split],0,name,theta); d=cost(rows[split:],split,name,theta)
            probs.append({"model":name,"theta":list(theta),"law_bits":3,"parameter_bits":length,
                          "training_residual_bits":c,"holdout_residual_bits":d,
                          "training_total_bits":3+length+c})
    best=min(r["training_total_bits"] for r in probs)
    return {"kind":"metadata-mdl-v1","digest":digest(rows),"split":split,
            "tested":len(probs),"minimum_bits":best,"winners":[r for r in probs if r["training_total_bits"]==best],
            "literal":probs[0]}

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("index",type=Path)
    cli.add_argument("--split",type=int,default=21)
    cli.add_argument("--shuffle-seed",type=int)
    args=cli.parse_args()
    seq=dataset(json.loads(args.index.read_text()))
    if args.shuffle_seed is not None:
        import random
        random.Random(args.shuffle_seed).shuffle(seq)
    print(json.dumps({"rows":seq,"certificate":certificate(seq,args.split)},indent=2))

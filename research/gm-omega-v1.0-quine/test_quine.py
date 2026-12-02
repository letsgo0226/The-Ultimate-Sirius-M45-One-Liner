import itertools, json, pathlib, subprocess, shlex
p=pathlib.Path(__file__).with_name("GM-Omega-v1.0-Quine.sh")
assert p.stat().st_size <= 2048
def run(d=b""):
    return json.loads(subprocess.check_output(["bash",str(p)],input=d,timeout=10))
a=run()
assert a["source"]==shlex.split(p.read_text())[3]
n=int(a["code"],16); b=[]
while n>1:
    n,r=divmod(n-1,257); b.append(r)
assert n==1 and bytes(reversed(b))==a["source"].encode() and a["roundtrip"]
assert json.loads(subprocess.check_output(["python3","-I","-c",a["source"]],input=b"",timeout=10))==a
choices=[None]+list(itertools.product(range(1),[0,1],[-1,0,1]))
def score(v,y):
    tape={}; head=steps=0
    while steps<3:
        r=choices[v[tape.get(head,0)]]
        if r is None: break
        _,symbol,move=r
        tape[head]=symbol;head+=move;steps+=1
    fail=choices[v[tape.get(head,0)]] is not None or [[i,a] for i,a in sorted(tape.items()) if a]!=y
    return int(fail),steps,sum(i!=0 for i in v),list(v)
for y in ([[0,1]],[[0,2]],[]):
    d=dict(states=1,alphabet=[0,1],limit=3,tests=[[[],y]],budget=49)
    o=run(json.dumps(d).encode())
    best=min(score(v,y) for v in itertools.product(range(7),repeat=2))
    assert o["best"]==list(best) and o["checked"]==49 and o["solved"]==(best[0]==0)
    assert o["source"]==a["source"] and o["code"]==a["code"]
print("PASS: zero input, roundtrip, replay, size, 3 independent finite optima")

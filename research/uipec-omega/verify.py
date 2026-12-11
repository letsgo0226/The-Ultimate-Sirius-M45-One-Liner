"""Independent black-box oracle, with finite path and game-tree enumeration."""
import hashlib,itertools,json,os,random,shutil,subprocess,tempfile
from pathlib import Path
from fractions import Fraction

core=Path(__file__).resolve().parent/'UIPEC_Omega.sh'
raw=core.read_bytes()
assert 0<len(raw)<=2048 and raw.endswith(b'\n') and all(32<=c<=126 for c in raw[:-1])
rng=random.Random(7202)

def no_outside_area(td):
    return sorted(p.name for p in Path(td).iterdir())==['core.sh']

def ker(n,m,e):
    def loop(path):
        if path[-1] in path[:-1]: return True
        return any(m[q] and loop(path+[q]) for q in e[path[-1]])
    return [i for i in range(n) if m[i] and loop([i])]

def game(A,B,e,f):
    # Exhaust all relations on these small frames. Union of all
    # bisimulations is again a bisimulation; no pruning iteration.
    u=list(itertools.product(range(len(A)),range(len(B))))
    good=set()
    for bits in range(2**len(u)):
        rel={p for k,p in enumerate(u) if bits>>k&1}
        for a,b in rel:
            if A[a]!=B[b]:break
            if set(e[a])!={i for i,j in rel if i in e[a] and j in f[b]}:break
            if set(f[b])!={j for i,j in rel if i in e[a] and j in f[b]}:break
        else:good.update(rel)
    return [list(p) for p in sorted(good)]

with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'core.sh';p.write_bytes(raw)
    def call(*a,data=None,shell='sh',loc='C',ok=True):
        env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'LC_ALL':loc}
        pr=subprocess.run(([shell,'-f'] if shell in ('bash','zsh') else [shell])+[str(p),*a],
                          cwd=d,input=None if data is None else json.dumps(data).encode(),
                          env=env,capture_output=True,timeout=5)
        assert (pr.returncode==0)==ok,(a,data,pr.returncode,pr.stderr)
        return pr.stdout
    combo=0
    for sh,loc in itertools.product(('sh','dash','bash','zsh'),('C','C.UTF-8','zh_TW.UTF-8')):
        if not shutil.which(sh):continue
        assert call(shell=sh,loc=loc)==raw;combo+=1
    p.write_bytes(call());assert call()==raw and no_outside_area(d)
    def C(c,arg):return json.loads(call(c,data=arg))
    def profile(a,b,v):return [[a,b],[[v,1],[v,2],[v,3]]]
    P=[profile(a,b,v) for a,b,v in itertools.product(range(3),range(3),range(2))]
    for a,b in itertools.product(P,repeat=2):
        curves=lambda x:[sum(x[0][:i]) for i in range(3)]
        g,h=curves(a),curves(b)
        assert C('compare',[a,b])==[g[-1]==h[-1],g==h,a[1]==b[1],a==b]
    assert C('compare',[[[],[[0]]],[[0],[[0],[0]]]])==[False,False,False,False]
    pairs=[[],[0],[1],[0,1],[2,0],[0,0]]
    for a,k in itertools.product(pairs,pairs[1:]):
        prefix=sum(a);v=any(k);expect=[prefix,None if v else prefix,not(v or prefix)]
        assert C('risk',[a,k])==expect
    assert C('risk',[[10**400],[0]])==[10**400,10**400,False]
    assert C('risk',[[],[1]])==[0,None,False]
    # A summable positive rational example is a theorem counterexample,
    # beyond the CLI's nonnegative integer periodic-tail language.
    assert sum(Fraction(1,2**i) for i in range(1,50))==1-Fraction(1,2**49)
    for _ in range(90):
        a=[rng.choice(P) for i in range(rng.randrange(9))]
        b=[rng.choice(P) for i in range(rng.randrange(9))]
        m=[next((i for i,w in enumerate(b) if u==w),None) for u in a]
        assert C('transfer',[a,b])==[m,not any(u not in b for u in a),
                                      not any(u not in b for u in a) and not any(w not in a for w in b)]
    assert C('transfer',[[],[]])==[[],True,True]
    assert C('transfer',[[P[0],P[0]],[P[0]]])==[[0,0],True,True]
    assert C('transfer',[[P[1]],[P[0]]])==[[None],False,False]
    for _ in range(110):
        n=rng.randrange(6);m=[bool(rng.randrange(2)) for _ in range(n)]
        e=[[j for j in range(n) if rng.randrange(3)==0] for _ in range(n)]
        assert C('kernel',[m,e])==ker(n,m,e)
    assert C('kernel',[[True,True],[[1],[0]]])==[0,1]
    assert C('kernel',[[True,True],[[1],[]]])==[]
    for _ in range(80):
        n=rng.randrange(4);k=rng.randrange(4)
        a=rng.choices(P[:2],k=n);b=rng.choices(P[:2],k=k)
        e=[[j for j in range(n) if rng.randrange(2)] for _ in range(n)]
        f=[[j for j in range(k) if rng.randrange(2)] for _ in range(k)]
        assert C('bisim',[a,b,e,f])==game(a,b,e,f)
    assert C('bisim',[[P[0]],[P[0]],[[]],[[]]])==[[0,0]]
    assert C('bisim',[[P[0]],[P[0]],[[]],[[0]]])==[]
    bad=[('risk',[[],[]]),('risk',[[True],[0]]),('risk',[[-1],[1]]),
         ('compare',[[[1],[[9]]],P[0]]),('compare',[[[],[[True]]],P[0]]),
         ('transfer',[[[[],[[]]]],[]]),('kernel',[[True],[[2]]]),
         ('kernel',[[1],[[]]]),('kernel',[[True],[[False]]]),
         ('bisim',[[P[1]],[P[1]],[[0]],[]])]
    for c,a in bad:call(c,data=a,ok=False)
    assert no_outside_area(d)
print(len(raw),hashlib.sha256(raw).hexdigest(),combo,'shell/locale byte-exact quines plus second generation')
print('PASS: 325 comparisons, 32 periodic-tail checks, 93 transfers, 112 kernels, 82 bisimulations, 10 invalid inputs (654 CLI cases), one rational-series check')

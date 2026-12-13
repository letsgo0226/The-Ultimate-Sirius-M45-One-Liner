import subprocess as sp,json,pathlib,hashlib
p=pathlib.Path('JEP7.sh').read_bytes()
def run(*a,data=b'',bad=False):
 r=sp.run(['sh','JEP7.sh',*a],input=data,capture_output=True,timeout=5)
 assert bool(r.returncode)==bad,(a,r.stderr)
 return r.stdout
assert p.isascii() and p.count(b'\n')==1 and len(p)<=2048 and run()==p
assert run('test')==sp.check_output(['python3','-I','st01.py'])
for data in [b'',bytes(range(256)),b'\0\xff',p]:
 n=1
 for b in data:n=n*257+b+1
 assert run('G',data=data).strip()==hex(n).encode()
 assert run('D',hex(n))==data
for x in ['0','2','101','-1']:run('D',x,bad=True)
for e,y in [([],[]),([1,0],[]),([0,0,2],[0,2])]:
 assert json.loads(run('fix',json.dumps(e)))==y
run('fix','[1]',bad=True)
assert json.loads(run('solve','[[0,1],[2,1]]'))=={'0':0,'1':1,'2':0}
for w in ['[[0,1],[1,0]]','[[0,0]]','[[0],[0,1]]']:run('solve',w,bad=True)
r=[[0,0,1,1,-1],[1,0,2,2,1],[2,1,3,0,0]]
def tm(r,n):return json.loads(run('tm',json.dumps([r,0,0,{},n])))
assert tm(r,0)==[False,0,0,0,{}]
assert tm(r,3)==[True,3,3,0,{'-1':2}]
assert tm(r,2)==[False,2,2,0,{'0':1,'-1':2}]
assert tm([[0,0,0,0,1]],100)==[False,100,0,100,{}]
run('tm',json.dumps([r+r,0,0,{},1]),bad=True)
print(len(p),hashlib.sha256(p).hexdigest())

# Only execute our own fixed test bodies.
import sys
def execute(source, arg):
    return sp.check_output([sys.executable, '-I', '-c', source, arg], timeout=5)

for body in [
    'import sys;sys.stdout.buffer.write(e.encode())',
    'import sys;print(len(e)+int(sys.argv[1]))',
    'import sys;print("簡愛",e.count(chr(10)),int(sys.argv[1])**2)',
]:
    source = run('K', data=body.encode()).decode()
    transformed = 'e='+ascii(source)+'\n'+body
    assert source != transformed
    for arg in ['0','1','42','-5']:
        result = execute(source,arg)
        assert result == execute(transformed,arg)
        if 'buffer' in body:
            assert result == source.encode()

# Both observers see the same source and observation, yet states differ.
from itertools import product
tables = list(product(range(2), repeat=2))
count = 0
for a,b in product(tables,repeat=2):
    answers = [d for d in tables if all(d[w[i]]==i for w in (a,b) for i in range(2))]
    if not answers:
        failure=sp.run(["sh","JEP7.sh","solve",json.dumps([a,b])],capture_output=True,timeout=5)
        assert failure.returncode==1 and failure.stderr==b"conflict\n"
    raw = run('solve',json.dumps([a,b]),bad=not answers)
    if answers:
        count += 1
        assert json.loads(raw)==dict(zip(('0','1'),answers[0]))
    else:
        assert raw==b''
assert count==2
print('12 fixed-point comparisons, 16 world pairs passed')

assert sp.check_output([sys.executable,'-I','build_st07.py'])==p
def bits(rows,mode='bits'):
    return json.loads(run(mode,json.dumps(rows)))

assert bits([[0,0],[0,1]])==[1,[0,1]]
assert bits([[0,0,9],[0,1,9]],'clue')[0]==1
assert bits([[0,0,0],[0,1,1]],'clue')[0]==0
assert bits([[0,0],[0,0],[1,1]])[0]==0
assert bits([[0,i] for i in range(5)])[0]==3
for m,rows in [('bits',[]),('bits',[[0,False]]),('clue',[[0,0]]),('bits',[[0,1,2]])]:
    run(m,json.dumps(rows),bad=True)

# Independent oracle: try every assignment of b-bit words until one works.
def valid(rows,words):
    return all(o!=p or a!=b or r==s
               for (o,r),a in zip(rows,words) for (p,s),b in zip(rows,words))
def optimum(rows):
    for b in range(3):
        if any(valid(rows,w) for w in product(range(2**b),repeat=len(rows))):
            return b
cases=0
for rows in product(list(product(range(2),range(3))),repeat=3):
    b,w=bits(rows)
    assert b==optimum(rows) and len(w)==len(rows)
    assert all(0<=v<2**b for v in w) and valid(rows,w)
    cases+=1
print(cases,'three-world tables passed')

# Independent oracle: each conflicting pair must be separated by a read bit.
def check_hidden(t,answer):
    cols,witness=answer
    n=len(t[0])-2
    conflicts=[(i,j) for i,x in enumerate(t) for j,y in enumerate(t)
               if i<j and x[0]==y[0] and x[1]!=y[1]]
    def separates(c):
        return all(any(t[i][k+2]!=t[j][k+2] for k in c) for i,j in conflicts)
    if cols is None:
        i,j=witness
        assert (i,j) in conflicts and t[i][2:]==t[j][2:]
        return
    candidates=[[k for k in range(n) if mask>>k&1] for mask in range(1<<n)]
    assert witness is None and cols==min(filter(separates,candidates),key=lambda c:(len(c),c))

def batch(tables):
    raw=run('hidden',data=b''.join(json.dumps(t).encode()+b'\n' for t in tables))
    results=list(map(json.loads,raw.splitlines()))
    assert len(results)==len(tables)
    for t,result in zip(tables,results):
        check_hidden(t,result)
    return results

examples=[[[0,0,0],[0,1,0]],[[0,0,0],[0,1,1]],
          [[0,a^b,a,b] for a,b in product(range(2),repeat=2)],
          [[0,0],[1,1]],[[0,0],[0,1]],[[0,0,0,0],[0,1,1,1]]]
assert batch(examples)==[[None,[0,1]],[[0],None],[[0,1],None],[[],None],[None,[0,1]],[[0],None]]
tables=list(product(list(product(range(2),repeat=4)),repeat=3))
batch(tables)
for t in [[],[[0]],[[0,0],[0,1,0]],[[0,1,2]],[[True,0,1]]]:
    run('hidden',data=json.dumps(t).encode(),bad=True)
print(len(tables),'hidden tables, 6 examples and 5 rejection tests passed')

def cross(ts):
    raw=run('xref',data=b''.join(json.dumps(t).encode()+b'\n' for t in ts))
    results=list(map(json.loads,raw.splitlines()))
    assert len(results)==len(ts)
    for t,(cols,cert) in zip(ts,results):
        check_hidden(t,[cols,cert if cols is None else None])
        if cols is not None:
            decoder={tuple(key):v for key,v in cert}
            expected={(r[0],*(r[i+2] for i in cols)):r[1] for r in t}
            assert decoder==expected and len(cert)==len(expected)
    return results

rows=list(product([0],[0,1],['甲','乙','⋯⋯'],['a','b'],['','z']))
trials=list(product(rows,repeat=3))
for i in range(0,len(trials),512):
    cross(trials[i:i+512])
for n in range(1,9):
    t=[[0,sum(x)%2,*map(str,x)] for x in product(range(2),repeat=n)]
    # Each single-bit change flips parity, so every column is necessary.
    cols,cert=json.loads(run('xref',data=json.dumps(t).encode()))
    assert cols==list(range(n)) and cert==[[[0,*r[2:]],r[1]] for r in t]
train=[[0,0,'A','x'],[0,1,'B','y']]
test=[0,1,'A','y']
a,b=cross([train,train+[test]])
assert a[0]==[0] and b[0]==[1]
assert dict((tuple(k),v) for k,v in a[1])[(0,'A')]!=test[1]
cross([[[0,0],[1,1]],[[0,0],[0,1]],[[0,0,'⋯⋯'],[0,1,'⋯⋯']]])
for t in [[],[[0,0,None]],[[0,0,1]],[[0,0,'a'],[0,1]]]:
    run('xref',data=json.dumps(t).encode(),bad=True)
print(len(trials),'xref tables, parity 1..8, holdout counterexample passed')

# Independent oracle: after n steps from every start, the image consists
# exactly of cycle vertices. Verify coverage, uniqueness and edge direction.
def cycles(ts):
    raw=run('rec',data=b''.join(json.dumps(t).encode()+b'\n' for t in ts))
    answers=list(map(json.loads,raw.splitlines()))
    assert len(answers)==len(ts)
    for t,cs in zip(ts,answers):
        image=set(range(len(t)))
        for _ in t:
            image={t[v] for v in image}
        flat=[v for c in cs for v in c]
        assert len(flat)==len(image) and set(flat)==image
        for c in cs:
            assert c and [t[v] for v in c]==c[1:]+c[:1]
    return answers

from collections import Counter
stats=Counter()
for n in range(1,6):
    ts=list(product(range(n),repeat=n))
    for cs in cycles(ts):
        k=sum(len(c)==1 for c in cs)
        stats['none' if not k else 'multiple' if k>1 else
              'global' if len(cs)==1 else 'unique_with_cycle']+=1
rules=[['0101','0011'],['0100','0010'],['0000','0011'],['10']]
compiled=list(map(json.loads,sp.check_output([sys.executable,'-I','rules_st07.py'],
    input=b''.join(json.dumps(r).encode()+b'\n' for r in rules)).splitlines()))
assert compiled==[[0,2,1,3],[0,2,1,0],[0,0,1,1],[1,0]]
assert cycles(compiled)==[[[0],[1,2],[3]],[[0],[1,2]],[[0]],[[0,1]]]
for t in [[],[1],[-1],[False],{},[0.0]]:
    run('rec',data=json.dumps(t).encode(),bad=True)
print(sum(stats.values()),stats)

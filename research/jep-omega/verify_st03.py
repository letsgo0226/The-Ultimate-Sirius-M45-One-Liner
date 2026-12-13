import subprocess as sp,json,pathlib,hashlib
p=pathlib.Path('JEP3.sh').read_bytes()
def run(*a,data=b'',bad=False):
 r=sp.run(['sh','JEP3.sh',*a],input=data,capture_output=True,timeout=5)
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
        failure=sp.run(["sh","JEP3.sh","solve",json.dumps([a,b])],capture_output=True,timeout=5)
        assert failure.returncode==1 and failure.stderr==b"conflict\n"
    raw = run('solve',json.dumps([a,b]),bad=not answers)
    if answers:
        count += 1
        assert json.loads(raw)==dict(zip(('0','1'),answers[0]))
    else:
        assert raw==b''
assert count==2
print('12 fixed-point comparisons, 16 world pairs passed')

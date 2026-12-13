import subprocess as sp,json,pathlib,hashlib
p=pathlib.Path('JEP2.sh').read_bytes()
def run(*a,data=b'',bad=False):
 r=sp.run(['sh','JEP2.sh',*a],input=data,capture_output=True,timeout=5)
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

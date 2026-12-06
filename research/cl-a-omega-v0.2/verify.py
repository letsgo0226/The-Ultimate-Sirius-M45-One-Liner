import json,subprocess,itertools
from pathlib import Path
p=Path(__file__).with_name('CL-A-Omega.sh')
def run(*a,input=None):return subprocess.check_output(['sh',str(p),*a],timeout=5,input=input)
def code(e):
 b=json.dumps(e).encode();return hex(257**len(b)+sum((x+1)*257**(len(b)-1-i) for i,x in enumerate(b)))
b=p.read_bytes();assert len(b)<=2048 and run()==b
assert int(run('self'),16)==257**len(b)+sum((x+1)*257**(len(b)-1-i) for i,x in enumerate(b))
for w,d,x in itertools.product(range(2),(-1,0,1),range(2)):
 e={f'0,{x}':[1,w,d]};c=code(e);assert run('encode',json.dumps(e)).strip().decode()==c
 assert json.loads(run(c,json.dumps([x])))==[1,d,[[0,w]],True]
 assert json.loads(run(c,json.dumps([x]),'0'))==[0,0,[[0,x]],False]
e={'0,1':[0,1,1],'0,0':[1,1,0]};c=code(e);x=json.dumps([1]*100001)
assert json.loads(run(c,'-','100000',input=x.encode()))[-1] is False
assert json.loads(run(c,'-',input=x.encode()))[:2]==[1,100001]
assert json.loads(run(c,'-',input=x.encode()))[-1] is True
print('PASS 12 transition cases, zero budget, 100002-step halt, quine, encoding;',len(b),'bytes')

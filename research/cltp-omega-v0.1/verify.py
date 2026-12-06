import subprocess,itertools
from pathlib import Path
p=Path(__file__).with_name('CLTP-Omega.sh')
def run(*a,data=b''):return subprocess.check_output(['sh',str(p),*a],input=data,timeout=5)
b=p.read_bytes();assert len(b)<=2048 and run()==b
for x in (b'',bytes(range(256)),b):
 c=run('encode',data=x);assert int(c,16)==257**len(x)+sum((v+1)*257**(len(x)-1-i) for i,v in enumerate(x));assert run('decode',data=c)==x
assert run('decode',data=run('self'))==b
for r,w,d in itertools.product('01_','01_',(-1,0,1)):
 m=f'q {r}\nq {r} h {w} {d}\n'.encode();assert run('run',data=m)==(f'HALT 1 h {d}\n'+('' if w=='_' else f'0 {w}\n')).encode();assert run('0',data=m).startswith(b'BUDGET 0')
assert run('100001',data=b'q\nq _ q _ 1\n')==b'BUDGET 100001 q 100001\n'
print('PASS: 27 transitions, 27 zero budgets, 3 encoding cases, self, quine, 100001 steps;',len(b),'bytes')

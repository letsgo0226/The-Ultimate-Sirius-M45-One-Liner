import runpy,subprocess,json
from pathlib import Path
if not __debug__:raise SystemExit(1)
s=runpy.run_path('service.py')
ledger=s['reconcile']
raw=Path('certificate.json').read_bytes()
def reject(fn,*args):
    try:fn(*args)
    except ValueError:return
    raise AssertionError('unexpected acceptance')
p=['p','sample-A','PAID','USD',900]
q=['q','sample-B','PAID','USD',900]
r=['r','sample-A','REFUND','USD',400]
assert ledger([[r],[p,q],[r,p]])=={'sample-A':500,'sample-B':900}
assert ledger([[p,r],[['s',*r[1:4],500]]])=={'sample-A':0}
for rows in [[r],[p,['p',*q[1:]]],[p,['x',*p[1:]]],[p,r,['y',*r[1:4],501]],[p,r,[*r[:4],200]]]+[[p[:i]+[x]+p[i+1:]] for i,x in enumerate([' ','other','PENDING','EUR',True])]:
    reject(ledger,[rows])
for rows in [[],[q],[p,r]]:reject(s['render'],[rows],raw)
for key in ['months','runs','source','core']:
    x=json.loads(raw)
    if key=='months':x[key][0]['quarters']=[2,0]
    elif key=='runs':x[key]['risk-10']['daily_micro'][0]+=1
    else:x[key]='0'*64
    reject(s['render'],[[p]],(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode())
def R(e):
    return subprocess.run(['sh','core.sh','R'],input=json.dumps(e).encode(),capture_output=True,timeout=4)
grid=[[2,0],[0,2],[1,1],[2,1],[1,2]]
for i,w in enumerate(grid):
    for r0,d0 in [(1501,1500),(1500,1500),(5000,1501),(-1,0),(0,0)]:
        e=[[0,0]]*5
        e[i]=[r0,d0]
        assert json.loads(R(e).stdout)==(w if r0==1501 else [0,0])
assert json.loads(R([[1,0]]*5).stdout)==[2,0]
for bad in [[],{},[[1,0]]*6]+[[x]*5 for x in [[True,0],[1,-1],[1,10001],[1.0,0],[0],[-10001,0]]]:
    z=R(bad)
    assert z.returncode and not z.stdout
sim=runpy.run_path('simulate.py')
assert sim['choose']([[[0,100,100],[0,100,100]]]*365)[1]==[0,0]
# A benign rising training path followed by a synchronized 60% crash
hist=[[[0,100+i,101+i]]*2 for i in range(365)]
w=sim['choose'](hist)[1]
loss=sim['metrics'](sim['path']([[[0,100,40]]*2],w,10))
assert w==[2,1] and loss[1]>4500
print('PASS 15 ledger/gate, 4 tamper, 35 selector, 2 synthetic paths. Crash',w,loss)

import subprocess,json,runpy,itertools,shutil,tempfile
from pathlib import Path
if not __debug__:raise SystemExit(1)
A=runpy.run_path('audit.py')
net=runpy.run_path('service.py')['net']
def run(x):
    return subprocess.run(['sh','core.sh','D'],input=json.dumps(x).encode(),capture_output=True,timeout=5)
def check(h,m):
    w=json.loads(run([h,m]).stdout)
    assert w==A['best'](h,m)
    assert (w==[0,0])==all(min(p)<-h or 99*sum(p[:12])+12*min(p)<=0 for p in m)
    return w
for i,(r,d) in itertools.product(range(5),[(0,0),(10,990),(10,989),(11,991),(-1,1),(100,990)]):
    m=[[0]*13 for _ in range(5)]
    m[i]=[r]*12+[-d]
    check(990,m)
assert check(5000,[[100]*12+[-5000]]*5)==[2,0]
assert check(4999,[[100]*12+[-5000]]*5)==[0,0]
good=[[0]*13]*5
for x in [None,{},[-1,good],[True,good],[10001,good],[10,good[:4]],[10,good*2]]+[[10,[p]*5] for p in [[0]*12,[True]*13,[0.5]*13,[-10001]*13,[10**9+1]*13]]:
    z=run(x)
    assert z.returncode and not z.stdout
raw=Path('certificate.json').read_bytes()
for key in ['source','weights','training','terminal','daily']:
    t=json.loads(raw)
    plan,runs=t['paths']['0-5000']
    if key=='source':t['inputs']['core.sh']='fake'
    if key=='weights':plan[0][1][0]+=1
    if key=='training':plan[0][2][0][0]+=1
    if key=='terminal':runs['10'][0]+=1
    if key=='daily':runs['10'][2][0]+=1
    try:A['verify']((json.dumps(t,sort_keys=True,separators=(',',':'))+'\n').encode())
    except ValueError:continue
    raise AssertionError
# A shared 60% shock misses single-market total losses. Two 30% losses compound.
sim=runpy.run_path('replay.py')
for i in [0,1]:
    m=[[100 if j==i else 0]*12+[-3004 if j<3 else -4506] for j in range(5)]
    w=check(3500,m)
    assert w==sim['grid'][i]
    paired=[[[0,100,40],[0,100,40]]]
    impaired=[[[0,100,100],[0,100,100]]]
    impaired[0][i][2]=0
    def value(rows):return next(sim['path'](rows,w,10))
    assert 1-value(paired)<.35<1-value(impaired)
    assert 1-value(paired)**2>.35
    m[i][-1]=-5000
    assert check(3500,m)==[0,0]
assert net(3,0)<0<=net(4,0) and net(5,1)<0<=net(6,1)
for args in [(1,2),(True,0),(-1,0)]:
    try:net(*args)
    except ValueError:continue
    raise AssertionError
with tempfile.TemporaryDirectory() as d:
    for f in ['../tests.py','../study.py','core.sh']:
        shutil.copy(f,d)
    subprocess.run(['python3','-I','tests.py'],cwd=d,timeout=45,check=True)
# Run historical R and ledger checks against this core and its historical fixtures.
with tempfile.TemporaryDirectory() as d:
    for f in ['../st19/checks.py','../st19/service.py','../st19/simulate.py','../st19/audit.py','../st19/certificate.json','core.sh']:
        shutil.copy(f,d)
    # Original audit reads its archive relative to the fixture directory.
    # Execute under a nested temporary tree so the archive is available.
    sub=Path(d)/'suite'
    sub.mkdir()
    for p in Path(d).glob('*.*'):p.rename(sub/p.name)
    (Path(d)/'history').mkdir()
    shutil.copy('../history/GM-FINANCE-ST01.zip',Path(d)/'history')
    cert=json.loads((sub/'certificate.json').read_bytes())
    import hashlib
    cert['core']=hashlib.sha256(Path('core.sh').read_bytes()).hexdigest()
    (sub/'certificate.json').write_text(json.dumps(cert,sort_keys=True,separators=(',',':'))+'\n')
    subprocess.run(['python3','-I','checks.py'],cwd=sub,timeout=45,check=True)
print('ST29 selector, negative inputs, five mutations, stress and service checks passed')

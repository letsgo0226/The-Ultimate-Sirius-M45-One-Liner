import json,subprocess,runpy,tempfile,shutil
from pathlib import Path
from itertools import product
if not __debug__:raise SystemExit(1)
def reject(fn,*args):
    try:fn(*args)
    except ValueError:return
    raise AssertionError
def cli(x):
    return subprocess.run(['sh','core.sh','P'],input=json.dumps(x).encode(),capture_output=True,timeout=4)
for v,h in [(i,100) for i in range(84,101)]+[(10**18-1,10**18),(1,1),(851,1000)]:
    n=int(cli([v,h]).stdout)
    assert n==max([0]+[i for i in range(101) if v*(100-i)>=85*h])
for x in [[],[0,0],[10,9],[1,10**18+1],[True,1],[1.0,2],{},[1,2,3]]:
    z=cli(x)
    assert z.returncode and not z.stdout
# Exhaustively compare integer closed form to reserve inequality; enumerate shock paths.
pairs=0
for h in range(1,501):
    for v in range((85*h+99)//100,h+1):
        n=100-((85*h+v-1)//v)
        assert v*(100-n)>=85*h>v*(99-n)
        pairs+=1
# Preserve the first failed path of the original settlement rule.
z=10000
peak=z
for r in (50,50,200,200,200,0):
    j=max(i for i in range(16) if z*(100-i)>=85*peak)
    z=z*(10000+j*(r-100))//10000
    peak=max(peak,z)
assert (peak,z)==(11165,9490) and 100*z<85*peak
paths=0
for shocks in product((0,50,100,200),repeat=6):
    v=h=10000
    for r in shocks:
        j=max(i for i in range(16) if v*(100-i)>=85*h)
        exposed=v*j//100
        v=v-exposed+exposed*r//100
        h=max(v,h)
        assert 100*v>=85*h
    paths+=1
assert 85*85<8500
assert 85*99<8500
assert 85*100<85*115
print(pairs,'feasible pairs;',paths,'six-month paths. Fixed 15%, cash impairment and intramonth-peak counterexamples confirmed')
check=runpy.run_path('audit.py')['verify']
for i in range(6):
    a=json.loads(Path('certificate.json').read_bytes())
    a['paths']['10'][0][i]='tamper'
    reject(check,(json.dumps(a,sort_keys=True)+'\n').encode())
inspect=runpy.run_path('product.py')['inspect']
audit=runpy.run_path('customer_check.py')['verify']
rows=Path('rows.csv').read_bytes()
for name,report,n in [('claims.csv','findings.json',3),('corrected.csv','clean.json',0)]:
    result=inspect(rows,Path(name).read_bytes())
    assert json.dumps(result,sort_keys=True)+'\n'==Path(report).read_text()
    assert audit(['rows.csv',name,report])==n
reject(audit,['rows.csv','claims.csv','clean.json'])
for bad in [rows+b'A1,ALPHA,1\n',rows+b'=A,B,2\n',rows+b'A,B,0.5\n',rows+b'A,B,01\n',b'x'*250001]:
    reject(inspect,bad,Path('claims.csv').read_bytes())
reject(inspect,rows,b'group,cents\nA,1\nA,2\n')
# Replay the unmodified ST29 harness with the candidate on a disposable copy.
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)/'finance'
    shutil.copytree('..',dest,ignore=shutil.ignore_patterns('st39','__pycache__'))
    work=dest/'st29'
    shutil.copy('core.sh',work/'core.sh')
    for name in ('replay.py','audit.py','check.py'):
        subprocess.run(['python3','-I',name],cwd=work,check=True,timeout=50)
    old=json.loads(Path('../st29/certificate.json').read_bytes())
    new=json.loads((work/'certificate.json').read_bytes())
    assert old['paths']==new['paths']
print('PASS historical paths, malformed inputs, certificate mutations and product checks')

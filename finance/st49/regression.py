import tempfile,subprocess,runpy,json,shutil,hashlib
from pathlib import Path
if not __debug__:raise SystemExit(1)
def invoke(path,argv,body):
    result=subprocess.run(['sh',path,*argv],input=body,capture_output=True,timeout=6)
    return result.returncode,result.stdout
base='../st39/core.sh'
assert hashlib.sha256(Path(base).read_bytes()).hexdigest()=='17c497fb9ee6c2f6d7aef8d0c56cb695d239bb34f52b4fd465287d2ef03c500a'
tool=runpy.run_path('build.py')
with tempfile.TemporaryDirectory() as d:
    file=Path(d)/'candidate.sh'
    for mask in range(64):
        raw=tool['emit'](tool['generate'](mask))
        file.write_bytes(raw)
        assert invoke(file,[],b'')==(0,raw)
cases=[(['G'],b) for b in (b'',bytes(range(256)),b'x'*4096,b'x'*4097)]
for mode in 'PRDLB':
    cases.extend([([mode],raw) for raw in (b'',b'{}',b'[]',b'null',b'['*1200,b'0'*100001)])
def add(mode,item):cases.append(([mode],json.dumps(item).encode()))
for v in (0,1,84,85,99,100,101,True,1.0):add('P',[v,100])
for d in (0,1,1499,1500,1501,10000,10001):
    add('R',[[1600,d]]*5)
    add('D',[d,[[100]*12+[-1500]]*5])
for i in (True,1,900,901):
    add('L',[['a','demo','PAID','USD',900],['b','demo','REFUND','USD',i]])
for f in (0,10,30,100):
    for k in (-20,-1,0,5,20,3):add('B',[[[100+i,101+i] for i in range(30)],f,[k]*10])
for a,b in cases:assert invoke(base,a,b)==invoke('core.sh',a,b)
print('Exact source replay for 64 variants. CLI differentials',len(cases))
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)/'finance'
    shutil.copytree('..',dest,ignore=shutil.ignore_patterns('st49','__pycache__'))
    work=dest/'st39'
    shutil.copy('core.sh',work/'core.sh')
    for name in ('replay.py','audit.py','tests.py'):
        subprocess.run(['python3','-I',name],cwd=work,check=True,timeout=65)
    assert json.loads((work/'certificate.json').read_bytes())['paths']==json.loads(Path('../st39/certificate.json').read_bytes())['paths']
    print('ST39 paths match; historical nested fixtures passed')

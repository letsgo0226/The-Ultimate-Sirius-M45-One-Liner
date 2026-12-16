import runpy, tempfile, json, copy, zipfile, subprocess
from pathlib import Path
from datetime import date
if not __debug__:raise SystemExit(1)
lib=runpy.run_path('delivery.py')
pin='6dd75d46192ab1c2967aeb5e03331c513a9173ae794ad9b902d3fdd4f197c34b'
day=date(2026,12,16)
a,b=json.loads(Path('rotation.json').read_bytes())
data=Path('CSV-Review-ST69.zip').read_bytes()
assert a['policy']['key'] in b['policy']['revoked']
for i,x in enumerate((a,b),1):
    assert lib['validate'](x,data,pin,day,i)['epoch']==i
def reject(*args):
    try:lib['validate'](*args)
    except ValueError:return
    raise AssertionError('accepted')
reject(a,data,pin,day,2)
reject(b,data+b'!',pin,day,2)
reject(b,data,'0'*64,day,2)
for d in [date(2026,12,15),date(2027,3,16)]:reject(b,data,pin,d,2)
reject(dict(b,signature=a['signature']),data,pin,day,2)
for field,val in [('revoked',[]),('epoch',3),('key',a['policy']['key'])]:
    obj=copy.deepcopy(b)
    obj['policy'][field]=val
    reject(obj,data,pin,day,2)
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    def send():return lib['deliver'](dest,pin,day,2)
    assert send()==send()
    kit,=dest.iterdir()
    assert kit.read_bytes()==data
    with zipfile.ZipFile(kit) as z:
        assert sorted(z.namelist())==sorted('CSV-Review.html SHA256SUMS START.md claims.csv corrected.csv customer_check.py rows.csv'.split())
        z.extractall(dest)
    subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=dest,check=True)
    subprocess.run(['node',Path('test_ui.mjs').resolve()],cwd=dest,check=True,timeout=30)
    kit.write_bytes(b'conflict')
    try:send()
    except ValueError:pass
    else:raise AssertionError
    assert kit.read_bytes()==b'conflict'
print('PASS rotation, nine invalid releases, repeat delivery and no overwrite')
cert=json.loads(Path('certificate.json').read_bytes())
assert cert['simulation'] is True and cert['observed_customers'] is None
assert set(cert['scenarios'])=={'none','weak','base','strong'}
for name,r,adds in [('none',80,[0]*3),('weak',80,[5,3,1]),('base',90,[12,9,5]),('strong',95,[18,14,11])]:
    # Integer cohort sum. A cohort of age k appears in 12-k months.
    scale=100**11
    months=sum((12-k)*r**k*100**(11-k) for k in range(12))
    net={'0':0}
    for price,n in zip([500,900,1500],adds):
        net[str(price)]=months*n*(price-100)//scale-3600*n-60000
    assert cert['scenarios'][name]==dict(net=net,best=max(net,key=net.get))
print('PASS independent cohort sums and optimum including abstention')

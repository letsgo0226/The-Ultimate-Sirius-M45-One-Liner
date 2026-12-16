import runpy,subprocess,json
s=runpy.run_path('study.py')
check,call=s['check'],s['call']
def reject(mode,data):
    r=subprocess.run(['sh','core.sh',mode],input=data if isinstance(data,bytes) else json.dumps(data).encode(),capture_output=True,timeout=4)
    assert r.returncode and not r.stdout
flat=[[100,100]]*20
assert check(flat+[[100,200]],[5],0)==(1000,0,0)
assert check(flat+[[100,50],[10,10]],[0,-1],0)==(100,-.9,2)
assert check(flat+flat,[-1]*20,30)==(1000,0,0)
assert check(flat+flat,[0]*20,10)[0]<1000
assert check(flat+[[100,110],[110,55]],[5,5],0)==(500,-.5,2)
assert s['select'](flat*19+flat[:5])==-1
for x in [[],[flat,0,[]],[flat*2,True,[0]*20],[flat*2,10,[False]*20],[flat*2,10,[4]*20],[flat*2,10,[0]],[flat+[[0,1]],10,[0]],[flat+[[1,float('nan')]],10,[0]],b'['*1200,b' '*100001]:
    reject('B',x)
p=['id','demo','PAID','USD',900]
r=['r','demo','REFUND','USD',200]
assert call('L',[p,p])==900
assert call('L',[r,p,r])==700
assert call('L',[r,p,['s',*r[1:4],700]])==0
for batch in [[],[r],[p,['q',*p[1:]]],[p,r,[*r[:4],201]],[p,[*r[:4],True]],[p,r,['s',*r[1:4],701]]]+[[p[:i]+[x]+p[i+1:]] for i,x in enumerate(['','bad','SENT','EUR',899])]:
    reject('L',batch)
reject('unknown',[])
reject('G',b'0'*4097)
for b in [b'',bytes(range(256))*16]:
    assert int(subprocess.check_output(['sh','core.sh','G'],input=b,timeout=5))==len(b)
print('6 market fixtures, 10 malformed markets, 14 ledger cases, 4 CLI and codec checks passed')

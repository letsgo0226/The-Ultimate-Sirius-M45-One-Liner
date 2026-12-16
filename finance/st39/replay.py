import runpy,hashlib,json,subprocess
from pathlib import Path
from fractions import Fraction as F
def monthly():
    groups=runpy.run_path('../st29/replay.py')['data']()
    for name,days in groups.items():
        yield name,[F(days[-1][a][2],days[0][a][1]) for a in (0,1)]
def replay():
    months=dict(monthly())
    names=list(months)
    paths={}
    for fee in (0,10,30):
        v=h=10**9
        log=[]
        def profit(i,x,y):
            a,b=months[names[i]]
            return ((a*x+b*y)*F(10000-fee,10000)**2-x-y)/100
        for i in range(12,35):
            if 100*v<85*h:raise ValueError('breach')
            cap=int(subprocess.check_output(['sh','core.sh','P'],input=json.dumps([v,h]).encode(),timeout=4))
            def score(x,y):
                return 99*sum(profit(k,x,y) for k in range(i-12,i))-12*F(x+y,100)
            x,y=max(((x,y) for x in range(cap+1) for y in range(cap-x+1)),key=lambda w:score(*w))
            v+=profit(i,100*(v*x//100),100*(v*y//100))//1
            h=max(h,v)
            assert 100*v>=85*h
            log.append([names[i],cap,x,y,v,h])
        paths[str(fee)]=log
    return dict(paths=paths,inputs={f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in ('core.sh','../history/GM-FINANCE-ST01.zip')})
if __name__=='__main__':
    a=replay()
    for k,p in a['paths'].items():print(k,p[-1],sum(x+y>0 for _,_,x,y,v,h in p),max(1-v/h for _,_,x,y,v,h in p))
    Path('certificate.json').write_text(json.dumps(a,sort_keys=True)+'\n')

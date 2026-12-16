"""Offline research. Whole calendar months, BTC and ETH, no live feeds."""
from pathlib import Path
from hashlib import sha256
from datetime import date
import json,subprocess,zipfile
from fractions import Fraction as F
from itertools import groupby

archive=Path('../history/GM-FINANCE-ST01.zip')
grid=[[2,0],[0,2],[1,1],[2,1],[1,2]]
def data():
    series=[]
    with zipfile.ZipFile(archive) as z:
        for asset in ['BTC','ETH']:
            rows=[r for line in z.read(asset+'USDT.jsonl').splitlines() for r in json.loads(line,parse_float=F)]
            series.append(rows[20:])
    assert len(series[0])==len(series[1])==1065
    groups={}
    for i,(a,b) in enumerate(zip(*series)):
        assert a[0]==b[0]==1704067200000+86400000*i
        key=date.fromordinal(date(2024,1,1).toordinal()+i).isoformat()[:7]
        groups.setdefault(key,[]).append([a,b])
    return groups

def path(month,w,fee):
    g=F(10000-fee,10000)
    cash=1-F(sum(w),4)
    units=[F(q,4)*g/r[1] for q,r in zip(w,month[0])]
    for i,pair in enumerate(month):
        yield cash+sum(u*r[2] for u,r in zip(units,pair))*(g if i+1==len(month) else 1)

def select(limit,rows):
    return json.loads(subprocess.check_output(['sh','core.sh','D'],input=json.dumps([limit,rows]).encode(),timeout=5))

def replay():
    groups=data()
    names=list(groups)
    train=[[(list(path(m,w,10))[-1]-1)*10000//1 for m in groups.values()] for w in grid]
    result={}
    for residual,limit in [(0,1500),(0,5000),(0,7500),(4000,3500)]:
        plan=[]
        for i in range(12,len(names)):
            inputs=[t[i-12:i]+[(residual*F(999,1000)**2-10000)*sum(w)//4] for t,w in zip(train,grid)]
            w=select(limit,inputs)
            plan.append([names[i],w,inputs])
        runs={}
        for fee in [0,10,30]:
            peak=v=1
            dd=0
            daily=[]
            for name,w,_ in plan:
                base=v
                for factor in path(groups[name],w,fee):
                    v=base*factor
                    peak=max(peak,v)
                    dd=max(dd,1-v/peak)
                    daily.append(round(v*1000000))
            runs[str(fee)]=[round((v-1)*10000),round(dd*10000),daily]
        result[f'{residual}-{limit}']=[plan,runs]
    return dict(inputs={str(p):sha256(p.read_bytes()).hexdigest() for p in [archive,Path('core.sh')]},paths=result)
if __name__=='__main__':
    x=replay()
    for k,(p,r) in x['paths'].items():print(k,sum(sum(w)>0 for _,w,_ in p),[z[:2] for z in r.values()])
    Path('certificate.json').write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')

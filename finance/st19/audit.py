"""Independent Decimal replay. No imports from the simulator or Shell core."""
from decimal import Decimal as D
from datetime import date,timedelta
from pathlib import Path
import json,zipfile,hashlib,sys
if not __debug__: raise SystemExit('Assertions required')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
source='../history/GM-FINANCE-ST01.zip'
def expected():
    assert digest(source)=='2e8cc9329a8840ae716e30b80747395940ffe93e326612bfa50dd0601fcf078a'
    series=[]
    with zipfile.ZipFile(source) as z:
        for name in ['BTCUSDT','ETHUSDT']:
            a={}
            for line in z.read(name+'.jsonl').splitlines():
                for t,o,c in json.loads(line,parse_float=D):
                    d=date(1970,1,1)+timedelta(days=t//86400000)
                    assert d not in a and t%86400000==0
                    a[d]=(D(o),D(c))
            series.append(a)
    def factors(start,n,weights,cost):
        net=D(10000-cost)/10000
        for j in range(n):
            total=D(1)
            for s,w in zip(series,weights):
                ratio=s[start+timedelta(days=j)][1]/s[start][0]
                total+=D(w)*(ratio*net**(1+(j==n-1))-1)/4
            yield total
    def stats(curve):
        high=D(1)
        loss=D(0)
        for x in curve:
            high=max(high,x)
            loss=max(loss,(high-x)/high)
        return [round((curve[-1]-1)*10000),round(loss*10000)]
    grid=[[2,0],[0,2],[1,1],[2,1],[1,2]]
    months=[]
    dates=[]
    for j in range(23):
        a=date(2025+j//12,1+j%12,1)
        n=((a+timedelta(days=31)).replace(day=1)-a).days
        dates.append(a)
        train=[stats(list(factors(a-timedelta(days=365),365,w,10))) for w in grid]
        gains=[r-d if d<=1500 else -1 for r,d in train]
        choice=grid[gains.index(max(gains))] if max(gains)>0 else [0,0]
        months.append(dict(month=a.strftime('%Y-%m'),training=train,quarters=choice,days=n))
    runs={}
    for key,w in dict(cash=[0,0],btc=[2,0],eth=[0,2],half=[1,1],risk=None).items():
        for fee in [0,10,30]:
            curve=[]
            for a,m in zip(dates,months):
                base=curve[-1] if curve else D(1)
                curve.extend(base*y for y in factors(a,m['days'],w or m['quarters'],fee))
            assert len(curve)==699
            runs[key+'-'+str(fee)]=dict(summary=stats(curve),daily_micro=[round(x*1000000) for x in curve])
    return dict(source=digest(source),core=digest('core.sh'),runs=runs,months=months)

def verify(raw):
    target=json.dumps(expected(),sort_keys=True,separators=(',',':'))+'\n'
    if raw!=target.encode():raise ValueError('certificate mismatch')
    return json.loads(raw)

if __name__=='__main__':
    verify(Path('certificate.json').read_bytes())
    print('Verified 115 training scores, 23 choices, 15 paths, 10485 daily marks')

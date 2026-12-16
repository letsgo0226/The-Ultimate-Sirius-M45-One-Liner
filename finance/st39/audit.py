from decimal import Decimal as D,getcontext
import hashlib,json,zipfile
from pathlib import Path
from datetime import date,timedelta
getcontext().prec=50
def expected():
    source='../history/GM-FINANCE-ST01.zip'
    inputs={k:hashlib.sha256(Path(k).read_bytes()).hexdigest() for k in ('core.sh',source)}
    if inputs[source]!='2e8cc9329a8840ae716e30b80747395940ffe93e326612bfa50dd0601fcf078a':raise ValueError
    relative=[]
    dates=[date(2024+i//12,i%12+1,1) for i in range(36)]
    with zipfile.ZipFile(source) as z:
        for symbol in ['BTCUSDT','ETHUSDT']:
            d={date(1970,1,1)+timedelta(days=t//86400000):(D(o),D(c)) for line in z.read(symbol+'.jsonl').splitlines() for t,o,c in json.loads(line,parse_float=D)}
            relative.append([d[end-timedelta(days=1)][1]/d[start][0] for start,end in zip(dates,dates[1:])])
    paths={}
    for cost in (0,10,30):
        returns=[[x*(1-D(cost)/10000)**2-1 for x in asset] for asset in relative]
        curve=[10**9]
        records=[]
        for i in range(12,35):
            wealth=curve[-1]
            cap=max(j for j in range(101) if (100-j)*wealth>=85*max(curve))
            scores=[0]+[sum(series[i-12:i])*D('0.99')/12-D('0.01') for series in reversed(returns)]
            picked=scores.index(max(scores))
            x,y=[(0,0),(0,cap),(cap,0)][picked]
            gain=returns[0][i]*(wealth*x//100)+returns[1][i]*(wealth*y//100)
            curve.append(int(wealth+gain))
            records.append([dates[i].strftime('%Y-%m'),cap,x,y,curve[-1],max(curve)])
        paths[str(cost)]=records
    return dict(inputs=inputs,paths=paths)
def verify(raw):
    if raw!=(json.dumps(expected(),sort_keys=True)+'\n').encode():raise ValueError('certificate mismatch')
if __name__=='__main__':
    verify(Path('certificate.json').read_bytes())
    print('69 monthly states verified')

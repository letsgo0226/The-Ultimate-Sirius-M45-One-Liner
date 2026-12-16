"""Independent reconstruction from dates and Decimal price relatives."""
from datetime import date,timedelta
from decimal import Decimal as D,ROUND_FLOOR,getcontext
from pathlib import Path
import hashlib,json,zipfile
getcontext().prec=48
def floor(x):return int(x.to_integral_value(rounding=ROUND_FLOOR))
def best(limit,rows):
    scores=[0]
    for row in rows:
        # Enumerate every extreme point of the contamination simplex.
        worst=min(99*sum(row[:-1])+12*y for y in row)
        scores.append(worst if all(y>=-limit for y in row) else -1)
    return [[0,0],[2,0],[0,2],[1,1],[2,1],[1,2]][scores.index(max(scores))]

def expected():
    src='../history/GM-FINANCE-ST01.zip'
    hashes={k:hashlib.sha256(Path(k).read_bytes()).hexdigest() for k in [src,'core.sh']}
    if hashes[src]!='2e8cc9329a8840ae716e30b80747395940ffe93e326612bfa50dd0601fcf078a':raise ValueError
    prices=[]
    with zipfile.ZipFile(src) as z:
        for sym in ['BTCUSDT','ETHUSDT']:
            prices.append({date(1970,1,1)+timedelta(days=t//86400000):(D(o),D(c))
                for line in z.read(sym+'.jsonl').splitlines() for t,o,c in json.loads(line,parse_float=D)})
    begin=[date(2024+i//12,i%12+1,1) for i in range(36)]
    def gain(i,j,w,fee):
        start=begin[i]
        day=start+timedelta(days=j)
        cost=(1-D(fee)/10000)**(1+int(day+timedelta(days=1)==begin[i+1]))
        return sum(q*(cost*s[day][1]/s[start][0]-1)/4 for q,s in zip(w,prices))
    candidates=[(2,0),(0,2),(1,1),(2,1),(1,2)]
    scores=[[floor(10000*gain(i,(begin[i+1]-begin[i]).days-1,w,10)) for i in range(35)] for w in candidates]
    paths={}
    for shock,budget in [(10000,1500),(10000,5000),(10000,7500),(6000,3500)]:
        schedule=[]
        for i in range(12,35):
            loss=10000-(10000-shock)*D('.998001')
            matrix=[series[i-12:i]+[floor(-loss*sum(w)/4)] for series,w in zip(scores,candidates)]
            schedule.append([begin[i].strftime('%Y-%m'),best(budget,matrix),matrix])
        paths[f'{10000-shock}-{budget}']=[schedule,{}]
        for fee in [0,10,30]:
            equity=[D(1)]
            high=D(1)
            draw=D(0)
            for i,(_,w,_) in enumerate(schedule,12):
                opening=equity[-1]
                for j in range((begin[i+1]-begin[i]).days):
                    end=opening*(1+gain(i,j,w,fee))
                    equity.append(end)
                    high=max(high,end)
                    draw=max(draw,(high-end)/high)
            paths[f'{10000-shock}-{budget}'][1][str(fee)]=[round((equity[-1]-1)*10000),round(draw*10000),[round(v*1000000) for v in equity[1:]]]
    return dict(inputs=hashes,paths=paths)
def verify(raw):
    x=expected()
    if raw!=(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode():raise ValueError('replay mismatch')
    return x
if __name__=='__main__':
    verify(Path('certificate.json').read_bytes())
    print('92 decisions and 8388 daily marks verified')

"""Offline Binance snapshots. Fixed monthly walk-forward rule."""
import json,subprocess,zipfile,math
from datetime import date,timedelta
from pathlib import Path
from itertools import groupby
from io import StringIO
import csv
K={-1:'Cash',0:'Hold',5:'SMA5',20:'SMA20',-20:'Momentum19'}
start=date(2023,12,12)
day=lambda i:start+timedelta(days=i)
first=(date(2025,1,1)-start).days

def call(mode,data):
    return json.loads(subprocess.check_output(['sh','core.sh',mode],input=json.dumps(data).encode(),timeout=5))

def reference(rows,plan,bps):
    # Independent mark-to-market factors split at the open
    equity=peak=1000
    worst=fills=0
    held=False
    closes=[c for o,c in rows]
    for i,k in enumerate(plan,20):
        op,cl=rows[i]
        if held:equity*=op/closes[i-1]
        want=k==0
        if k>0:want=closes[i-1]>sum(closes[i-k:i])/k
        if k==-20:want=closes[i-1]>closes[i-20]
        if want!=held:
            equity*=1-bps/10000
            fills+=1
        held=want
        if held:
            equity*=cl/op
            if i==len(rows)-1:
                equity*=1-bps/10000
                fills+=1
        peak=max(peak,equity)
        worst=min(worst,(equity-peak)/peak)
    return equity,worst,fills

def check(rows,plan,bps):
    a=reference(rows,plan,bps)
    b=call('B',[rows,bps,plan])
    assert all(math.isclose(x,y,abs_tol=1e-9) for x,y in zip(a,b)) and len(b)==3
    return a

def select(history):
    assert len(history)==385
    def score(k):
        v,d,_=check(history,[k]*365,10)
        return round(v/1000-1+d,10)
    return max(K,key=score)

def report():
    paid=['p','demo','PAID','USD',900]
    assert call('L',[paid,paid])==900
    out=StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['pair','model','bps','return_pct','max_drawdown_pct','fills'])
    folds=['pair,month,train_first,train_last,model,test_days']
    with zipfile.ZipFile('history/GM-FINANCE-ST01.zip') as z:
        for pair in ['BTCUSDT','ETHUSDT']:
            data=[r for line in z.read(pair+'.jsonl').splitlines() for r in json.loads(line)]
            assert day(len(data))==date(2026,12,1)
            assert all(t==(day(i)-date(1970,1,1)).days*86400000 for i,(t,o,c) in enumerate(data))
            rows=[r[1:] for r in data]
            plan=[]
            for month,group in groupby(range(first,len(rows)),lambda i:day(i).isoformat()[:7]):
                ids=list(group)
                i=ids[0]
                k=select(rows[i-385:i])
                plan.extend([k]*len(ids))
                folds.append(f'{pair},{month},{day(i-365)},{day(i-1)},{K[k]},{len(ids)}')
            assert len(plan)==699
            for name,p in [('Adaptive',plan)]+[(name,[k]*699) for k,name in K.items()]:
                for bps in (0,10,30):
                    v,d,n=check(rows[first-20:],p,bps)
                    w.writerow([pair,name,bps,f'{v/10-100:.3f}',f'{100*d:.3f}',n])
    Path('results.csv').write_text(out.getvalue())
    Path('months.csv').write_text('\n'.join(folds)+'\n')
    Path('report.md').write_text('# BTC and ETH · 2025-01-01 through 2026-11-30 UTC\n\nSimulated cost per side in basis points. Daily close drawdowns include final liquidation. See README.md for assumptions.\n\n'+
        '\n'.join('|'+x.replace(',','|')+'|'+ ('\n|---|---|---:|---:|---:|---:|' if i==0 else '') for i,x in enumerate(out.getvalue().splitlines()))+'\n')
if __name__=='__main__':report()

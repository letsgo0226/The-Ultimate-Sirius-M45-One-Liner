"""ST10-14. Portfolio replay with no account or network access."""
from datetime import date,timedelta
from itertools import groupby
from pathlib import Path
from hashlib import sha256
import json,zipfile,subprocess,math

first=(date(2025,1,1)-date(2023,12,12)).days
archive=Path('../history/GM-FINANCE-ST01.zip')
choices=[[2,0],[0,2],[1,1],[2,1],[1,2]]
def market():
    pairs=[]
    with zipfile.ZipFile(archive) as z:
        for symbol in ['BTCUSDT','ETHUSDT']:
            a=[r for line in z.read(symbol+'.jsonl').splitlines() for r in json.loads(line)]
            assert len(a)==(date(2026,12,1)-date(2023,12,12)).days
            for i,(ts,o,c) in enumerate(a):
                assert ts==(date(2023,12,12)-date(1970,1,1)).days*86400000+i*86400000
                assert all(type(v) in (int,float) and math.isfinite(v) and v>0 for v in (o,c))
            pairs.append(a)
    return list(zip(*pairs))

def path(rows,w,bps):
    keep=1-bps/10000
    reserve=1-sum(w)/4
    units=[weight/4*keep/a[1] for weight,a in zip(w,rows[0])]
    for i,row in enumerate(rows):
        mark=sum(q*a[2] for q,a in zip(units,row))
        yield reserve+mark*(keep if i==len(rows)-1 else 1)

def metrics(values):
    peak=1
    dd=0
    for value in values:
        peak=max(peak,value)
        dd=max(dd,1-value/peak)
    return [round((value-1)*10000),round(dd*10000)]

def choose(history):
    assert len(history)==365
    scores=[metrics(path(history,w,10)) for w in choices]
    w=json.loads(subprocess.check_output(['sh','core.sh','R'],input=json.dumps(scores).encode(),timeout=4))
    return scores,w

def replay():
    rows=market()
    months=[]
    for month,ids in groupby(range(first,len(rows)),key=lambda i:str(date(2023,12,12)+timedelta(days=i))[:7]):
        ids=list(ids)
        i=ids[0]
        scores,w=choose(rows[i-365:i])
        months.append(dict(month=month,training=scores,quarters=w,days=len(ids)))
    runs={}
    for label,fixed in [('risk',None),('half',[1,1]),('btc',[2,0]),('eth',[0,2]),('cash',[0,0])]:
        for bps in [0,10,30]:
            wealth=1
            marks=[]
            pos=first
            for m in months:
                end=pos+m['days']
                marks.extend(wealth*x for x in path(rows[pos:end],fixed or m['quarters'],bps))
                wealth=marks[-1]
                pos=end
            runs[f'{label}-{bps}']=dict(summary=metrics(marks),daily_micro=[round(x*10**6) for x in marks])
    return dict(source=sha256(archive.read_bytes()).hexdigest(),core=sha256(Path('core.sh').read_bytes()).hexdigest(),months=months,runs=runs)
if __name__=='__main__':
    cert=replay()
    Path('certificate.json').write_text(json.dumps(cert,sort_keys=True,separators=(',',':'))+'\n')
    print([m['quarters'] for m in cert['months']])
    print({k:v['summary'] for k,v in cert['runs'].items()})

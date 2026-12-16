import hashlib,itertools,json
from pathlib import Path
from decimal import Decimal as D
if not __debug__:raise SystemExit(1)
def calculate():
    table={}
    for m,a,r in itertools.product((0,15,30),(0,2),(0,1)):
        matrix={}
        for price,orders in [(9,(10,12,15)),(15,(10,9,6)),(25,(10,5,2))]:
            margins={}
            for name,n in zip(['flat','moderate','steep'],orders):
                expenses=20+n*(D('0.70')+a+D(12)*m/60)
                margins[name]=int((n*price-price*r-expenses)*100)
            matrix[str(price*100)]=margins
        floor,negative=max((min(row.values()),-int(key)) for key,row in matrix.items())
        table[f'{m}/{100*a}/{r}']=[matrix,-negative,floor,0 if floor<=0 else -negative]
    hashes={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ['core.sh','CSV-Review.html','economics.py','../st49/evidence.json']}
    return dict(values=table,sha256=hashes)
def check(raw):
    if raw!=(json.dumps(calculate(),sort_keys=True,indent=2)+'\n').encode():raise ValueError
if __name__=='__main__':
    raw=Path('pricing.json').read_bytes()
    check(raw)
    for key in ['sha256','values']:
        x=json.loads(raw)
        if key=='sha256':x[key]['core.sh']='fake'
        else:x[key]['0/0/0'][0]['900']['flat']+=1
        try:check((json.dumps(x,sort_keys=True,indent=2)+'\n').encode())
        except ValueError:continue
        raise ValueError
    print('PASS 108 independent margins, 12 maximin decisions, 2 mutations')

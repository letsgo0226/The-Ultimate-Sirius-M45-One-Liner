"""Assumed orders at each price. Integer USD cents."""
import json,hashlib
from pathlib import Path
profiles={'flat':[10,10,10],'moderate':[12,9,5],'steep':[15,6,2]}
results={}
for minutes in (0,15,30):
    for acquisition in (0,200):
        for refunds in (0,1):
            outcomes={}
            for i,price in enumerate([900,1500,2500]):
                profits={}
                for name,counts in profiles.items():
                    n=counts[i]
                    profits[name]=(n-refunds)*price-n*(70+acquisition+20*minutes)-2000
                outcomes[str(price)]=profits
            best=max(outcomes,key=lambda k:min(outcomes[k].values()))
            floor=min(outcomes[best].values())
            results[f'{minutes}/{acquisition}/{refunds}']=[outcomes,int(best),floor,int(best) if floor>0 else 0]
files=['core.sh','CSV-Review.html','economics.py','../st49/evidence.json']
data=dict(values=results,sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files})
Path('pricing.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
for k,v in results.items():print(k,v[1:])

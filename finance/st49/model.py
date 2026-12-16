"""Finite-horizon reserve stress model. Amounts in integer units."""
from itertools import product
from pathlib import Path
import json,hashlib
def keep(peak,left):
    reserve=(85*peak+99)//100
    for _ in range(left):reserve=(100*reserve+98)//99
    return reserve
def stress(adjust):
    minimum=10000
    failed=0
    witness=None
    for events in product(range(6),repeat=6):
        value=high=10000
        breached=False
        for i,event in enumerate(events):
            reserve=keep(high,6-i if adjust else 0)
            if adjust and reserve>value:raise ValueError('infeasible')
            stake=max(0,value-reserve)
            value=((value-stake)*(99+event//3)+stake*(0,100,200)[event%3])//100
            high=max(high,value)
            minimum=min(minimum,10000*value//high)
            if value*100<85*high:
                if witness is None:witness=[events,i+1,value,high]
                breached=True
        failed+=breached
    return dict(paths=6**6,breaches=failed,minimum_bp=minimum,first=witness)
def margins():
    # USD cents, hypothetical, taxes excluded
    for price,orders,ref,minutes,cac in product((900,1500,2500),(5,10,25),(0,1),(0,15,30),(0,200)):
        net=price*(orders-ref)-(70+20*minutes+cac)*orders-2000
        yield [price,orders,ref,minutes,cac,net]
if __name__=='__main__':
    sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
    data=dict(files={f:sha(f) for f in ['core.sh','../st39/core.sh','../st39/certificate.json','sample.zip']},
              baseline=stress(False),guarded=stress(True),scenarios=list(margins()))
    print(data['baseline'],data['guarded'])
    Path('evidence.json').write_text(json.dumps(data,sort_keys=True)+'\n')

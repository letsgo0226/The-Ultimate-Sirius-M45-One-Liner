"""Independent integer state aggregation. No simulator imports."""
from collections import defaultdict
import hashlib,json
from pathlib import Path
if not __debug__:raise SystemExit(1)
def count(guard):
    nodes={(10000,10000,False):1}
    low=10000
    for depth in range(6):
        future=defaultdict(int)
        for (v,h,bad),mult in nodes.items():
            cash=-(-17*h//20)
            if guard:
                for _ in range(6-depth):cash+=-(-cash//99)
            cash=min(v,cash)
            for loss in (1,0):
                for factor in (0,1,2):
                    new=cash-loss*((cash+99)//100)+factor*(v-cash)
                    peak=max(h,new)
                    low=min(low,new*10000//peak)
                    future[new,peak,bad or new*20<peak*17]+=mult
        nodes=future
    return sum(nodes.values()),sum(n for (_,_,bad),n in nodes.items() if bad),low
def verify(raw):
    a=json.loads(raw)
    assert set(a)=={'files','baseline','guarded','scenarios'}
    assert set(a['files'])=={'core.sh','../st39/core.sh','../st39/certificate.json','sample.zip'}
    for f,d in a['files'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==d
    for k in ('baseline','guarded'):
        r=a[k]
        assert set(r)=={'paths','breaches','minimum_bp','first'}
        assert count(k=='guarded')==(r['paths'],r['breaches'],r['minimum_bp'])
    assert a['baseline']['first']==[[0]*6,1,8415,10000]
    assert a['guarded']['first'] is None and a['guarded']['breaches']==0
    expected=[]
    for p in [900,1500,2500]:
        for n in [5,10,25]:
            for refunds in range(2):
                for work in range(0,31,15):
                    for acquisition in [0,200]:
                        expected.append([p,n,refunds,work,acquisition,n*(p-70-work*20-acquisition)-refunds*p-2000])
    assert a['scenarios']==expected
    assert all(type(x)==int for row in a['scenarios'] for x in row)
    assert raw==(json.dumps(a,sort_keys=True)+'\n').encode()
if __name__=='__main__':
    raw=Path('evidence.json').read_bytes()
    verify(raw)
    for field in ['files','baseline','guarded','scenarios']:
        x=json.loads(raw)
        if field=='files':x['files']['core.sh']='changed'
        elif field=='scenarios':x[field][0][-1]+=1
        else:x[field]['breaches']+=1
        try:verify((json.dumps(x,sort_keys=True)+'\n').encode())
        except AssertionError:continue
        raise ValueError
    print('Independent state counts, 108 margin cases and 4 mutations passed')

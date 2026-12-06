from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v08'))
from chain import make,verify
# Policies over three abstract evidence bits: anchor, replay, optional metadata.
X=list(product((0,1),repeat=3))
def H(v):return tuple(int(bool(v[i] and x[0] and x[1])) for i,x in enumerate(X))
V=list(product((0,1),repeat=8))
fixed=[v for v in V if H(v)==v]
assert len(fixed)==4
assert all(H(H(v))==H(v) for v in V)
assert any(H(v)!=v for v in V)
assert all(H(v)[i]==v[i] for v in V for i,x in enumerate(X) if x[0] and x[1])
for v in fixed:
 assert all(not v[i] for i,x in enumerate(X) if not(x[0] and x[1]))
c=make([2,3,5]);s=verify(c)
assert s==verify(make([10]))
for i in range(len(c)):
 b=[dict(x) for x in c];b[i]['state']='bad'
 try:verify(b)
 except ValueError:pass
 else:raise AssertionError('tampered state')
print('PASS: 256 policies, 4 fixed policies, 3 chain tamper cases')

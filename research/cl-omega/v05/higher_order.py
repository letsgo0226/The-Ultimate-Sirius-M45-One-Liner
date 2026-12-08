import itertools,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'v02'))
from certificate import simulate,search,verify
# Three finite inverse problems; three candidate inputs.
X=('0','1','00')
T={'0:0':[-1,'0',0],'0:1':[-1,'1',0]}
Y=('0','1','00')
# Add a second valid witness for the first problem by using a separate machine.
machines=({'0:0':[-1,'0',0],'0:1':[-1,'0',0]},T,T)
valid=tuple(tuple(i for i,x in enumerate(X) if simulate(t,x,1)==y) for t,y in zip(machines,Y))
assert valid==((0,1),(1,),(2,))
def C(f):return all(a in v for a,v in zip(f,valid)) and len(f)==len(valid)
def H(f):return tuple(a if a in v else v[0] for a,v in zip(f,valid))
F=list(itertools.product(range(len(X)),repeat=len(Y)))
fixed=[f for f in F if H(f)==f]
assert len(F)==27 and len(fixed)==2
assert all(C(H(f)) and H(H(f))==H(f) and ((H(f)==f)==C(f)) for f in F)
assert any(H(f)!=f for f in F)
for f in fixed:
 for i,a in enumerate(f):assert simulate(machines[i],X[a],1)==Y[i]
for t,y in zip(machines,Y):
 c=search(t,y,0,16);assert verify(t,y,c)
assert not C((2,1,2)) and not C((0,0,2)) and not C((0,1,0))
print('PASS: 27 policies, 2 substantive fixed points, idempotent nonidentity, 3 invalid policies, 3 search certificates')

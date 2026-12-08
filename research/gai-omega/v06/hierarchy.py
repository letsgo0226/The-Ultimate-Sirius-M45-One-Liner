from itertools import product
E=list(product(range(2),repeat=2))
def compose(f,g):return tuple(f[i] for i in g)
r=(0,0)
def H(f):return compose(r,compose(f,r))
P=tuple(E.index(H(f)) for f in E)
def J(F):return compose(P,compose(F,P))
assert compose(P,P)==P and J(P)==P
assert P!=tuple(range(4))
for F in product(range(4),repeat=4):assert J(J(F))==J(F)
assert J(tuple(range(4)))!=tuple(range(4))
print('PASS: 256 higher operators; nonidentity compatible fixed point')

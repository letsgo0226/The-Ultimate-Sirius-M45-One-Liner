from itertools import product
X=range(3); p=(0,1,1)
def c(f,g):return tuple(f[i] for i in g)
E=[f for f in product(X,repeat=3) if c(p,f)==c(p,c(f,p))]
def H(f):return c(p,c(f,p))
assert len(E)==15 and len(set(H(f) for f in E))==4
assert all(c(p,H(f))==c(p,f) and H(H(f))==H(f) for f in E)
assert H(tuple(X))!=tuple(X)
print('PASS: 15 compatible maps, 4 fixed maps')

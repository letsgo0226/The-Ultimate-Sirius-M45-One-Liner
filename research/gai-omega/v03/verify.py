import json,sys,itertools
c=json.load(open(sys.argv[1])); known=[]
for e in c['trace']:
 r=e['rules']; assert r==[list(t) for t in sorted(set(tuple(sorted(set(t))) for t in r))]
 assert len(r)<=2 and all(t and all(i in range(3) for i in t) for t in r)
 def p(x):return any(all(x[i] for i in t) for t in r)
 def y(x):return bool(x[0]*max(x[1:]))
 assert all(p(x)==y(x) for x in known)
 b=e['counterexample']
 if b is not None:assert p(b)!=y(b);known.append(b)
assert c['trace'][-1]['counterexample'] is None and c['rules']==r
assert all(p(x)==y(x) for x in itertools.product(range(2),repeat=3))
print('PASS: independent certificate, 8 truth assignments')

import itertools,json
X=list(itertools.product(range(2),repeat=3))
def target(x):return int(x[0] and (x[1] or x[2]))
def predict(r,x):return int(any(all(x[i] for i in t) for t in r))
def mirror(r):return sorted(set(tuple(sorted(set(t))) for t in r))
def solve():
 terms=[t for k in range(1,4) for t in itertools.combinations(range(3),k)]
 candidates=[mirror(r) for k in range(3) for r in itertools.combinations(terms,k)]
 trace=[]; known=[]
 for _ in range(9):
  r=next(r for r in candidates if all(predict(r,x)==target(x) for x in known))
  bad=next((x for x in X if predict(r,x)!=target(x)),None)
  trace.append({'rules':r,'counterexample':bad})
  if bad is None:return {'trace':trace,'rules':r}
  known.append(bad)
 raise RuntimeError('budget')
if __name__=='__main__':print(json.dumps(solve(),sort_keys=True))

"""Hypothetical USD cents over 12 months. Exact expected active subscriptions."""
from fractions import Fraction
import json

scenarios={'none':([0,0,0],20),'weak':([5,3,1],20),'base':([12,9,5],10),'strong':([18,14,11],5)}
results={}
for name,(new,churn) in scenarios.items():
    scores={'0':0}
    for price,adds in zip((500,900,1500),new):
        active=profit=0
        for month in range(12):
            active=active*Fraction(100-churn,100)+adds
            profit+=active*(price-100)-300*adds-5000
        scores[str(price)]=profit//1
    results[name]=dict(net=scores,best=max(scores,key=scores.get))
print(json.dumps(dict(simulation=True,observed_customers=None,scenarios=results),indent=2))

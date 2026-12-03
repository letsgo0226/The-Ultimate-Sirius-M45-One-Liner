"""Offline two-district, one-period public-resource fixture; no live data or action."""
from fractions import Fraction as Q
from math import ceil
import argparse,json
# Demand units and supplied scarcity states are purely synthetic.
DEMAND=(5,3)
SCENARIOS={"routine":(9,2),"dry":(7,2),"severe":(5,2)}
# Each action is a planned allocation cap, budget score and fixed ethical input.
# Ethics flags are imposed study assumptions; the model cannot choose them.
MODELS=(
    ("baseline",(4,1),1,tuple("TTTTTTTT")),
    ("regional_floor",(4,3),3,tuple("TTTTTTTT")),
    ("equal_caps",(3,3),2,tuple("TTTTTTTT")),
    ("priority_caps",(5,2),2,tuple("TTTTTTTT")),
    ("coercive_fixture",(5,3),0,tuple("TTTFTTTT")),
    ("missing_review",(4,3),1,tuple("TTUTTTTT")),
)
def outcome(caps,fee,capacity,reserve):
    total=min(capacity,sum(caps))
    delivered=tuple(Q(total*c,sum(caps)) for c in caps)
    gap=tuple(max(Q(0),Q(d)-v) for d,v in zip(DEMAND,delivered))
    prop=tuple(g/d for g,d in zip(gap,DEMAND))
    inequity=abs(prop[0]-prop[1])
    return [str(z) for z in (
        sum(gap), max(gap), inequity+Q(sum(gap),sum(DEMAND)),
        inequity, max(0,total-(capacity-reserve)), fee)]
def problem(budget=64,*,review=True):
    return {"schema":"upo-synthetic/1","scenarios":list(SCENARIOS),"actions":[
        {"id":ident,"ethics":list(flags),"losses":{
            scenario:outcome(caps,fee,*result) if ident!="missing_review" or scenario!="severe" else [None]*6
            for scenario,result in SCENARIOS.items()}}
        for ident,caps,fee,flags in MODELS if review or ident!="missing_review"],"budget":budget}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--budget",type=int,default=64)
    p.add_argument("--remove-review-case",action="store_true")
    a=p.parse_args()
    print(json.dumps(problem(a.budget,review=not a.remove_review_case),indent=2))

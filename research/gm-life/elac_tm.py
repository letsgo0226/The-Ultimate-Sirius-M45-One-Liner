"""Exact finite-state contraction certificate, not a physiological model."""
from fractions import Fraction
import json
def verify(model):
    v={k:Fraction(x) for k,x in model["V"].items()}
    t=model["T"]
    c=Fraction(model["c"])
    h=set(model["H"])
    if not v or not h or not h<=v.keys() or set(t)!=set(v) or not 0<c<1:
        raise ValueError("invalid domain")
    if any(x<0 for x in v.values()) or {k for k,x in v.items() if x==0}!=h:
        raise ValueError("invalid health function")
    gaps=[q for q in sorted(v) if t[q] not in v or v[t[q]]>c*v[q]]
    return {"model_verified":not gaps,"counterexamples":gaps,"clinical_status":"unknown","scope":"supplied finite deterministic model only"}
if __name__=="__main__":
    print(json.dumps(verify({"V":{"healthy":0,"damage":1},"T":{"healthy":"healthy","damage":"healthy"},"H":["healthy"],"c":"1/2"})))

"""Bounded gap reflection; never invent evidence."""
def reflect(observed):
    required=("population","comparator","functional_outcomes","adverse_events","followup","external_validation")
    gaps=[k for k in required if not observed.get(k)]
    tasks=[{"missing":k,"action":"seek independent evidence"} for k in gaps]
    return {"gaps":gaps,"tasks":tasks,"clinical_status":"unknown"}
def iterate(observed,limit=8):
    if type(limit)!=int or not 1<=limit<=8: raise ValueError("budget")
    history=[]
    for _ in range(limit):
        r=reflect(observed)
        if history and history[-1]==r: break
        history.append(r)
    return {"history":history,"stop":"external evidence required" if r["gaps"] else "independent review required"}

import json,sys
from verify_elmsc import verify as verify_elmsc
def verify(d):
    verify_elmsc(d)
    e=d["elac"]
    if e["id"]!="ELAC" or e["status"]!="?" or not e["gaps"]:
        raise ValueError("unsupported ELAC conclusion")
    if not set(e["candidate_pmids"]) <= set(d["records"]):
        raise ValueError("missing candidate records")
    return True
if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8") as f: verify(json.load(f))
    print("ELAC/ELMSC consistency checked; clinical efficacy not established")

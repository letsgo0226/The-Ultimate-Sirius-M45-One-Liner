import json, sys
def verify(d):
    e=d["elmsc"]
    if e["id"]!="ELMSC" or e["status"]!="?" or not e["gaps"]:
        raise ValueError("unsupported ELMSC conclusion")
    for q in d["queries"].values():
        if not set(q["ids"]) <= set(d["records"]):
            raise ValueError("missing evidence records")
    for k in ("superiority","synergy","long_term_safety"):
        if d[k]!="unknown": raise ValueError("unreviewed clinical claim")
    return True
if __name__=="__main__":
    verify(json.load(open(sys.argv[1],encoding="utf-8")))
    print("ELMSC report consistency verified; clinical claims not verified")

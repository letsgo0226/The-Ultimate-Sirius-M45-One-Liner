"""Independent full replay of a finite synthetic contraction report."""
from fractions import Fraction
import json


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False)


def encode(x):
    n = 1
    for a in canonical(x).encode():
        n = n * 257 + a + 1
    return hex(n)


def check(candidates, report):
    if not isinstance(candidates, list) or len(candidates) > 1000:
        raise ValueError("candidate domain")
    model_scope = "supplied finite deterministic model only"
    search_scope = "supplied finite synthetic candidates only"
    rows = []
    for x in candidates:
        parts = x["parts"]
        if (not isinstance(parts, list) or any(not isinstance(a, str) for a in parts)
                or len(set(parts)) != len(parts)):
            raise ValueError("invalid parts")
        m = x["model"]
        v = {k: Fraction(a) for k, a in m["V"].items()}
        t, c, h = m["T"], Fraction(m["c"]), set(m["H"])
        if (not v or not h or set(t) != set(v) or not 0 < c < 1
                or any(a < 0 for a in v.values())
                or h != {k for k, a in v.items() if a == 0}):
            raise ValueError("invalid model")
        gaps = []
        for k in sorted(v):
            if t[k] not in v or v[t[k]] > c * v[k]:
                gaps.append(k)
        rows.append({"code": encode(x), "size": len(parts), "model_verified": not gaps,
                     "counterexamples": gaps, "clinical_status": "unknown",
                     "scope": model_scope})
    eligible = [r for r in rows if r["model_verified"]]
    minimum = min((r["size"] for r in eligible), default=None)
    expected = {"checked": len(candidates), "rows": rows,
                "best": [r["code"] for r in eligible if r["size"] == minimum],
                "clinical_status": "unknown", "scope": search_scope}
    if canonical(expected) != canonical(report):
        raise ValueError("certificate mismatch")
    return True

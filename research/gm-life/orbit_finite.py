"""Exact reachability decisions for supplied closed finite deterministic models."""
from fractions import Fraction


def decide(model, q0):
    """Evaluate model ELAC/ELMSC from q0, not a human or unrestricted claim."""
    t = model["T"]
    v = model["V"]
    h = set(model["H"])
    if (not t or not h or set(t) != set(v) or not h <= t.keys() or q0 not in t
            or any(not isinstance(q, str) or q not in t for q in t.values())
            or any(type(a) not in (int, str) for a in v.values())):
        raise ValueError("invalid closed finite model")
    v = {q: Fraction(a) for q, a in v.items()}
    if any(a < 0 for a in v.values()) or h != {q for q, a in v.items() if a == 0}:
        raise ValueError("invalid health function")
    seen = {}
    q = q0
    while q not in seen:
        seen[q] = len(seen)
        q = t[q]
    trajectory = list(seen)
    entry = seen[q]
    return {"transient": trajectory[:entry], "cycle": trajectory[entry:],
            "model_elac": all(v[k] == 0 for k in trajectory[entry:]),
            "model_elmsc": all(k in h for k in trajectory),
            "clinical_elac": "?", "clinical_elmsc": "?",
            "scope": "supplied closed finite deterministic model from q0 only"}

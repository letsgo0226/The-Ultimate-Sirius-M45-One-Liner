#!/usr/bin/env python3
"""Finite exact byte-program optimizer. Never executes runtime source from a receipt."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

CAP = 65_536
VERSION = "ara-byte-programs/1"
DEFAULT = ("1", "1/32", "1/256", "0")


def read_target(path):
    with Path(path).open("rb") as f:
        return f.read(CAP + 1)


def weights_of(ws):
    if len(ws) != 4:
        raise ValueError("four weights required: alpha beta gamma delta")
    if any(not re.fullmatch(r"[0-9]{1,18}(?:/[1-9][0-9]{0,17})?", s) for s in ws):
        raise ValueError("weights must be nonnegative rational numerals (up to 18 digits)")
    return tuple(map(Fraction, ws))


def u32(n):
    return n.to_bytes(4, "big")


def programs(w):
    n = len(w)
    yield ("L", b"L" + u32(n) + w, 1, n)
    for k in range(1, n // 2 + 1):
        if n % k == 0:
            q = n // k
            first = w[:k]
            if first * q == w:
                yield (f"P/{k}", b"P" + u32(k) + u32(q) + first, k + 1, k + n + q)
    if n:
        records = []
        i = 0
        while i < n:
            j = i + 1
            while j < n and w[j] == w[i]:
                j += 1
            records.append(bytes((w[i],)) + u32(j - i))
            i = j
        r = len(records)
        yield ("R", b"R" + u32(r) + b"".join(records), 5, n + 5 * r)


def literal_cost(program, memory, ops, weights):
    # The target byte sequence is the only quality metric here; exact programs have D=0.
    return sum(v*w for v, w in zip((len(program), memory, ops, 0), weights))


def optimize(data, ws=DEFAULT):
    a = weights_of(ws)
    base = {"language": VERSION, "weights": list(map(str, a))}
    if len(data) > CAP:
        return {**base, "status": "unknown", "reason": "input exceeds byte cap"}
    rows = []
    for label, p, m, c in programs(data):
        rows.append((literal_cost(p, m, c, a), label, p, m, c))
    best = min(x[0] for x in rows)
    return {**base, "status": "optimal-within-grammar",
            "target_sha256": hashlib.sha256(data).hexdigest(), "target_bytes": len(data),
            "candidate_count": len(rows), "minimum": str(best), "lower_bound": str(best),
            "minimizers": [{"label": label, "program_hex": p.hex(),
                            "length": len(p), "work_memory": m, "operations": c}
                           for score, label, p, m, c in rows if score == best]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("target")
    p.add_argument("--weights", nargs=4, default=DEFAULT, metavar=("ALPHA", "BETA", "GAMMA", "DELTA"))
    a = p.parse_args()
    try:
        report = optimize(read_target(a.target), a.weights)
    except (OSError, ValueError) as e:
        p.error(str(e))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

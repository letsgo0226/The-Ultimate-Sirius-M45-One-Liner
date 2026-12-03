#!/usr/bin/env python3
"""Independent finite optimality checker: imports no optimizer code."""
import argparse
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from math import isqrt
from pathlib import Path
import re
import struct

LIMIT = 2 ** 16
RECEIPT_CAP = 2 ** 22
MODEL = "ara-byte-programs/1"


def decode(p):
    tag, cursor = p[:1], 1

    def number():
        nonlocal cursor
        if cursor + 4 > len(p):
            raise ValueError("truncated header")
        value = int.from_bytes(p[cursor:cursor+4], "big")
        cursor += 4
        return value

    n = number()
    if n > LIMIT:
        raise ValueError("header outside bound")
    if tag == b"L":
        if len(p) - cursor != n:
            raise ValueError("literal length")
        return p[cursor:]
    if tag == b"P":
        count = number()
        if not n or count < 2 or n * count > LIMIT or len(p) - cursor != n:
            raise ValueError("period outside bound")
        return p[cursor:] * count
    if tag != b"R" or not n or len(p) - cursor != 5 * n:
        raise ValueError("bad opcode or run count")
    out = bytearray()
    last = None
    for _ in range(n):
        b = p[cursor]; cursor += 1
        count = number()
        if b == last or count == 0 or count + len(out) > LIMIT:
            raise ValueError("invalid run")
        out.extend(bytes((b,)) * count)
        last = b
    return bytes(out)


def audit(target, cert):
    if not isinstance(cert, dict) or cert.get("language") != MODEL:
        return "invalid"
    ws = cert.get("weights")
    if not isinstance(ws, list) or len(ws) != 4 or any(
        not isinstance(s, str) or not re.fullmatch(r"[0-9]{1,18}(?:/[1-9][0-9]{0,17})?", s)
        for s in ws
    ):
        return "invalid"
    k = tuple(Fraction(s) for s in ws)
    if ws != list(map(str, k)):
        return "invalid"
    if len(target) > LIMIT:
        return "unknown" if set(cert) == {"language","weights","status","reason"} and cert["status"] == "unknown" and cert["reason"] == "input exceeds byte cap" else "invalid"
    n = len(target)
    all_rows = []

    def examine(label, op, m, c):
        if decode(op) != target:
            raise ValueError("internal replay disagreement")
        row = {"label": label, "program_hex": op.hex(), "length": len(op),
               "work_memory": m, "operations": c}
        all_rows.append((k[0] * len(op) + k[1] * m + k[2] * c, row))

    examine("L", struct.pack(">cI", b"L", n) + target, 1, n)
    if n:
        divisors = set()
        for factor in range(1, isqrt(n) + 1):
            if n % factor == 0:
                divisors.update((factor, n // factor))
        for d in sorted(divisors - {n}):
            if target[d:] == target[:-d]:
                q = n // d
                examine(f"P/{d}", struct.pack(">cII", b"P", d, q) + target[:d], d+1, d+n+q)
        runs = [struct.pack(">BI", x, sum(1 for _ in group))
                for x, group in groupby(target)]
        examine("R", struct.pack(">cI", b"R", len(runs)) + b"".join(runs),
                5, n + 5*len(runs))
    minimum = min(score for score, _ in all_rows)
    expected = {"language": MODEL, "weights": ws, "status": "optimal-within-grammar",
                "target_sha256": hashlib.sha256(target).hexdigest(), "target_bytes": n,
                "candidate_count": len(all_rows), "minimum": str(minimum),
                "lower_bound": str(minimum),
                "minimizers": [row for score, row in all_rows if score == minimum]}
    # A serialized comparison distinguishes JSON booleans from integers.
    return "verified" if json.dumps(cert, sort_keys=True) == json.dumps(expected, sort_keys=True) else "invalid"


def unique_object(pairs):
    d = {}
    for key, value in pairs:
        if key in d:
            raise ValueError("duplicate JSON key")
        d[key] = value
    return d


def main():
    p = argparse.ArgumentParser()
    p.add_argument("target")
    p.add_argument("receipt")
    p.add_argument("--replay", action="store_true", help="write first verified optimal program's output to stdout")
    a = p.parse_args()
    import sys
    try:
        with Path(a.target).open("rb") as f:
            data = f.read(LIMIT + 1)
        with Path(a.receipt).open("rb") as f:
            raw = f.read(RECEIPT_CAP + 1)
        if len(raw) > RECEIPT_CAP:
            raise ValueError("receipt too large")
        cert = json.loads(raw, object_pairs_hook=unique_object)
        status = audit(data, cert)
    except (OSError, ValueError, RecursionError):
        status = "invalid"
    if a.replay and status == "verified":
        sys.stdout.buffer.write(decode(bytes.fromhex(cert["minimizers"][0]["program_hex"])))
    else:
        print(status)
    return {"verified": 0, "unknown": 2, "invalid": 1}[status]


if __name__ == "__main__":
    raise SystemExit(main())

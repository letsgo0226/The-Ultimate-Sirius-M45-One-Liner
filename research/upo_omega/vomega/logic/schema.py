"""Bounded UPO propositional argument format and canonical digest."""
import hashlib
import json
import pathlib
import re

MAX_ATOMS = 8
MAX_PREMISES = 16
MAX_DEPTH = 24
MAX_NODES = 512
MAX_BYTES = 65536
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,47}\Z")


def load(path):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON field")
            out[key] = value
        return out

    def reject(token):
        raise ValueError("nonfinite JSON number")

    with pathlib.Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input exceeds 65536 bytes")
    return json.loads(data, object_pairs_hook=unique, parse_constant=reject)


def validate(case):
    if type(case) is not dict or set(case) != {"premises", "conclusion"}:
        raise ValueError("expected only premises and conclusion")
    ps = case["premises"]
    if type(ps) is not list or len(ps) > MAX_PREMISES:
        raise ValueError("expected 0 to 16 premises")
    atoms = set()
    count = 0

    def walk(f, d):
        nonlocal count
        count += 1
        if count > MAX_NODES or d > MAX_DEPTH:
            raise ValueError("formula limit exceeded")
        if type(f) is bool:
            return
        if type(f) is str and NAME.fullmatch(f):
            atoms.add(f)
            if len(atoms) > MAX_ATOMS:
                raise ValueError("more than 8 distinct atoms")
            return
        if type(f) is not list or not f or type(f[0]) is not str:
            raise ValueError("invalid formula")
        op, *args = f
        if not (
            (op == "not" and len(args) == 1)
            or (op == "implies" and len(args) == 2)
            or (op in {"and", "or"} and 2 <= len(args) <= 8)
        ):
            raise ValueError("unknown connective or incorrect arity")
        for term in args:
            walk(term, d + 1)

    for f in ps:
        walk(f, 0)
    walk(case["conclusion"], 0)
    return sorted(atoms)


def digest(case):
    b = json.dumps(case, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(b.encode("ascii")).hexdigest()

"""Check synthetic UPO certificates without importing the optimizer or acting externally."""
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import re

ID = re.compile(r"[a-z][a-z0-9_-]{0,31}", re.ASCII)
RATIONAL = re.compile(r"(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", re.ASCII)
PROBLEM_KEYS = {"schema", "scenarios", "actions", "budget"}
ACTION_KEYS = {"id", "ethics", "losses"}
REPORT_KEYS = {"schema", "input_hash", "examined", "rejected", "review", "ready", "frontier", "status"}
VALID_ETHICS = ("T", "F", "U")
MAX_BYTES = 256 * 1024


def _dict(value, keys):
    if type(value) is not dict or set(value) != keys:
        raise ValueError("object keys")
    return value


def _list(value, lo, hi):
    if type(value) is not list or not lo <= len(value) <= hi:
        raise ValueError("array length")
    return value


def _id(x):
    if type(x) is not str or ID.fullmatch(x) is None:
        raise ValueError("identifier")
    return x


def _loss(x):
    if x is None:
        return None
    if type(x) is not str or len(x) > 24 or RATIONAL.fullmatch(x) is None:
        raise ValueError("loss numeral")
    number = Fraction(x)
    if str(number) != x:
        raise ValueError("loss numeral is not canonical")
    return number


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def _decode(problem):
    _dict(problem, PROBLEM_KEYS)
    if problem["schema"] != "upo-synthetic/1":
        raise ValueError("problem schema")
    scenarios = tuple(_id(v) for v in _list(problem["scenarios"], 1, 8))
    if len(set(scenarios)) != len(scenarios):
        raise ValueError("duplicate scenario")
    budget = problem["budget"]
    if type(budget) is not int or not 0 <= budget <= 64:
        raise ValueError("budget")
    actions = {}
    for entry in _list(problem["actions"], 0, 64):
        _dict(entry, ACTION_KEYS)
        ident = _id(entry["id"])
        if ident in actions:
            raise ValueError("duplicate action")
        ethics = _list(entry["ethics"], 8, 8)
        if any(type(v) is not str or v not in VALID_ETHICS for v in ethics):
            raise ValueError("unsupported ethics value")
        evidence = _dict(entry["losses"], set(scenarios))
        parsed = [tuple(_loss(x) for x in _list(evidence[case], 6, 6)) for case in scenarios]
        actions[ident] = (ethics, parsed)
    return budget, actions


def _reconstruct(problem):
    budget, records = _decode(problem)
    examined = list(records)[:budget]
    rejected, review, candidates = [], [], {}
    for ident in examined:
        ethics, evidence = records[ident]
        if "F" in ethics:
            rejected.append(ident)
        elif "U" in ethics or any(v is None for row in evidence for v in row):
            review.append(ident)
        else:
            # Transpose the scenario by objective table. Each coordinate's
            # worst case may come from a different scenario.
            candidates[ident] = tuple(map(max, zip(*evidence)))
    n = len(records)
    frontier = []
    if len(examined) != n:
        status = "UNRESOLVED"
    else:
        eliminated = set()
        for left, u in candidates.items():
            for right, v in candidates.items():
                if left == right:
                    continue
                d = [x - y for x,y in zip(u,v)]
                if max(d) <= 0 and min(d) < 0:
                    eliminated.add(right)
        frontier = [ident for ident in candidates if ident not in eliminated]
        status = ("REQUIRE_HUMAN_REVIEW" if review else
                  "COMPLETE_FINITE_FRONTIER" if candidates else "NO_FEASIBLE_SOLUTION")
    return {"schema": "upo-certificate/1",
            "input_hash": hashlib.sha256(_canonical(problem).encode("ascii")).hexdigest(),
            "examined": examined, "rejected": rejected, "review": review,
            "ready": [{"id": ident, "worst": [str(x) for x in value]} for ident,value in candidates.items()],
            "frontier": frontier, "status": status}


def verify(problem, report):
    """True iff the standalone replay matches the report on a valid bounded instance."""
    try:
        _dict(report, REPORT_KEYS)
        return _canonical(_reconstruct(problem)) == _canonical(report)
    except (ValueError, TypeError, KeyError, RecursionError, OverflowError):
        return False


def _unique_object(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("duplicate JSON key")
        fields[key] = value
    return fields


def _bad_constant(name):
    raise ValueError(f"non-JSON number: {name}")


def _load(path):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("certificate or input exceeds file cap")
    return json.loads(raw, object_pairs_hook=_unique_object, parse_constant=_bad_constant)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Independently replay a finite synthetic UPO certificate.")
    parser.add_argument("problem")
    parser.add_argument("certificate")
    args = parser.parse_args(argv)
    try:
        ok = verify(_load(args.problem), _load(args.certificate))
    except (OSError, ValueError, TypeError, RecursionError):
        ok = False
    print("verified" if ok else "invalid")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

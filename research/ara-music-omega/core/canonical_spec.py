"""Canonical byte representation for W; no rendering and no execution."""
import json
import sys

FIELDS = frozenset("LMHRIVAX")


def unique_pairs(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate field: {key}")
        obj[key] = value
    return obj


def no_constant(token):
    raise ValueError(f"nonfinite constant: {token}")


def canonical(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs, parse_constant=no_constant)
    if type(obj) is not dict or obj.keys() != FIELDS:
        raise ValueError("expected exactly L,M,H,R,I,V,A,X")
    # Python 3.12 textual JSON representation; string scalars are not normalized.
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write(canonical(sys.stdin.buffer.read()))
    except (ValueError, UnicodeError, RecursionError) as exc:
        sys.exit(str(exc))

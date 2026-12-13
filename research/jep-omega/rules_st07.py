"""Convert one binary truth string per text into a synchronous update table."""
import json
import sys


def compile_rules(rules):
    if not isinstance(rules, list) or not rules or any(
        not isinstance(r, str) or len(r) != 2 ** len(rules) or set(r) - set("01")
        for r in rules
    ):
        raise ValueError("expected k binary strings, each of length 2**k")
    return [int("".join(bits), 2) for bits in zip(*rules)]


if __name__ == "__main__":
    for line in sys.stdin:
        print(json.dumps(compile_rules(json.loads(line))))

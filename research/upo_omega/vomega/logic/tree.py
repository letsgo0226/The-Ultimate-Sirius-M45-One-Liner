"""Semantic truth tree: branch on Boolean valuations, close only sound subtrees."""
import argparse
import json

from schema import digest, load, validate


def partial(f, env):
    if type(f) is bool:
        return f
    if type(f) is str:
        return env.get(f)
    op, *args = f
    v = [partial(x, env) for x in args]
    if op == "not":
        return None if v[0] is None else not v[0]
    if op == "and":
        return False if False in v else (True if None not in v else None)
    if op == "or":
        return True if True in v else (False if None not in v else None)
    a, b = v
    if a is False or b is True:
        return True
    if a is True and b is False:
        return False
    return None


class OpenBranch(Exception):
    pass


def prove(case):
    atoms = validate(case)

    def visit(i, env):
        for k, f in enumerate(case["premises"]):
            if partial(f, env) is False:
                return {"close": "premise", "index": k}
        if partial(case["conclusion"], env) is True:
            return {"close": "conclusion"}
        if i == len(atoms):
            raise OpenBranch(dict(env))
        a = atoms[i]
        left = visit(i + 1, {**env, a: False})
        right = visit(i + 1, {**env, a: True})
        return {"atom": a, "false": left, "true": right}

    common = {"schema": "upo-propositional-tree/1", "sha256": digest(case), "atoms": atoms}
    try:
        return {**common, "status": "valid", "tree": visit(0, {})}
    except OpenBranch as e:
        return {**common, "status": "invalid", "countermodel": e.args[0]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case")
    a = p.parse_args()
    try:
        print(json.dumps(prove(load(a.case)), sort_keys=True, separators=(",", ":")))
    except (ValueError, OSError, RecursionError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()

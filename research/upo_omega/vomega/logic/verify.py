"""Independent certificate verifier: use only full classical Boolean evaluations."""
import argparse
import itertools
import json

from schema import digest, load, validate


def evaluate(f, env):
    if type(f) is bool:
        return f
    if type(f) is str:
        return env[f]
    op, *args = f
    if op == "not":
        return not evaluate(args[0], env)
    if op == "implies":
        return (not evaluate(args[0], env)) or evaluate(args[1], env)
    if op == "or":
        return any(evaluate(x, env) for x in args)
    return all(evaluate(x, env) for x in args)


def verify(case, cert):
    atoms = validate(case)
    common = {"schema", "sha256", "atoms", "status"}
    if (
        type(cert) is not dict
        or cert.get("schema") != "upo-propositional-tree/1"
        or cert.get("sha256") != digest(case)
        or cert.get("atoms") != atoms
    ):
        return False
    premises, conclusion = case["premises"], case["conclusion"]
    if cert.get("status") == "invalid":
        if set(cert) != common | {"countermodel"}:
            return False
        model = cert["countermodel"]
        return bool(
            type(model) is dict and sorted(model) == atoms
            and all(type(v) is bool for v in model.values())
            and all(evaluate(f, model) for f in premises)
            and not evaluate(conclusion, model)
        )
    if cert.get("status") != "valid" or set(cert) != common | {"tree"}:
        return False

    def branch(node, i, env):
        if type(node) is not dict:
            return False
        if set(node) == {"atom", "false", "true"}:
            if i == len(atoms) or node["atom"] != atoms[i]:
                return False
            key = atoms[i]
            return branch(node["false"], i + 1, {**env, key: False}) and branch(
                node["true"], i + 1, {**env, key: True}
            )
        if set(node) == {"close"} and node["close"] == "conclusion":
            f, expected = conclusion, True
        elif set(node) == {"close", "index"} and node["close"] == "premise":
            k = node["index"]
            if type(k) is not int or not 0 <= k < len(premises):
                return False
            f, expected = premises[k], False
        else:
            return False
        rest = atoms[i:]
        return all(
            evaluate(f, {**env, **dict(zip(rest, vals))}) is expected
            for vals in itertools.product((False, True), repeat=len(rest))
        )

    return branch(cert["tree"], 0, {})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case")
    p.add_argument("certificate")
    a = p.parse_args()
    try:
        c = load(a.case)
        cert = load(a.certificate)
        valid = verify(c, cert)
        print(json.dumps({"verified": valid, "argument_status": cert["status"] if valid else None}))
    except (ValueError, OSError, RecursionError) as e:
        p.error(str(e))
    raise SystemExit(0 if valid else 1)


if __name__ == "__main__":
    main()

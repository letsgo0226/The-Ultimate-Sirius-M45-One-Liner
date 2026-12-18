"""ST06 | Certified finite iteration. Run python3 -I st06.py.

For one visible (question, observation), ST05 supplies a trusted answer
index a. A candidate update f maps n states to themselves. The higher-order
operator lift takes f to the transformer S -> S union f^{-1}(S).
Starting from {a}, its least fixed point above {a} is the basin of a.
Require f(a)=a. First entry times are distances to a by induction on rounds.
A strict expansion adds a state, so at most n-1 expansions are needed.

The verifier checks local equations only. A positive rank drops by one
on every step, and only a has rank zero. Hence acceptance proves convergence
from every start to the supplied answer. Correctness is relative to that
label. Iteration cannot authenticate the label or settle arbitrary programs.
"""
from collections import Counter
from itertools import product
from pathlib import Path
from runpy import run_path


def lift(f, n):
    return lambda s: s | {i for i in range(n) if f(i) in s}


def valid(t, a):
    return (type(t) is tuple and type(a) is int and 0 <= a < len(t)
            and all(type(x) is int and 0 <= x < len(t) for x in t))


def certify(t, a):
    if not valid(t, a):
        raise ValueError("expected a finite nonempty transition table and answer")
    if t[a] != a:
        return None
    grow = lift(t.__getitem__, len(t))
    reached = {a}
    rank = [0] * len(t)
    for step in range(1, len(t)):
        larger = grow(reached)
        if larger == reached:
            break
        for i in larger - reached:
            rank[i] = step
        reached = larger
    return tuple(rank) if len(reached) == len(t) else None


def verify(t, a, rank):
    return (valid(t, a) and type(rank) is tuple and len(rank) == len(t)
            and t[a] == a and all(type(r) is int for r in rank)
            and all(
                0 <= r < len(t)
                and (r == 0 if i == a else r == rank[t[i]] + 1)
                for i, r in enumerate(rank)))


def audit():
    fit = run_path(str(Path(__file__).with_name("st05.py")))["fit"]
    counts = Counter()
    for n in range(1, 6):
        states = range(n)
        for t in product(states, repeat=n):
            # Independent forward simulation to the n-th iterate.
            ends = list(states)
            for _ in states:
                ends = [t[i] for i in ends]
            for a in states:
                proof = certify(t, a)
                expected = ends == [a] * n
                if (proof is not None) != expected or verify(t, a, proof) != expected:
                    raise AssertionError((t, a, proof))
                counts["accepted" if expected else "rejected"] += 1
                if expected:
                    for i, old in enumerate(proof):
                        for r in states:
                            if r != old:
                                bad = proof[:i] + (r,) + proof[i+1:]
                                if verify(t, a, bad):
                                    raise AssertionError((t, a, bad))
                                counts["mutations_rejected"] += 1
    table, _ = fit([(0, 0, 0), (1, 0, 1)], True)
    for key, answer in table.items():
        t = (0, 0)
        if verify(t, answer, (0, 1)) != (key == (0, 0)):
            raise AssertionError("wrong answer binding")
    if certify((0, 2, 1), 0) is not None:
        raise AssertionError("unique fixed point coexists with a cycle")
    for bad in [(), (0, True), (0, None), (0, -1), (0, 2), [0, 1]]:
        if verify((0, 0), 0, bad):
            raise AssertionError(bad)
    print(dict(counts))


if __name__ == "__main__":
    audit()

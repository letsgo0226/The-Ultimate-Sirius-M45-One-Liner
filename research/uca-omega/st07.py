"""ST07 | Finite evidence without an answer label. Run python3 -I st07.py.

Atoms are bits. A rule (body, head) means that all bits of body imply
the single head bit. Positive facts must hold and forbidden bits must
be absent. Example: solve(3, 1, 0, ((1, 2), (2, 4)), 4) entails bit 4.

Closure adds rule consequences until stable. Every model containing
the seed contains every iterate by induction. The fixed point itself
is a model unless it hits a forbidden bit, which proves inconsistency.
Repeating with the query assumed true tests whether it can be true.
Returned integers are model witnesses. Unknown gives both polarities.
All conclusions are conditional on the premises and rule semantics.
"""
from collections import Counter
from itertools import product


def solve(n, facts, forbidden, rules, query):
    if type(n) is not int or n < 1:
        raise ValueError("positive atom count required")
    rules = tuple(rules)

    def mask(x):
        return type(x) is int and 0 <= x < 1 << n

    def atom(x):
        return mask(x) and x.bit_count() == 1

    if not (mask(facts) and mask(forbidden) and atom(query)
            and all(mask(b) and atom(h) for b, h in rules)):
        raise ValueError("invalid bit mask or atom")

    def close(seed):
        while True:
            old = seed
            for body, head in rules:
                if seed & body == body:
                    seed |= head
            if old == seed:
                return seed

    base = close(facts)
    if base & forbidden:
        return "inconsistent", ()
    if base & query:
        return "entailed", (base,)
    alternative = close(base | query)
    if alternative & forbidden:
        return "refuted", (base,)
    return "unknown", (base, alternative)


def audit():
    # Independent truth tables over sets, including conjunctive antecedents.
    atoms = (1, 2, 4)
    def bits(x):
        return {b for b in atoms if b & x}

    pool = ((1, 2), (2, 4), (4, 1), (3, 4), (5, 2), (6, 1))
    counts = Counter()
    for flags in product((0, 1), repeat=len(pool)):
        rules = tuple(r for r, use in zip(pool, flags) if use)
        worlds = {x for x in range(8)
                  if all(not bits(b) <= bits(x) or h in bits(x) for b, h in rules)}
        for f, z in product(range(8), repeat=2):
            models = {x for x in worlds if bits(f) <= bits(x) and not bits(z) & bits(x)}
            for q in atoms:
                status, witnesses = solve(3, f, z, rules, q)
                yes = {x for x in models if q in bits(x)}
                no = models - yes
                expected = {(False, False): "inconsistent", (True, False): "entailed",
                            (False, True): "refuted", (True, True): "unknown"}
                if (status != expected[bool(yes), bool(no)]
                        or len(witnesses) != int(bool(yes)) + int(bool(no))
                        or not set(witnesses) <= models
                        or bool(yes) != bool(yes.intersection(witnesses))
                        or bool(no) != bool(no.intersection(witnesses))):
                    raise AssertionError((rules, f, z, q, status, witnesses))
                counts[status] += 1
    print(dict(counts))


if __name__ == "__main__":
    audit()

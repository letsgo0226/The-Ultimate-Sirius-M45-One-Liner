"""The Jane Eyre Problem (JEP–Ω) | ST01 | Finite internal observation.

Can an observer recover every state from the evidence available inside
its world? Jane Eyre is a literary analogy for self-description. Universal
encryption is a separate hypothesis and is not assumed here.

Given a known table E and a constant key, D(E(x)) = x for all x iff E is
injective. A collision forces two answers for one input. Conversely, the
unique preimage gives a decoder on the image. For a state-dependent clue
K(x), apply the same argument to the pair (E(x), K(x)).

A different quantifier order matters. If the observer knows only that E
is either identity or bit flip, both worlds admit inverses. No single
decoder works for both. Re-encoding checks consistency with a proposed
world but cannot identify the actual world without independent evidence.

Roadmap
01 representability, 02 reversibility, 03 uniform decoding,
04 computability, 05 self-decoding, 06 internal verification,
07 distinguishing faithful recovery from consistent interpretation.
ST01 tests 02, 03 and a limit of 06–07 on finite synthetic data only.
Run with Python 3. No network or external dependencies.
"""
from itertools import product


def decoders(worlds, symbols):
    states = range(len(worlds[0]))
    return [d for d in product(states, repeat=symbols)
            if all(d[y] == x for e in worlds for x, y in enumerate(e))]


def check(condition, witness):
    if not condition:
        raise AssertionError(witness)


def main():
    for n in range(1, 5):
        total = reversible = 0
        for e in product(range(n), repeat=n):
            total += 1
            found = decoders([e], n)
            check(len(found) == int(len(set(e)) == n), e)
            reversible += bool(found)
        print(f"{n} states: {reversible}/{total} reversible")

    worlds = [(0, 1), (1, 0)]
    for e in worlds:
        check(len(decoders([e], 2)) == 1, e)
    check(not decoders(worlds, 2), worlds)
    print("Unknown identity or flip: 0 shared decoders")

    # E(x) is parity. Pack parity and one clue bit into a single index.
    parity = [x % 2 for x in range(4)]
    constant = tuple(2 * y for y in parity)
    clue = tuple(2 * y + x // 2 for x, y in enumerate(parity))
    check(not decoders([constant], 4), constant)
    check(decoders([clue], 4) == [(0, 2, 1, 3)], clue)
    print("Parity: constant key fails, high bit restores all four states")


if __name__ == "__main__":
    main()

"""The drawer experiment / 抽屜思想實驗
Run with Python 3. No dependencies, network or external data.

A drawing in a drawer shows a future community library (1) or an
empty lot (0). A reader can follow, reverse or ignore the drawing.
Assume the project succeeds exactly when someone acts and resources
exist. Compare two drawings with everything else held fixed.

Only in the fictional loop do we require the drawing to match the
outcome. Consistency cannot prove that future events caused the drawing.
"""
from itertools import product
from collections import Counter
import unittest

BITS = (0, 1)


def outcomes(reader, resources):
    """Return the outcome for each independently supplied drawing."""
    return tuple(resources & reader[drawing] for drawing in BITS)


def fixed(worlds):
    return tuple(w for w in BITS if worlds[w] == w)


class Checks(unittest.TestCase):
    def test_follow(self):
        self.assertEqual(fixed(outcomes((0, 1), 1)), (0, 1))

    def test_reverse(self):
        self.assertEqual(fixed(outcomes((1, 0), 1)), ())

    def test_ignore(self):
        for action in BITS:
            self.assertEqual(fixed(outcomes((action, action), 1)), (action,))

    def test_resources(self):
        for reader in product(BITS, repeat=2):
            self.assertEqual(outcomes(reader, 0), (0, 0))

    def test_all_loops(self):
        for reader in product(BITS, repeat=2):
            for resources in BITS:
                # Independent enumeration of drawing, action and future.
                valid = [w for d, a, w in product(BITS, repeat=3)
                         if d == w and a == reader[d]
                         and w == int(a + resources == 2)]
                self.assertEqual(list(fixed(outcomes(reader, resources))), valid)


if __name__ == "__main__":
    if not unittest.main(exit=False).result.wasSuccessful():
        raise SystemExit(1)
    counts = Counter()
    for reader in product(BITS, repeat=2):
        for resources in BITS:
            worlds = outcomes(reader, resources)
            roots = fixed(worlds)
            counts[len(roots)] += 1
            print(reader, resources, "outcomes", worlds, "fixed", roots)
    print("Cases by number of fixed points", sorted(counts.items()))

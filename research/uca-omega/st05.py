"""ST05 | One decoder for many questions. Run python3 -I st05.py.

A finite row (q,o,a) gives a question, observation and required answer.
When q is visible, combine consistent per-question tables by indexing
entries with (q,o). When hidden, a common table exists iff rows with the
same o agree on a. A conflicting pair of row indices witnesses failure.
Tables cover observed keys only. As in ST04, the full labelled sample
is supplied to the constructor. It cannot infer missing facts.

Infinite case (classical computability). Even visible questions need
effective uniformity. For each program index q let the observation be 0
and the answer be whether program q halts on input q. For each fixed q
one of the two constant programs works. A total computable D(q,0)
answering all such questions would yield a program B(x) looping if
D(x,0)=1 and halting otherwise. At its own index b, B(b) halts iff it
does not halt. This rules out that unrestricted decoder. Conversely,
a computable selector of correct terminating programs would suffice by
simulation. No statement about divine knowledge follows from this result.
"""
from collections import Counter
from itertools import product
from pathlib import Path
from runpy import run_path


def fit(rows, visible):
    table, first = {}, {}
    for i, (q, o, a) in enumerate(rows):
        key = (q, o) if visible else o
        if key in table and table[key] != a:
            return None, (first[key], i)
        first.setdefault(key, i)
        table[key] = a
    return table, None


def audit(rows, visible):
    table, conflict = fit(rows, visible)
    # Independent search over all total binary functions.
    possible = any(all(d[2*q+o if visible else o] == a for q, o, a in rows)
                   for d in product(range(2), repeat=4 if visible else 2))
    if possible:
        valid = conflict is None and table is not None and all(
            table[(q, o) if visible else o] == a for q, o, a in rows)
    else:
        i, j = conflict
        q, o, a = rows[i]
        r, p, b = rows[j]
        valid = table is None and i < j and o == p and a != b and (not visible or q == r)
    if not valid:
        raise AssertionError((rows, visible, table, conflict))
    return possible


if __name__ == "__main__":
    construct = run_path(str(Path(__file__).with_name("st04.py")))["construct"]
    counts = Counter()
    for rows in product(product(range(2), repeat=3), repeat=4):
        visible = audit(rows, True)
        hidden = audit(rows, False)
        _, obs, answers = zip(*rows)
        width = construct(obs, answers)[0]
        if hidden != (width == 0) or (hidden and not visible):
            raise AssertionError(rows)
        counts["shared" if hidden else "needs_question" if visible else "conflict"] += 1
    print(dict(counts))

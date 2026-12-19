"""ST04 | Minimum extra evidence for a finite question.

Run python3 -I st04.py beside core.sh. Each row represents one world.
The observer sees o and an extra fixed-width message from an informed
sender. The receiver must recover a exactly. No probability model is used.

For each observation, count distinct answers. Let k be the largest count.
Necessity: k answers sharing one observation require k distinct messages.
Sufficiency: number the answers locally from zero within each observation.
Thus ceil(log2(k)) bits suffice and are necessary. For the sealed boxes,
one bit distinguishes two locations under an identical inscription.
This measures how much evidence would suffice if available. It supplies
no way to discover that evidence and assumes no theological conclusion.
"""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from subprocess import check_output


def construct(observations, answers):
    """Return width, messages per world and a partial decoding table."""
    if not observations or len(observations) != len(answers):
        raise ValueError("expected equally many observations and answers, nonempty")
    groups, table, messages = {}, {}, []
    for obs, answer in zip(observations, answers):
        codes = groups.setdefault(obs, {})
        code = codes.setdefault(answer, len(codes))
        table[obs, code] = answer
        messages.append(code)
    width = (max(map(len, groups.values())) - 1).bit_length()
    return width, messages, table


def feasible(obs, answers, width):
    """Independent oracle: try all message assignments and reject collisions."""
    conflicts = [(i, j) for i in range(len(obs)) for j in range(i)
                 if obs[i] == obs[j] and answers[i] != answers[j]]
    return any(all(m[i] != m[j] for i, j in conflicts)
               for m in product(range(1 << width), repeat=len(obs)))


def check(obs, answers):
    bits, messages, table = construct(obs, answers)
    if len(messages) != len(obs) or any(
            not 0 <= m < 1 << bits or table[o, m] != a
            for o, m, a in zip(obs, messages, answers)):
        raise AssertionError((obs, answers, "invalid witness"))
    # Smaller widths embed in the next larger alphabet.
    if bits and feasible(obs, answers, bits - 1):
        raise AssertionError((obs, answers, "shorter code exists"))
    return bits


if __name__ == "__main__":
    core = Path(__file__).with_name("core.sh")
    old = json.loads(check_output(["sh", str(core), "test"], timeout=5))
    pairs = list(product(product(range(2), repeat=2), repeat=2))
    if [check(o, a) == 0 for o, a in pairs] != list(map(bool, old["decoders"])):
        raise AssertionError("core disagreement")
    counts = Counter(check(o, a) for o in product(range(2), repeat=4)
                     for a in product(range(3), repeat=4))
    print("16 core comparisons passed. Four worlds, binary observations,"
          " ternary answers. Cases by required bits", dict(sorted(counts.items())))

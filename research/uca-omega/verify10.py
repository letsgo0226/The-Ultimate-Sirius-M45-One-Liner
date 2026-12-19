"""Run python3 -I verify09.py. Example for A or B queried on A.
 echo '[2,0,0,[[0,3]],1]' | sh st10.sh cnf
Input [n,facts,forbidden,clauses,query] uses ST08 masks. In cnf mode
n is 1..16. Each [b,h] means some bit in b is false or some bit in h
is true. Empty heads forbid bodies. Singleton heads saturate first.
For an unsatisfied clause every extension must add a head bit. Trying
each such bit is complete and recursion strictly increases the true set.
Search can be exponential. Each returned model is checked before output.
proof appends two trees (false for open sides). Each node lists the
Horn closure followed by children in ascending head-bit order. Trees
can grow exponentially. reflect queries whether the generated source
round-trips through the codec via an equivalence between two atoms.
This does not read the on-disk file or prove general correctness.
"""
from itertools import product
import json
from pathlib import Path
from runpy import run_path
from subprocess import check_output, run

root = Path(__file__).resolve().parent
core = root / 'st10.sh'
src = core.read_bytes()


def call(*args, data=b''):
    return check_output(['sh', core, *args], input=data, timeout=15)


def check(ok):
    if not ok:
        raise AssertionError('ST10 verification failed')


check(src.isascii() and src.count(b'\n') == 1 and len(src) <= 2048)
check(call() == src)
for mode in ('test', 'tm'):
    check(call(mode) == check_output(['sh', root / 'core.sh', mode], timeout=5))
for raw in (b'', b'\0', b'\xff', bytes(range(256)), src):
    code = call('encode', raw.hex()).strip().decode()
    number = sum(d * 257**i for i, d in enumerate(
        reversed([1] + [x+1 for x in raw])))
    check(int(code, 0) == number and bytes.fromhex(call('decode', code).decode()) == raw)
check(call('self').strip().decode() == hex(number))
solve = run_path(str(root / 'st07.py'))['solve']
pool = ((1, 2), (2, 4), (4, 1), (3, 4), (5, 2), (6, 1))
cases = []
for flags in product(range(2), repeat=6):
    rules = [r for r, use in zip(pool, flags) if use]
    cases.extend((3, f, z, rules, p) for f, z, p in product(range(8), range(8), (1, 2, 4)))
cases.append((256, 1, 0, [(1<<i, 2<<i) for i in reversed(range(255))], 1<<255))
out = call('solve', data=''.join(json.dumps(c)+'\n' for c in cases).encode())
for case, line in zip(cases, out.splitlines(), strict=True):
    status, witnesses = solve(*case)
    label, u, v = json.loads(line)
    check(status == label and tuple(x for x in (u, v) if x is not None) == witnesses)
    for side, x in enumerate((u, v)):
        if x is not None:
            check(bool(x & case[-1]) == side)
for bad in ('[0,0,0,[],1]', '[257,0,0,[],1]', '[3,true,0,[],1]',
            '[3,0,0,[],3]', '[3,0,0,[[1,3]],2]'):
    result = run(['sh', core, 'solve'], input=bad.encode(), capture_output=True, timeout=5)
    check(result.returncode == 2 and not result.stdout)
print(len(src), 'bytes, quine, self, legacy modes, 5 codec pairs,',
      len(cases), 'solver cases and 5 rejections passed')

from itertools import combinations_with_replacement
from tempfile import TemporaryDirectory

def batch(rows):
    data = ''.join(json.dumps(row)+'\n' for row in rows).encode()
    return list(map(json.loads, call('cnf', data=data).splitlines()))

# All unordered pairs of 3-variable clauses, including tautologies.
rows = [(3, 0, 0, pair, q)
        for pair in combinations_with_replacement(product(range(8), repeat=2), 2)
        for q in (1, 2, 4)]
rows.extend([(16, 0, 1, [(0, 3), (2, 12), (4, 0)], 8),
             (3, 0, 0, [(0, 3), (1, 4), (4, 0)], 2)])
for (n, f, z, rules, q), (label, u, v) in zip(rows, batch(rows), strict=True):
    models = [set(), set()]
    for x in range(1 << n):
        if x & f == f and not x & z and all(x & b != b or x & h for b, h in rules):
            models[bool(x & q)].add(x)
    names = {(False, False): 'inconsistent', (True, False): 'refuted',
             (False, True): 'entailed', (True, True): 'unknown'}
    check(label == names[tuple(map(bool, models))])
    for w, allowed in zip((u, v), models):
        check(w in allowed if allowed else w is None)
print(len(rows), 'CNF cases passed')

# Inject false witnesses in disposable copies, never modify the real core.
with TemporaryDirectory() as tmp:
    for side in ('u', 'v'):
        bad = Path(tmp) / 'fault.sh'
        bad.write_bytes(src.replace(b'for w,x,y in', (side+'=0;').encode()+b'for w,x,y in')
                        .replace(b'=0;for w', b'=0\\n  for w'))
        result = run(['sh', bad, 'cnf'], input=b'[2,0,0,[[0,3]],1]\n',
                     capture_output=True, timeout=5)
        check(result.returncode == 3 and not result.stdout)

# A finite proposition about this decoder. E = round trip succeeded,
# Q = quine matched, R = both checks passed. Encode R iff E and Q.
e = bytes.fromhex(call('decode', call('self').strip().decode()).decode()) == src
q = call() == src
facts = int(e) + 2*int(q)
rules = [(3, 4), (4, 1), (4, 2)]
check(batch([(3, facts, 3 ^ facts, rules, 4), (3, 1, 2, rules, 4)]) ==
      [['entailed', None, 7], ['refuted', 1, None]])
print('two injected faults rejected and two reflection cases passed')

def closed(seed, forbidden, rules, tree):
    """Check a sufficient derivation, without invoking the core."""
    if type(tree) is not list or not tree or type(tree[0]) is not int:
        return False
    v, *children = tree
    # Compute the least closure independently with simultaneous rounds.
    while True:
        new = seed
        for b, h in rules:
            if h and not (h & (h-1)) and not b & ~seed:
                new |= h
        if new == seed:
            break
        seed = new
    if v != seed:
        return False
    if v & forbidden:
        return not children
    for b, h in rules:
        if not b & ~v and not h & v:
            heads = [1 << i for i in range(h.bit_length()) if h >> i & 1]
            return len(children) == len(heads) and all(
                closed(v | bit, forbidden, rules, child)
                for bit, child in zip(heads, children))
    return False


rows.append((3, 0, 3, [(0, 3)], 4))
data = ''.join(json.dumps(row)+'\n' for row in rows).encode()
proofs = list(map(json.loads, call('proof', data=data).splitlines()))
count = 0
for row, answer, result in zip(rows, batch(rows), proofs, strict=True):
    check(result[:3] == answer)
    _, f, z, rules, q = row
    for w, tree, x, y in zip(answer[1:], result[3:], (f, f|q), (z|q, z), strict=True):
        if w is None:
            check(closed(x, y, rules, tree))
            check(not closed(x, y, rules, [tree[0]^1, *tree[1:]]))
            count += 1
        else:
            check(tree is False)
tree = proofs[-1][3]
for bad in (tree[:-1], tree[::-1], [0,[2],[1]], [0,[1],[1]], [0,[1],[2],[2]]):
    check(not closed(0, 7, [(0,3)], bad))
check(json.loads(call('reflect')) == ['entailed', None, 3])
with TemporaryDirectory() as tmp:
    fault = Path(tmp) / 'reflect.sh'
    fault.write_bytes(src.replace(b'D(G(d))==d', b'D(G(d))!=d'))
    check(json.loads(check_output(['sh', fault, 'reflect'], timeout=5)) ==
          ['refuted', 0, None])
print(len(rows), 'proof cases,', count, 'closed trees and root mutations,',
      '5 structural mutations and both internal reflection outcomes passed')

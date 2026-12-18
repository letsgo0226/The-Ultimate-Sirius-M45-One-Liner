"""Run python3 -I verify08.py. Example from this directory:
echo '[3,1,0,[[1,2],[2,4]],4]' | sh st08.sh solve

Each line gives atom count (1..256), facts, forbidden bits, Horn rules
[body mask, single head bit], and one query bit. Output is status plus
false and true branch models respectively, null for a closed branch.
Each branch computes the least fixed point of forward chaining. Any
model extending the seed contains every added bit, so a forbidden bit
closes the branch. Otherwise the closure is itself a witness.
This two-branch tableau is limited to the ST07 Horn fragment.

No arguments reproduce the source. self emits its base-257 number in hex.
encode accepts hex bytes and emits decimal or 0x for large integers.
decode accepts either format. Use Python 3.11+ with default integer limits.
"""
from itertools import product
import json
from pathlib import Path
from runpy import run_path
from subprocess import check_output, run

root = Path(__file__).resolve().parent
core = root / 'st08.sh'
src = core.read_bytes()


def call(*args, data=b''):
    return check_output(['sh', core, *args], input=data, timeout=15)


def check(ok):
    if not ok:
        raise AssertionError('ST08 verification failed')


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

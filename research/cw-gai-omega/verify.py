"""Black-box CLI tests + a separate deque-based exhaustive oracle."""
from collections import deque
from itertools import product
from pathlib import Path
import json
import random
import subprocess

from model import canonical, hash_bytes, plan

P = Path(__file__).resolve().parent
S = P / "CW_GAI_Omega.sh"
COUNT = 0


def check(b):
    global COUNT
    if not b:
        raise AssertionError("test discrepancy")
    COUNT += 1


def shell(cmd, data=b"", interpreter="sh", ok=True):
    r = subprocess.run([interpreter, str(S), *cmd], input=data, capture_output=True, timeout=5)
    if ok and r.returncode:
        raise AssertionError(r.stderr)
    return r.stdout if ok else r.returncode


def reference(b, u, stop, r):
    r = [[v, d] for v, d in r]
    q = deque(range(len(r)))
    q.rotate(-u)
    trail = []
    while b and not stop:
        for _ in r:
            i = q.popleft()
            q.append(i)
            if r[i][0] and not sum(r[k][0] for k in r[i][1]):
                break
        else:
            break
        b -= 1
        r[i][0] -= 1
        trail.append(i)
    return [b, q[0], stop, r, trail]


def expect_bad(f):
    try:
        f()
    except ValueError:
        check(True)
    else:
        raise AssertionError("unsafe input accepted")


raw = S.read_bytes()
check(raw.isascii() and len(raw) <= 2048 and raw.count(b"\n") == 1)
for sh in ("sh", "bash", "dash"):
    check(shell([], interpreter=sh) == raw)
rng = random.Random(81203)
for n in [0, 1, 256, 1024, 8192]:
    b = bytes(range(256)) if n == 256 else rng.randbytes(n)
    enc = shell(["encode"], b)
    expected = 257 ** len(b) + sum((c+1)*257**i for i,c in enumerate(reversed(b))) if n <= 1024 else None
    check(expected is None or int(enc, 16) == expected)
    check(shell(["decode"], enc) == b)
for b in (b"0", b"-1", b"101", b"0"*17001):
    check(shell(["decode"], b, ok=False) != 0)
check(shell(["encode"], bytes(8193), ok=False) != 0)
for fixture in ([], [0,0,0,[]], [129,0,0,[[1,[]]]], [0,1,0,[[1,[]]]],
                [1,0,False,[[1,[]]]], [1,0,0,[[1,[0]]]], [1,0,0,[[1,[]],[1,[0,0]]]],
                [1,0,0,[[True,[]]]], [1,0,0,[[1,[]]]*33]):
    check(shell(["plan"], canonical(fixture), ok=False) != 0)
check(shell(["plan"], b" "*8193, ok=False) != 0)
for n in (1, 2, 3):
    edges = [(i,j) for i in range(n) for j in range(i)]
    for mask, units, u, stop, budget in product(range(1<<len(edges)),product(range(2),repeat=n),range(n),range(2),(0,1,2,4)):
        jobs = [[v,[j for k,(a,j) in enumerate(edges) if i==a and mask>>k&1]] for i,v in enumerate(units)]
        args = [budget,u,stop,jobs]
        check(json.loads(shell(["plan"],canonical(args))) == reference(*args))
big = [128,31,0,[[128,[]] for _ in range(32)]]
check(json.loads(shell(["plan"],canonical(big))) == reference(*big))
a = json.loads((P/"example.json").read_bytes())
full,_,walk = plan(a,7)
check(walk == [0,1,0,1,0,2,2])
for n in range(8):
    c,h,first = plan(a,7,slice_units=n)
    split,hh,second = plan(a,7,c,h)
    check(first+second == walk and json.loads(split)["trace"] == json.loads(full)["trace"])
    check(plan(a,7,split,hh)[2] == [])
c,h,_ = plan(a,7,slice_units=1)
_,latest,_ = plan(a,7,slice_units=2)
expect_bad(lambda: plan(a,7,c,latest))
expect_bad(lambda: plan(a,7,c+b" ",h))
expect_bad(lambda: plan(a,7,c))
expect_bad(lambda: plan(a,7,None,h))
bad = dict(json.loads(c),trace=[2])
tampered = canonical(bad)
expect_bad(lambda: plan(a,7,tampered,hash_bytes(tampered)))
expect_bad(lambda: plan(a,7,c,hash_bytes(c+b"x")))
expect_bad(lambda: plan([dict(a[0],command="forbidden")],7))
expect_bad(lambda: plan([a[0],dict(a[0],id="copy")],7))
expect_bad(lambda: plan([dict(a[0],deps=["resident-a"])],7))
expect_bad(lambda: plan([dict(a[0],units=2),*a[1:]],7,c,h))
expect_bad(lambda: plan(a,7,c,h,stop=1))
st,hs,m = plan(a,7,c,h,stop=True)
check(m == [] and plan(a,7,st,hs,stop=False)[2] == [])
partial,hp,_ = plan(a,1)
check(plan(a,128,partial,hp)[2] == [])
print(f"PASS: {COUNT} checks; core={len(raw)} bytes; sha256={hash_bytes(raw)}")

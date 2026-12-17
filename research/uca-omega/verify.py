"""Independent checks. Run with python3 -I verify.py."""
from pathlib import Path
from subprocess import check_output
import json

core = Path(__file__).with_name('core.sh')
src = core.read_bytes()

def check(ok):
    if not ok:
        raise ValueError('verification failed')

def run(*args):
    return check_output(['sh', str(core), *args], timeout=5)

check(src.isascii() and len(src) <= 2048 and src.count(b'\n') == 1)
check(run() == src)
data = json.loads(run('test'))
maps = [[0,0],[0,1],[1,0],[1,1]]
expected = []
for x,y in maps:
    for a,b in maps:
        # Interpolate the forced entries of a partial function.
        if x == y:
            ds = [] if a != b else [d for d in maps if d[x] == a]
        else:
            ds = [[a,b] if x == 0 else [b,a]]
        expected.append(ds)
check(data == dict(decoders=expected, fixed=[[0],[0,1],[],[1]],
                   closed=[], counter=[[1,1,0]]))
check(run('tm') == b'1 2 [1, 1, 1]\n')
for raw in (b'', b'\0', b'\xff', bytes(range(256)), src):
    digits = [1]+[x+1 for x in raw]
    n = sum(x*257**i for i,x in enumerate(reversed(digits)))
    check(run('encode',raw.hex()).strip() == str(n).encode())
    check(run('decode',str(n)) == raw.hex().encode()+b'\n')
print(len(src),'bytes; quine, 16 decoder tables, 4 fixed point sets, logic, TM and 5 codec pairs passed')

from pathlib import Path
from subprocess import check_output
from itertools import product
from collections import Counter

path = Path(__file__).with_name('humor.sh')
raw = path.read_bytes()
def check(ok):
    if not ok:
        raise ValueError("verification failed")

check(raw.isascii() and raw.count(b'\n') == 1 and len(raw) <= 2048)
for shell in ('sh', 'bash'):
    def run(*args):
        return check_output([shell, str(path), *args], timeout=10)
    check(run() == raw)
    rows = run('scan').decode().splitlines()
    check(len(rows) == 145)
    sets = [set(), {'truth'}, {'dignity'}, {'truth','dignity'}]
    counts = Counter()
    seen = set()
    for row in rows[:-1]:
        n,a,b,h,k,w,v = map(int,row.split())
        check(n == int(f'{a}{b}{h}{k}',4))
        A,B,H,K = (sets[i] for i in (a,b,h,k))
        check(w == bool(H and K) and v == (A <= H and B <= K))
        seen.add((a,b,h,k))
        counts[w,v] += 1
    check(seen == set(product(range(1,4),range(1,4),range(4),range(4))))
    check([counts[p] for p in product(range(2),repeat=2)] ==
          list(map(int,rows[-1].split())) == [63,0,56,25])
    print(shell, 'PASS', len(seen), 'models and exact quine')

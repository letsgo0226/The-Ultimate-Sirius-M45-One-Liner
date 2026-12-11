"""Replay a UIPEC packet via the published PUTM Unified codec (optional)."""
from pathlib import Path
import hashlib,json,subprocess,sys
p=Path(sys.argv[1]).resolve()
assert hashlib.sha256(p.read_bytes()).hexdigest()=='56e4eec410e14d0cbdfcf2b3ad511221eb2d6adc9285c0bbc56f6616faaf3427'
q=Path(__file__).with_name('UIPEC_Omega.sh').resolve()
def sh(f,*a,data=b''):
    return subprocess.check_output(['sh',str(f),*a],input=data,timeout=15)
for name,body,ans in [
 ('compare', [[[1,0],[[0],[1],[2]]],[[0,1],[[0],[1],[2]]]], [True,False,True,False]),
 ('transfer', [[[[1],[[0],[1]]]],[[[1],[[0],[1]]]]], [[0],True,True]),
 ('kernel', [[True,True],[[1],[0]]], [0,1]),
]:
    packet=json.dumps(body,separators=(',',':')).encode()
    g=sh(p,'encode',data=packet).strip().decode()
    out=sh(p,'decode',g)
    assert out==packet and json.loads(sh(q,name,data=out))==ans
print('PASS: 3 UIPEC JSON packets encode/decode/replay byte-exactly via pinned PUTM Unified')

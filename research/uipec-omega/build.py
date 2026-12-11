from pathlib import Path
from base64 import b85encode
from shlex import quote
import zlib
raw=Path('model.py').read_bytes()
assert raw.isascii()
P='exec python3 -Ic '
T=' "$@"\n'
c=zlib.compressobj(9,wbits=-15)
payload=b85encode(c.compress(raw)+c.flush())
S=f"import sys,zlib,shlex\nfrom base64 import b85decode\nB=({P!r}+shlex.quote('s='+repr(s)+';exec(s)')+{T!r}).encode()\nexec(zlib.decompress(b85decode({payload!r}),-15))"
out=(P+quote('s='+repr(S)+';exec(s)')+T).encode()
assert out.isascii() and len(out)<=2048 and out.count(b'\n')==1
Path('UIPEC_Omega.sh').write_bytes(out)
print(len(out))

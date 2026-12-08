import base64,hashlib,json,zlib,tempfile,subprocess,sys
from pathlib import Path
p=Path(__file__).resolve().parent
expected='047909f589f6069e1f421ee86cd4ffccf37bed5df0cfd885a3fd7fc6f6ecb395'
def decode(s):
 b=zlib.decompress(base64.b64decode(s,validate=True))
 if len(b)!=470100 or hashlib.sha256(b).hexdigest()!=expected:raise ValueError('anchor mismatch')
 return b
s=''.join((p/'historical_quine.b64').read_text().splitlines())
assert len(s)==126592
b=decode(s)
for bad in (s[:-4],base64.b64encode(zlib.compress(b+b'!')).decode()):
 try:decode(bad)
 except (ValueError,zlib.error):pass
 else:raise AssertionError('invalid payload')
with tempfile.TemporaryDirectory() as t:
 d=Path(t);q=d/'q.py';q.write_bytes(b);out=d/'out'
 subprocess.run([sys.executable,str(q),str(out)],check=True,timeout=20,env={'PATH':'/nonexistent'},cwd=d)
 assert (out/'historical_quine.py').read_bytes()==b
 subprocess.run([sys.executable,str(out/'archive.py'),'verify',str(out/'history_sha256.json'),str(out/'archive.json')],check=True,timeout=30,env={'PATH':'/nonexistent'},cwd=out)
print('PASS: versioned quine exact recovery, fixed SHA-256, 2 export counterexamples')

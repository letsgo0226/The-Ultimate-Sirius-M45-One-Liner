import subprocess,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
c=p/'cl.sh'
def call(a=(),b=b''):return subprocess.check_output(['sh',str(c),*a],input=b,timeout=10)
assert len(c.read_bytes())<=2048 and call()==c.read_bytes()
for b in (b'',bytes(range(256)),c.read_bytes()):
 assert call(['decode'],call(['encode'],b))==b
assert call(['decode'],call(['self']))==c.read_bytes()
t={'0:0':[-1,'0',0],'0:1':[-1,'1',0]}
b=json.dumps([t,'1']).encode()
assert json.loads(call(['0','2'],b))=={'next':2}
assert json.loads(call(['2','4'],b))==['1',3,2]
assert json.loads(call(['0','4'],b))==['1',3,2]
assert json.loads(call(['0','8'],json.dumps([{'0:_':[0,'_',0]},'x']).encode()))=={'next':8}
g=p.parent/'gai-omega'/'v06'/'gai.sh'
assert hashlib.sha256(g.read_bytes()).hexdigest()=='17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91'
print('PASS: quine, encoding, fair search, bounded resume, nonhalting case, GAI core anchor')

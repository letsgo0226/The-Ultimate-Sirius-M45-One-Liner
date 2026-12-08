import subprocess,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
core=p/'cl.sh'
def call(*a,b=b''):return subprocess.check_output(['sh',str(core),*a],input=b,timeout=10)
def encode(b):
 n=1
 for x in b:n=n*257+x+1
 return n
def inverse(n):
 if type(n)!=int or n<1:raise ValueError('code')
 out=[]
 while n>1:
  n,r=divmod(n-1,257);out.append(r)
 if n!=1:raise ValueError('prefix')
 return bytes(reversed(out))
def verify(c,expected):
 if set(c)!={'code','sha256','size'}:raise ValueError('schema')
 b=inverse(int(c['code'],16))
 if b!=expected or len(b)!=c['size'] or hashlib.sha256(b).hexdigest()!=c['sha256']:raise ValueError('witness')
 return b
if __name__=='__main__':
 b=core.read_bytes();g=call('self').decode().strip()
 assert len(b)<=2048 and int(g,16)==encode(b)
 c=dict(code=g,sha256=hashlib.sha256(b).hexdigest(),size=len(b))
 assert verify(c,b)==call('decode',b=g.encode())==call()==b
 for bad in (dict(c,code=hex(encode(b+b'!'))),dict(c,sha256='bad'),dict(c,size=0),dict(c,code='0x0')):
  try:verify(bad,b)
  except ValueError:pass
  else:raise AssertionError('invalid self certificate')
 print('PASS: independent self-code inversion, exact quine, 4 counterexamples')
 print(json.dumps(dict(size=len(b),sha256=c['sha256'])))

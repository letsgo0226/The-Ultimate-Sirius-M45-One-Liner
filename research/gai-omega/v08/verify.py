import hashlib,json,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
core=p.parent/'v06/gai.sh'
anchor='17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91'
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def run(n,s=None):return subprocess.check_output(['sh',str(core),str(n)]+([] if s is None else [s]),timeout=10).decode().strip()
def verify(c):
 if set(c)!={'core','parent','steps','state'} or type(c['steps']) is not int or c['steps']!=10:raise ValueError('schema')
 if c['core']!=anchor or hashlib.sha256(core.read_bytes()).hexdigest()!=anchor:raise ValueError('anchor')
 a=run(10)
 if c['parent']!=h(a) or c['state']!=run(10,a) or c['state']!=run(20):raise ValueError('replay')
c=json.loads((p/'certificate.json').read_text())
verify(c)
for k,v in [('core','bad'),('parent','bad'),('steps',True),('steps',11),('state','bad')]:
 try:verify(dict(c,**{k:v}))
 except ValueError:pass
 else:raise AssertionError(k)
assert run(10,c['state'])==run(30)
print('PASS: versioned certificate, 5 counterexamples, 30-step recovery')

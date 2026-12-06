from pathlib import Path
import subprocess, json, hashlib
p=Path(__file__).with_name('CL-Omega.sh')
def check(ok):
    if not ok: raise RuntimeError('verification failed')
def run(*args):
    return subprocess.check_output(['sh',str(p),*map(str,args)],timeout=30)
check(len(p.read_bytes())==867)
check(hashlib.sha256(p.read_bytes()).hexdigest()=='6c6e043a83aa26f13a8c20b49dce9db934a81abd23d68c10e72e9dce1f86ee2e')
check(run()==p.read_bytes())
for n,s in [(0,0),(10000,0),(1,2**64-1),(2,2**64-1)]:
    d=json.loads(run(n,s))
    check(d['state']==(s+n)%2**64 and d['source_bytes']==867 and d['steps']==n and d['continuity'] is True)
for args in [(-1,0),(10001,0),(1,-1),(1,2**64)]:
    check(subprocess.run(['sh',str(p),*map(str,args)],capture_output=True,timeout=30).returncode!=0)
print('PASS')

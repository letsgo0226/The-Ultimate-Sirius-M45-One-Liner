from pathlib import Path
import subprocess, json, hashlib
p=Path(__file__).with_name("CL-Omega.sh")
def run(*args):
    return subprocess.check_output(["sh",str(p),*map(str,args)])
assert len(p.read_bytes())==867
assert hashlib.sha256(p.read_bytes()).hexdigest()=="6c6e043a83aa26f13a8c20b49dce9db934a81abd23d68c10e72e9dce1f86ee2e"
assert run()==p.read_bytes()
for n,s in [(0,0),(10000,0),(1,2**64-1)]:
    d=json.loads(run(n,s))
    assert d["state"]==(s+n)%2**64 and d["source_bytes"]==867
print("PASS")

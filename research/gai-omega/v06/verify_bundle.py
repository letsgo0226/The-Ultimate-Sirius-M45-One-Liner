import subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[3]
base=Path('research/gai-omega/v06')
paths=[base/x for x in ('gai.sh','verify.py','memory/step10.txt','certificate.json','hierarchy_nondegenerate.py','bundle.py','verify_bundle.py')]+[Path('.github/workflows')/x for x in ('gai-omega-v06-memory.yml','gai-omega-v06.yml','gai-omega-v06-bundle.yml')]
with tempfile.TemporaryDirectory() as d:
 dst=Path(d)
 subprocess.run(['python3',str(root/base/'bundle.py'),d],check=True)
 assert {p.relative_to(dst) for p in dst.rglob('*') if p.is_file()}==set(paths)
 for p in paths:assert (root/p).read_bytes()==(dst/p).read_bytes(),p
 subprocess.run(['python3',str(dst/base/'verify.py')],check=True)
 subprocess.run(['python3',str(dst/base/'hierarchy_nondegenerate.py')],check=True)
 def run(*a):return subprocess.check_output(['sh',str(dst/base/'gai.sh'),*a])
 assert run('10')==(dst/base/'memory/step10.txt').read_bytes()
 assert run('10',run('10').decode().strip())==run('20')
print('PASS: bundle byte equality and replay')

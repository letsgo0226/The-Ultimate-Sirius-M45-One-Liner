set -eu
sha256sum -c SHA256SUMS
python3 -I pack.py | cmp - CSV-Review-ST59.zip
openssl pkeyutl -verify -rawin -pubin -inkey release.pub -sigfile release.sig -in CSV-Review-ST59.zip
python3 -I - <<'PY'
import subprocess,tempfile,pathlib,zipfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    b=Path('CSV-Review-ST59.zip').read_bytes()
    (p/'tamper').write_bytes(b[:-1]+bytes([b[-1]^1]))
    r=subprocess.run('openssl pkeyutl -verify -rawin -pubin -inkey release.pub -sigfile release.sig -in'.split()+[str(p/'tamper')],capture_output=True)
    assert r.returncode==1
    with zipfile.ZipFile('CSV-Review-ST59.zip') as z:
        assert all(Path(n).name==n for n in z.namelist())
        z.extractall(p)
    subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=p,check=True)
    subprocess.run(['node',str(Path('test_ui.mjs').resolve())],cwd=p,check=True,timeout=30)
    print('PASS altered ZIP rejected; extracted files verified')
PY
python3 -I build.py | cmp - core.sh
test "$(wc -c <core.sh)" -le 2048
test "$(wc -l <core.sh)" -eq 1
for shell in bash dash; do "$shell" core.sh | cmp - core.sh; done
python3 -I regression.py
python3 -I economics.py
python3 -I independent.py
sha256sum -c SHA256SUMS

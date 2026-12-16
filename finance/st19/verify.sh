set -eu
sha256sum -c SHA256SUMS
test "$(wc -c < core.sh)" -le 2048
test "$(wc -l < core.sh)" -eq 1
python3 -I build.py | cmp - core.sh
sh core.sh | cmp - core.sh
python3 -I - <<'PY'
import pathlib,tempfile,subprocess,shutil
assert pathlib.Path('core.sh').read_bytes().isascii()
with tempfile.TemporaryDirectory() as d:
    for p in ['../tests.py','../study.py','core.sh']:
        shutil.copy(p,d)
    subprocess.run(['python3','-I','tests.py'],cwd=d,check=True,timeout=45)
PY
python3 -I simulate.py
python3 -I audit.py
python3 -I checks.py
python3 -I service.py | cmp - report.md
sha256sum -c SHA256SUMS

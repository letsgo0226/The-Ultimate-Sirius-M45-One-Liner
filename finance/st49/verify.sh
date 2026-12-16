set -eu
sha256sum -c SHA256SUMS
test "$(wc -c < core.sh)" -le 2048
test "$(wc -l < core.sh)" -eq 1
python3 -I build.py
for shell in bash dash; do "$shell" core.sh | cmp - core.sh; done
python3 -I regression.py
python3 -I model.py
python3 -I validate.py
python3 -I pack.py
sha256sum -c SHA256SUMS
python3 -I - <<'PY'
from zipfile import ZipFile
from pathlib import Path
import tempfile,subprocess,sys
with tempfile.TemporaryDirectory() as d:
    with ZipFile('CSV-Review-ST49.zip') as z:
        assert all(Path(n).name==n for n in z.namelist())
        z.extractall(d)
    subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=d,check=True)
    subprocess.run([sys.executable,'-I','kit_tests.py'],cwd=d,check=True,timeout=60)
PY

set -eu
sha256sum -c SHA256SUMS
test "$(wc -c < core.sh)" -le 2048
test "$(wc -l < core.sh)" -eq 1
python3 -I -c "from pathlib import Path; assert Path('core.sh').read_bytes().isascii()"
python3 -I build.py | cmp - core.sh
sh core.sh | cmp - core.sh
python3 -I replay.py
python3 -I audit.py
python3 -I tests.py
python3 -I economics.py | cmp - economics.csv
python3 -I customer_check.py rows.csv claims.csv findings.json
python3 -I customer_check.py rows.csv corrected.csv clean.json
sha256sum -c SHA256SUMS

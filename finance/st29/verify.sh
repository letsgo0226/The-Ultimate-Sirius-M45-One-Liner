set -eu
sha256sum -c SHA256SUMS
test "$(wc -c < core.sh)" -le 2048
test "$(wc -l < core.sh)" -eq 1
python3 -I -c "from pathlib import Path; assert Path('core.sh').read_bytes().isascii()"
python3 -I build.py | cmp - core.sh
sh core.sh | cmp - core.sh
python3 -I replay.py
python3 -I audit.py
python3 -I check.py
python3 -I service.py | cmp - report.md
sha256sum -c SHA256SUMS

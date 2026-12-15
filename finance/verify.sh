set -eu
sha256sum -c SHA256SUMS
test "$(wc -c < core.sh)" -le 2048
test "$(wc -l < core.sh)" -eq 1
python3 -I build.py | cmp - core.sh
sh core.sh | cmp - core.sh
sh history/core.sh | cmp - history/core.sh
python3 -I tests.py
python3 -I study.py
sha256sum -c SHA256SUMS

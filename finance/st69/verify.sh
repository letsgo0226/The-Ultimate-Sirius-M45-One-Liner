set -eu
sha256sum -c SHA256SUMS
python3 -I build.py | cmp - core.sh
test "$(wc -c <core.sh)" -le 2048
test "$(wc -l <core.sh)" -eq 1
for shell in bash dash; do "$shell" core.sh | cmp - core.sh; done
python3 -I pack.py | cmp - CSV-Review-ST69.zip
python3 -I model.py | cmp - certificate.json
python3 -I audit.py
python3 -I regression.py
sha256sum -c SHA256SUMS

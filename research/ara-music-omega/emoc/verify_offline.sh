#!/bin/sh
set -eu
cd "$(dirname "$0")"
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT HUP INT TERM
(cd search && python3 -B -m unittest)
for receipt in receipts/*.json; do python3 -B search/independent.py "$receipt" >/dev/null; done
node test-adapter.js
sh winner.generated.sh run > "$t/spec.json"
cmp winner.canonical.json "$t/spec.json"
sh winner.generated.sh quine > "$t/reprint.sh"
cmp winner.generated.sh "$t/reprint.sh"
echo 'Finite higher-order certificate and shared Meta-Quine revalidated.'

#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
python3 -B -m unittest discover -s tests
(cd logic && python3 -B -m unittest
 for name in love_ethics minority_safety uncertainty_not_absence; do
   python3 -B tree.py "examples/$name.json" > "$tmp/logic-$name.json"
   cmp "../fixtures/logic/$name.json" "$tmp/logic-$name.json"
   python3 -B verify.py "examples/$name.json" "$tmp/logic-$name.json"
 done
)
python3 -B -m unittest verification.test_independent
python3 -B -m tm.transition_compiler tm/ethics.dsl.json > "$tmp/machine.json"
cmp tm/machine.json "$tmp/machine.json"
python3 -B optimizer.py fixtures/peace.json > "$tmp/cert.json"
cmp fixtures/certificate.json "$tmp/cert.json"
python3 -B -m verification.independent fixtures/peace.json "$tmp/cert.json"
python3 -B research_session.py fixtures/peace.json > "$tmp/receipt.json"
cmp fixtures/research-receipt.json "$tmp/receipt.json"
echo 'UPO vOmega offline closed loop verified.'

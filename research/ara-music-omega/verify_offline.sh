#!/bin/sh
set -eu
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
(cd core && python3 -B -m unittest && python3 -B photon_reference.py)
(cd proof && python3 -B -m unittest)
python3 -B core/canonical_spec.py < audio/score.json > "$scratch/score.json"
sh core/ARA-MUSIC-Omega.sh encode < "$scratch/score.json" > "$scratch/code"
sh core/ARA-MUSIC-Omega.sh specialize < "$scratch/code" > "$scratch/work.sh"
sh "$scratch/work.sh" run > "$scratch/replay.json"
cmp "$scratch/score.json" "$scratch/replay.json"
sh "$scratch/work.sh" quine > "$scratch/reprint.sh"
cmp "$scratch/work.sh" "$scratch/reprint.sh"
python3 -B proof/optimize.py "$scratch/score.json" > "$scratch/proof.json"
python3 -B proof/verify.py "$scratch/score.json" "$scratch/proof.json" --replay > "$scratch/proof-replay.json"
cmp "$scratch/score.json" "$scratch/proof-replay.json"
if [ -f score.certificate.json ]; then
  cmp score.certificate.json "$scratch/proof.json"
fi
echo 'Core Quines, original score, independent certificate and photon analogue verified offline.'

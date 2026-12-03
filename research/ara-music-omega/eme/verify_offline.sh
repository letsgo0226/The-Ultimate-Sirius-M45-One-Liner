#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
node --test test-eme.js
node test-player.js
(cd math && python3 -B -m unittest && python3 -B certificate.py verify sample-certificate.json)
node trace.js 444 9 > "$tmp/spec.json"
python3 -B ../core/canonical_spec.py < "$tmp/spec.json" > "$tmp/canon.json"
cmp field-score.json "$tmp/canon.json"
sh ../core/ARA-MUSIC-Omega.sh pack < "$tmp/canon.json" > "$tmp/q.sh"
sh "$tmp/q.sh" run > "$tmp/replay.json"
cmp field-score.json "$tmp/replay.json"
sh "$tmp/q.sh" quine > "$tmp/quine.sh"
cmp "$tmp/q.sh" "$tmp/quine.sh"
python3 -B ../core/canonical_spec.py < audio/score.json > "$tmp/audio.json"
python3 -B ../proof/optimize.py "$tmp/audio.json" > "$tmp/proof.json"
python3 -B ../proof/verify.py "$tmp/audio.json" "$tmp/proof.json" --replay > "$tmp/opt-replay.json"
cmp "$tmp/audio.json" "$tmp/opt-replay.json"
echo "Prime-field law, verified enclosures, Quine, and bounded music-certificate replay passed."

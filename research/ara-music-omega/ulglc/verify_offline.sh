#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
python3 -B -m unittest
python3 -B independent.py title-metadata-certificate.json
python3 -B independent.py shuffled-title-control.json
python3 -B mdl.py ALAJE-episodes-01-27.json > "$tmp/cert.json"
cmp title-metadata-certificate.json "$tmp/cert.json"
sh duet-score-q.sh run > "$tmp/spec.json"
cmp duet-score.json "$tmp/spec.json"
sh duet-score-q.sh quine > "$tmp/reprint.sh"
cmp duet-score-q.sh "$tmp/reprint.sh"
echo 'Source metadata, finite MDL and original score Quine verified offline.'

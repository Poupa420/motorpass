#!/bin/sh
# All Rev E stills, one render per lock hold, then annotate. usage: render_final.sh [view ...]
cd "$(dirname "$0")" || exit 1
S=${S:-/tmp/motorpass_rev_e}; raw="$S/raw_final"; mkdir -p "$raw" ../renders
[ $# -gt 0 ] || set -- report_hero report_exploded hero_b1 hero_e1 exploded front rear side top iso sensors tower install section maintenance docking
for v in "$@"; do
  rm -f "$raw/$v.json"
  flock -w 3000 "$S/heavy.lock" blender -b --factory-startup -P build_final.py -- --views "$v" --samples "${SAMPLES:-128}" --out "$raw" 2>&1 \
    | grep -E "^view|Error: |\.py\", line"
  ${PY:-python3} annotate.py "$raw" ../renders "$v"
done

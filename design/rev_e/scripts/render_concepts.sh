#!/bin/sh
# Final phase-1 stills, one render at a time under the shared heavy lock. usage: render_concepts.sh [A B C]
cd "$(dirname "$0")" || exit 1
S=${S:-/tmp/motorpass_rev_e}; mkdir -p "$S/final" ../concepts
for c in ${@:-A B C}; do
  for v in hero:176 front:176 e1:112; do
    flock -w 3000 "$S/heavy.lock" blender -b --factory-startup -P build.py -- "$c" --views "${v%:*}" --samples "${v#*:}" \
      --out "$S/final" --blend "../concepts/concept_$c.blend" 2>&1 | grep -E "^built|Error: |build.py\", line"
    # this Blender build has no denoiser: light non-local-means pass
    ffmpeg -loglevel error -y -i "$S/final/${c}_${v%:*}.png" -vf nlmeans=s=1.6:p=5:r=11 "../concepts/${c}_${v%:*}.png"
  done
done

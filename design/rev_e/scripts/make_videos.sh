#!/bin/sh
# Render (EEVEE) and encode the six Rev E design animations. usage: make_videos.sh [video ...]
cd "$(dirname "$0")" || exit 1
S=${S:-/tmp/motorpass_rev_e}; mkdir -p "$S" ../videos
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
[ $# -gt 0 ] || set -- b1_reveal e1_reveal exploded install water compare
for v in "$@"; do
  case $v in
    b1_reveal) t="MP-B1 base station" ;;
    e1_reveal) t="MP-E1 with water module (design provision)" ;;
    exploded)  t="MP-B1 exploded assembly" ;;
    install)   t="Motor installation" ;;
    water)     t="Water module docking and flow path (loaded pump test not done)" ;;
    compare)   t="MP-B1 and MP-E1 comparison" ;;
  esac
  rm -rf "$S/frames_$v"
  flock -w 3000 "$S/heavy.lock" blender -b --factory-startup -P animate.py -- "$v" --out "$S/frames_$v" 2>&1 | grep -E "^done|^Error|line [0-9]+, in (main|pose)"
  vf="drawbox=x=0:y=ih-44:w=iw:h=44:color=0x23272b@1:t=fill,drawtext=fontfile=$FONT:text='MotorPass Rev E  |  $t':fontcolor=white:fontsize=20:x=16:y=h-31,drawtext=fontfile=$FONT:text='design animation - not built':fontcolor=0xf2b705:fontsize=17:x=w-tw-16:y=h-29"
  [ "$v" = compare ] && vf="$vf,drawtext=fontfile=$FONT:text='MP-B1  base station':fontsize=30:fontcolor=white:box=1:boxcolor=0x23272b:boxborderw=12:x=40:y=36:enable='lt(t,4)',drawtext=fontfile=$FONT:text='MP-E1  = MP-B1 + removable water module':fontsize=30:fontcolor=white:box=1:boxcolor=0x23272b:boxborderw=12:x=40:y=36:enable='gte(t,5.5)'"
  ffmpeg -loglevel error -y -framerate 24 -i "$S/frames_$v/f%04d.png" -vf "$vf" -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -movflags +faststart "../videos/MotorPass_revE_$v.mp4"
  ls -l "../videos/MotorPass_revE_$v.mp4"
done

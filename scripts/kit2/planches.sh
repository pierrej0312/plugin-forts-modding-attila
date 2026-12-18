#!/bin/bash
# one sheet per model from the tiles rendered by wm_blend.py
WM=/root/w/wm/working_models
for d in $WM/crusader_*; do k=$(basename $d); [ -f /tmp/wm_r/$k.ok ] || { echo "PAS_OK $k"; continue; }
  L=""; for t in /tmp/wm_r/${k}__*.png; do [ -f "$t" ] || continue; n=$(basename $t .png); lab=${n#*__}; lab=${lab#*_}; convert $t -gravity SouthWest -fill white -undercolor '#000000b0' -pointsize 20 -annotate +6+6 " ${lab//_/ } " /tmp/wm_r/t_$n.jpg; L="$L /tmp/wm_r/t_$n.jpg"; done
  [ -z "$L" ] && { echo "SANS_TUILE $k"; continue; }
  montage $L -tile 2x -geometry +3+3 -background '#181818' -title "$k  - fichiers compiles relus, 15 dec. 2026, non teste en jeu" -fill white -pointsize 13 -quality 86 $d/captures/${k}_planche.jpg
done
ls $WM/*/captures/*_planche.jpg | wc -l

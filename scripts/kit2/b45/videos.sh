#!/bin/bash
# usage: bash videos.sh  (all five; out: video/<name>.mp4)
cd /root/w/geo/kit2/b45; P=/root/venv43/bin/python
run() { N=$1; rm -rf video/$N; $P video45.py -- $N video/$N $2 $3 $4 800 > video/$N.log 2>&1; ffmpeg -y -loglevel error -framerate 10 -i video/$N/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 23 video/destruction_$N.mp4 && echo "done $N $(ls video/$N | wc -l) images $(date +%T)"; }
run internal_angled_to_grid_joiner 15 24 66
run angled_joiner 20 22 44
run external_grid_to_angled_joiner 30 24 66
run internal_grid_to_angled_joiner 75 24 66
run external_angled_to_grid_joiner 60 24 66

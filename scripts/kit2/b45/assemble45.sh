#!/bin/bash
# 24 Dec 2026: lot of one 45 degree piece. The three intact files (pilot, refait_biais.sh + reorg_un.py) are already in working_models/<key>/compiles; this composes the
# broken states and the tech from the compiled kit straight and adds them (24 files), then runs the checks. usage: bash assemble45.sh <name>
N=$1; K=crusader_jerusalem_fort_$N; B=/root/w/geo/kit2/b45; O=$B/out/$N; W=/root/w/wm/working_models/$K/compiles; SRC=/root/w/geo/kit2/coins24/src/crusader_jerusalem_fort_straight; LOG=$B/out/assemble_$N.log
cd $B; rm -rf $O; echo "== $N $(date +%T)" > $LOG
python3 biais_etats.py $N $SRC >> $LOG 2>&1 || { echo "ECHEC etats" >> $LOG; exit 1; }
python3 tech_biais.py $N $SRC/crusader_jerusalem_fort_straight_tech.cs2.parsed $O/${K}_tech.cs2.parsed >> $LOG 2>&1 || { echo "ECHEC tech" >> $LOG; exit 1; }
for f in $O/${K}_*; do case $f in *.listes.json) ;; *) cp $f $W/ ;; esac; done
SANS_COLONNES=1 python3 plat45.py $N >> $LOG 2>&1; SANS_COLONNES=1 python3 plat45.py $N 0.6 | sed 's/^/tol 0.6 /' >> $LOG 2>&1
bash controle45.sh $N >> $LOG 2>&1
echo "OK $N $(ls $W | wc -l) files $(date +%T)" >> $LOG; tail -1 $LOG

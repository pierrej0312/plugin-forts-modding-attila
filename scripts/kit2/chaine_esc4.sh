#!/bin/bash
# 27 Dec 2026: destruction chain of one kit stair wall (after refait_esc4.sh): destr2 -> colonnes2 -> bouts2 -> assemble_murs. usage: bash chaine_esc4.sh <kit> [steps...]
KITN=$1; shift; cd /root/w/geo/kit2; export KIT=$KITN; K=$(python3 -c "import kit2_cfg as C;print(C.KEY)"); LOG=/tmp/chaine_$KITN.log
for s in ${@:-destr2 colonnes2 bouts2 assemble_murs}; do /root/venv43/bin/python $s.py $K > /tmp/chaine_${KITN}_$s.log 2>&1 && echo "$s ok $(date +%T)" >> $LOG || echo "ECHEC $s $(date +%T)" >> $LOG; rm -f *.blend1; done
echo "FIN $KITN $(date +%T)" >> $LOG

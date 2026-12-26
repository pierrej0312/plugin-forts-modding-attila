#!/bin/bash
# 24 Dec 2026: lot of one stepped bastion. Intact files and tech are already in lot_marche/<key> (refait_marche.sh, tech_marche.py); adds the damaged state, the falls and
# the end pieces from destr2/<key> (marche_destr.py), then LODs, texture names, -18 m foundations and the LOD fix on the new static models. usage: bash assemble_marche.sh marche_up|marche_down
KITN=$1; cd /root/w/geo/kit2; P=/root/venv43/bin/python; K=$(KIT=$KITN python3 -c "import kit2_cfg as C;print(C.KEY)"); L=/root/w/geo/kit2/lot_marche/$K; LOG=/tmp/assemble_$KITN.log; echo "== $KITN $(date +%T)" > $LOG
cp destr2/$K/${K}_piece0* $L/ || { echo "ECHEC copie" >> $LOG; exit 1; }
KIT=$KITN python3 tech_marche.py $L >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
for f in $L/*_destruct02.rigid_model_v2; do CORNICHE=1 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; done
python3 retarget_textures.py $L >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
for f in $L/*_destruct02.rigid_model_v2; do CREUSE=-18 $P fondations_rmv2.py -- $f $f 2>&1 | grep FOND | cut -c1-200 >> $LOG; $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX | cut -c1-300 >> $LOG; done
echo "OK $KITN $(ls $L | wc -l) files $(date +%T)" >> $LOG

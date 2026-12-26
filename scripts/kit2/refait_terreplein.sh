#!/bin/bash
# 18 Dec 2026: terre-plein straight wall, from the destruction chain to lot_terreplein (same steps as refait_mur.sh, then tech_terreplein.py and sol_terrain.py)
# usage: bash refait_terreplein.sh [nobuild]   (nobuild: skip cit_mur.py and the dirt bake; the dirt mask is the one already baked)
cd /root/w/geo/kit2; export KIT=terreplein FOND_PIED=0; P=/root/venv43/bin/python; K=jerusalem_fort_straight_terreplein; LOG=/tmp/tp_lot.log; : > $LOG; STAMP=/tmp/tp_stamp; touch $STAMP
for s in ${ETAPES:-export_s destr2 colonnes2 bouts2 assemble_murs}; do a=""; [ $s != export_s ] && a=$K; timeout 900 $P $s.py $a > /tmp/tp_$s.log 2>&1 || echo "ECHEC $s" >> $LOG; rm -f /root/w/geo/kit2/*.blend1; done
test -e /root/w/geo/kit2/lot_terreplein && mv /root/w/geo/kit2/lot_terreplein /root/w/geo/kit2/_old_lot_terreplein_$(date +%H%M%S)
mkdir -p /root/w/geo/kit2/lot_terreplein/tmp_tp/colonnes; T=/root/w/geo/kit2/lot_terreplein/tmp_tp
cp -r livraison_murs/$K $T/; cp -r livraison_murs/colonnes/jerusalem_fort_bridgingcolumn_terreplein_* $T/colonnes/; python3 post_lot.py $T >> $LOG 2>&1 || echo "ECHEC post_lot" >> $LOG
f=$T/$K/${K}_piece01_destruct01.rigid_model_v2; cp livraison_murs/$K/${K}_piece01_destruct01.rigid_model_v2 $f; RATIO3=0.45 CORNICHE=1 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG
mv $T/$K /root/w/geo/kit2/lot_terreplein/; mv $T/colonnes/* /root/w/geo/kit2/lot_terreplein/; mv $T /root/w/geo/kit2/lot_terreplein/_rapports
python3 tech_cit_mur.py /root/w/geo/kit2/lot_terreplein >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
python3 tech_terreplein.py /root/w/geo/kit2/lot_terreplein >> $LOG 2>&1 || echo "ECHEC tech_terreplein" >> $LOG
python3 retarget_textures.py /root/w/geo/kit2/lot_terreplein >> $LOG 2>&1
for f in $(find /root/w/geo/kit2/lot_terreplein -name "*.rigid_model_v2" -newer $STAMP); do $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done
$P sol_terrain.py $(find /root/w/geo/kit2/lot_terreplein -name "*.rigid_model_v2") >> $LOG 2>&1 || echo "ECHEC sol_terrain" >> $LOG
echo "OK terreplein $(date +%T)" >> $LOG

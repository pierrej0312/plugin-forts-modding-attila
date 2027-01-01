#!/bin/bash
STAMP_FIX=$(mktemp); touch $STAMP_FIX          # 18 Dec: fixlod_rmv2 sur tout modele ecrit par ce script
# 18 Dec 2026 (author, doc 32): porte de Damas cut at the faces of its towers (H = 28). Builder -> dirt -> export -> tech (+ leaves) -> lot_18dec -> LOD, foundations -18, chains.
cd /root/w/geo/kit2; P=/root/venv43/bin/python; B=/root/w/geo/gh2/gh2.blend; K=jerusalem_fort_gate_damascus; L=/root/w/geo/kit2/lot_18dec; LOG=/tmp/refait_damas.log
export KIT=gate_damascus
echo "== damas $(date +%T)" >> $LOG
$P gate_damascus2.py -- $B gate_damascus2.blend >> $LOG 2>&1 || { echo "ECHEC build" >> $LOG; exit 1; }; rm -f *.blend1
$P kit2_salissures.py -- gate_damascus2.blend gate_damascus2_sale.blend ${K}_reconstruction ${K}_dirtmask_v3.png > /tmp/damas_sal.log 2>&1 || echo "ECHEC sal" >> $LOG
$P chaine_sale.py -- /root/w/geo/kit2/gate_damascus2_sale.blend > /tmp/damas_ch.log 2>&1 || echo "ECHEC chaine" >> $LOG
$P export_tour.py > /tmp/damas_ex.log 2>&1 || echo "ECHEC export" >> $LOG
python3 tech_damascus3.py > /tmp/damas_tech.log 2>&1 || echo "ECHEC tech" >> $LOG
T=jeu_test_gate_damascus/$K; rm -rf $L/$K; mkdir -p $L/$K
cp $T/${K}_piece0[134]_destruct01.rigid_model_v2 $L/$K/; python3 tech_vantaux.py $T/${K}_tech.cs2.parsed $L/$K/${K}_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC vantaux" >> $LOG
for f in $L/$K/*.rigid_model_v2; do RATIO3=0.3 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; CREUSE=-18 $P fondations_rmv2.py -- $f $f 2>&1 | grep FOND >> $LOG; $P chaines_rmv2.py -- $f $f 2>&1 | grep CHAINES >> $LOG; done
python3 retarget_textures.py $L >> $LOG 2>&1
for f in $(find $L -name "*.rigid_model_v2" -newer $STAMP_FIX); do /root/venv43/bin/python /root/w/geo/kit2/fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP_FIX
echo "OK damas" >> $LOG

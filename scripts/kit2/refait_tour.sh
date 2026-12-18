#!/bin/bash
STAMP_FIX=$(mktemp); touch $STAMP_FIX          # 18 Dec: fixlod_rmv2 sur tout modele ecrit par ce script
# 18 Dec 2026: rebuild of one citadel building that has no destruction state (towers, blocks, m3b...), from its builder to working_models.
# usage: bash refait_tour.sh <short key> <KIT> <builder.py> <blend stem> <tag> [RATIO3]      (FOND_PIED defaults to 0: foundations unwrapped by slices, doc 32)
k=$1; KITN=$2; SCR=$3; S=$4; TAG=$5; R3=${6:-0.4}
cd /root/w/geo/kit2; P=/root/venv43/bin/python; B=/root/w/geo/gh2/gh2.blend; K=jerusalem_citadel_fort_$k; L=/root/w/geo/kit2/lot_$TAG; LOG=/tmp/refait_$k.log
echo "== $k $(date +%T)" > $LOG
FOND_PIED=${FOND_PIED:-0} KIT=$KITN $P $SCR -- $B $S.blend >> $LOG 2>&1 || { echo "ECHEC build" >> $LOG; exit 1; }; rm -f *.blend1
FOND_PIED=${FOND_PIED:-0} sh /tmp/jonc2/un.sh $k $KITN $S; cat /tmp/jonc2/${k}_sal.log | tail -2 >> $LOG
FOND_PIED=${FOND_PIED:-0} KIT=$KITN $P export_tour.py >> $LOG 2>&1 || { echo "ECHEC export" >> $LOG; exit 1; }
rm -rf $L/$K; mkdir -p $L/$K; cp jeu_test_$K/$K/${K}_piece0*_destruct01.rigid_model_v2 $L/$K/
python3 tech_cit_$k.py $L/$K >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
for f in $L/$K/*.rigid_model_v2; do RATIO3=$R3 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; done
python3 retarget_textures.py $L >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
for f in $(find $L -name "*.rigid_model_v2" -newer $STAMP_FIX); do /root/venv43/bin/python /root/w/geo/kit2/fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP_FIX
echo "OK $k" >> $LOG

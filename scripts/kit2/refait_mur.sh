#!/bin/bash
STAMP_FIX=$(mktemp); touch $STAMP_FIX          # 18 Dec: fixlod_rmv2 sur tout modele ecrit par ce script
# 18 Dec 2026: rebuild of one destructible citadel wall (m4, m7...) from cit_mur.py to a lot folder, same steps as sal20 / m7fix (doc 32).
# usage: bash refait_mur.sh <short key> <blend stem> <tag> [RATIO3 of piece01]
k=$1; S=$2; TAG=$3; R3=${4:-0.45}; KITN=citadel_$k
cd /root/w/geo/kit2; P=/root/venv43/bin/python; B=/root/w/geo/gh2/gh2.blend; K=jerusalem_citadel_fort_$k; L=/root/w/geo/kit2/lot_$TAG; LOG=/tmp/refait_$k.log
export KIT=$KITN FOND_PIED=${FOND_PIED:-0}
echo "== $k $(date +%T) ${REPRISE:+reprise}" >> $LOG
if [ -z "$REPRISE" ]; then
$P cit_mur.py -- $B $S.blend >> $LOG 2>&1 || { echo "ECHEC build" >> $LOG; exit 1; }; rm -f *.blend1
sh /tmp/jonc2/un.sh $k $KITN $S; tail -2 /tmp/jonc2/${k}_sal.log >> $LOG
fi
for s in ${ETAPES:-export_s destr2 colonnes2 bouts2 assemble_murs}; do a=""; [ $s != export_s ] && a=$K; $P $s.py $a >> /tmp/refait_${k}_$s.log 2>&1 || echo "ECHEC $s" >> $LOG; rm -f *.blend1; done
T=$L/tmp_$k; rm -rf $T; mkdir -p $T/colonnes; cp -r livraison_murs/$K $T/; F=$(python3 -c "import kit2_cfg as C; f,s=C.fam_suf('$K'); print(f+'_bridgingcolumn'+s)")
cp -r livraison_murs/colonnes/${F}_* $T/colonnes/; python3 post_lot.py $T >> $LOG 2>&1 || echo "ECHEC post_lot" >> $LOG
f=$T/$K/${K}_piece01_destruct01.rigid_model_v2; cp livraison_murs/$K/${K}_piece01_destruct01.rigid_model_v2 $f; RATIO3=$R3 CORNICHE=1 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG
mkdir -p $L; for d in $T/$K $T/colonnes/*; do rm -rf $L/$(basename $d); mv $d $L/; done; rm -rf $T
python3 tech_cit_mur.py $L >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
python3 retarget_textures.py $L >> $LOG 2>&1
for f in $(find $L -name "*.rigid_model_v2" -newer $STAMP_FIX); do /root/venv43/bin/python /root/w/geo/kit2/fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP_FIX
echo "OK $k" >> $LOG

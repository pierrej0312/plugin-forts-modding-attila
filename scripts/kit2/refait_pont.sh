#!/bin/bash
# 21 Dec 2026: one kit bridge from its builder to lot_ponts (same steps as refait_tour.sh, with the dirt bake of /tmp/e1.sh: no neighbour).
# usage: bash refait_pont.sh <KIT: pont | pont_r12 | pont_r15> [nobuild]
KITN=$1; cd /root/w/geo/kit2; P=/root/venv43/bin/python; B=/root/w/geo/gh2/gh2.blend; S=${KITN}2; L=/root/w/geo/kit2/lot_ponts; LOG=/tmp/refait_$KITN.log
K=$(KIT=$KITN python3 -c "import kit2_cfg as C;print(C.KEY)"); STAMP=$(mktemp); touch $STAMP; echo "== $KITN $K $(date +%T)" > $LOG
if [ "$2" != nobuild ]; then
KIT=$KITN $P kit_pont.py -- $B $S.blend >> $LOG 2>&1 || { echo "ECHEC build" >> $LOG; exit 1; }; rm -f *.blend1
KIT=$KITN $P kit2_salissures.py -- $S.blend ${S}_sale.blend ${K}_reconstruction ${K}_dirtmask.png > /tmp/${KITN}_sal.log 2>&1 || { echo "ECHEC salissures" >> $LOG; exit 1; }
KIT=$KITN $P chaine_sale.py -- ${S}_sale.blend > /tmp/${KITN}_ch.log 2>&1
fi
KIT=$KITN $P export_tour.py >> $LOG 2>&1 || { echo "ECHEC export" >> $LOG; exit 1; }
rm -rf $L/$K; mkdir -p $L/$K; cp jeu_test_${K#jerusalem_fort_}/$K/${K}_piece0*_destruct01.rigid_model_v2 $L/$K/
python3 tech_pont.py $KITN $L/$K >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
for f in $L/$K/*.rigid_model_v2; do RATIO3=0.5 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; done
python3 retarget_textures.py $L/$K >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
for f in $(find $L/$K -name "*.rigid_model_v2" -newer $STAMP); do $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP
echo "OK $KITN $(date +%T)" >> $LOG

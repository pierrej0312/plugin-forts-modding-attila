#!/bin/bash
# 24 Dec 2026: the two stepped bastions, from kit_essai_esc.py to lot_essai_esc4 (same steps as refait_coude.sh, plus the -18 m foundations). usage: bash refait_marche.sh marche_up|marche_down [nobuild]
KITN=$1; cd /root/w/geo/kit2; P=/root/venv43/bin/python; B=/root/w/geo/gh2/gh2.blend; S=${KITN}2; L=/root/w/geo/kit2/lot_essai_esc4; LOG=/tmp/refait_$KITN.log
K=$(KIT=$KITN python3 -c "import kit2_cfg as C;print(C.KEY)"); COLL=$(KIT=$KITN python3 -c "import kit2_cfg as C;print(C.COLL)"); STAMP=$(mktemp); touch $STAMP; echo "== $KITN $K $(date +%T)" > $LOG
if [ "$2" != nobuild ]; then
KIT=$KITN $P kit_essai_esc.py -- $B $S.blend >> $LOG 2>&1 || { echo "ECHEC build" >> $LOG; exit 1; }; rm -f *.blend1
KIT=$KITN $P kit2_salissures.py -- $S.blend ${S}_sale.blend $COLL ${K}_dirtmask.png > /tmp/${KITN}_sal.log 2>&1 || { echo "ECHEC salissures" >> $LOG; exit 1; }
KIT=$KITN $P chaine_sale.py -- ${S}_sale.blend > /tmp/${KITN}_ch.log 2>&1 || echo "ECHEC chaine_sale" >> $LOG
fi
KIT=$KITN $P export_tour.py >> $LOG 2>&1 || { echo "ECHEC export" >> $LOG; exit 1; }
rm -rf $L/$K; mkdir -p $L/$K; cp jeu_test_${K#jerusalem_fort_}/$K/${K}_piece0*_destruct01.rigid_model_v2 $L/$K/
for f in $L/$K/*.rigid_model_v2; do RATIO3=0.5 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; done
python3 retarget_textures.py $L/$K >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
for f in $L/$K/*.rigid_model_v2; do CREUSE=-18 $P fondations_rmv2.py -- $f $f 2>&1 | grep -i -E "creuse|faces|FOND" | tail -2 >> $LOG; done
for f in $L/$K/*.rigid_model_v2; do $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP
echo "OK $KITN $(date +%T)" >> $LOG

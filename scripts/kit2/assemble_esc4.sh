#!/bin/bash
# 27 Dec 2026: final lot of one kit stair wall with the 4 m stair: lot_esc4/<key> (24 files) + its two bridging columns (7 files each).
# Before: refait_esc4.sh <kit> (intact models in lot_esc4/<key>) and chaine_esc4.sh <kit> (livraison_murs/<key>, livraison_murs/colonnes/*). usage: bash assemble_esc4.sh <kit>
KITN=$1; cd /root/w/geo/kit2; P=/root/venv43/bin/python; export KIT=$KITN; K=$(python3 -c "import kit2_cfg as C;print(C.KEY)"); F=$(python3 -c "import kit2_cfg as C; f,s=C.fam_suf(C.KEY); print(f+'_bridgingcolumn'+s)")
L=/root/w/geo/kit2/lot_esc4; LOG=/tmp/assemble_$KITN.log; T=$L/tmp_$KITN; echo "== $KITN $(date +%T)" > $LOG
[ -d $L/intact_$K ] || cp -r $L/$K $L/intact_$K          # the three intact models as refait_esc4.sh left them
rm -rf $T; mkdir -p $T/colonnes; cp -r livraison_murs/$K $T/; cp -r livraison_murs/colonnes/${F}_left livraison_murs/colonnes/${F}_right $T/colonnes/
python3 post_lot.py $T >> $LOG 2>&1 || echo "ECHEC post_lot" >> $LOG
cp $L/intact_$K/*_destruct01.rigid_model_v2 $T/$K/
python3 retarget_textures.py $T >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
for f in $T/$K/${K}_piece01_destruct02.rigid_model_v2 $T/$K/${K}_piece01_destruct03.rigid_model_v2 $T/colonnes/*/*_destruct0[12].rigid_model_v2; do
  CREUSE=-18 $P fondations_rmv2.py -- $f $f 2>&1 | grep FOND | cut -c1-220 >> $LOG; $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX | cut -c1-260 >> $LOG; done
for f in $T/$K/${K}_piece0[23]_destruct02.rigid_model_v2; do $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX | cut -c1-260 >> $LOG; done
python3 tech_esc4.py $T/$K $T/$K/${K}_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
if python3 -c "import kit2_cfg as C,sys; sys.exit(0 if C.CFG['esc4']=='pierre' else 1)"; then python3 col_esc4.py $T/colonnes/${F}_left/${F}_left_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC col" >> $LOG; fi
rm -f $T/$K/*_rapport.json; mkdir -p $L/rapports; mv $T/$K/*rapport* $L/rapports/ 2>/dev/null
for d in $T/$K $T/colonnes/*; do rm -rf $L/$(basename $d); mv $d $L/; done; rm -rf $T
echo "OK $KITN wall $(ls $L/$K | wc -l) files, columns $(ls $L/${F}_left | wc -l) + $(ls $L/${F}_right | wc -l) $(date +%T)" >> $LOG

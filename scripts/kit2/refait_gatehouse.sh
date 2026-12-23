#!/bin/bash
STAMP_FIX=$(mktemp); touch $STAMP_FIX          # 18 Dec: fixlod_rmv2 sur tout modele ecrit par ce script
# 18 Dec 2026 (author, doc 32): gatehouse = tower alone on a module of 20 m (GH_HALF = 10). Older chain geo/gh2, then kit tools.
P=/root/venv43/bin/python; G=/root/w/geo/gh2; W=/root/w/geo/kit2; K=jerusalem_fort_gatehouse; L=$W/lot_18dec; LOG=/tmp/refait_gatehouse.log; export GH_HALF=10.0
echo "== gatehouse $(date +%T)" >> $LOG
cd $G
if [ -z "$REPRISE" ]; then $P gh2_main.py -- $G/gh2.blend $G/gh3.blend > /tmp/gh_main.log 2>&1 || { echo "ECHEC gh2_main" >> $LOG; exit 1; }; $P /root/w/geo/kit2/fix_gh3_reconstruction.py -- $G/gh3.blend >> $LOG 2>&1; fi          # gh2.blend already holds the old D_reconstruction: the new one is renamed
$P gh2_salissures.py -- $G/gh3.blend $G/gh3_sale.blend > /tmp/gh_sal.log 2>&1 || echo "ECHEC gh2_sal" >> $LOG
$P gh2_porte.py -- $G/gh3_sale.blend $G/gh3_porte.blend > /tmp/gh_porte.log 2>&1 || echo "ECHEC gh2_porte" >> $LOG
cd $W && $P gatehouse_bouts2.py -- $G/gh2.blend $W/gatehouse_bouts.blend > /tmp/gh_bouts.log 2>&1 || echo "ECHEC bouts" >> $LOG
$P gatehouse_kit.py -- $G/gh3_porte.blend $W/gatehouse2.blend $W/gatehouse_bouts.blend > /tmp/gh_kit.log 2>&1 || echo "ECHEC kit" >> $LOG
export KIT=gatehouse
$P kit2_salissures.py -- gatehouse2.blend gatehouse2_sale.blend ${K}_reconstruction ${K}_dirtmask_v3.png > /tmp/gh_sal2.log 2>&1 || echo "ECHEC sal2" >> $LOG
$P chaine_sale.py -- $W/gatehouse2_sale.blend > /tmp/gh_ch.log 2>&1
$P miroir_echarpes.py -- $W/gatehouse2_sale.blend > /tmp/gh_ech.log 2>&1 || echo "ECHEC echarpes" >> $LOG
$P export_tour.py > /tmp/gh_ex.log 2>&1 || echo "ECHEC export" >> $LOG
python3 tech_gatehouse3.py > /tmp/gh_tech.log 2>&1 || echo "ECHEC tech" >> $LOG
T=jeu_test_gatehouse/$K; rm -rf $L/$K; mkdir -p $L/$K
cp $T/${K}_piece0[134]_destruct01.rigid_model_v2 $L/$K/; python3 tech_vantaux.py $T/${K}_tech.cs2.parsed $L/$K/${K}_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC vantaux" >> $LOG
python3 gatehouse_jonction_bouts.py $L/$K/${K}_tech.cs2.parsed $L/$K/${K}_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC jonction" >> $LOG   # 20 dec : bords des bouts = ceux du straight
for f in $L/$K/*.rigid_model_v2; do RATIO3=0.3 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; CREUSE=-18 $P fondations_rmv2.py -- $f $f 2>&1 | grep FOND >> $LOG; $P chaines_rmv2.py -- $f $f 2>&1 | grep CHAINES >> $LOG; done
python3 retarget_textures.py $L >> $LOG 2>&1
for f in $(find $L -name "*.rigid_model_v2" -newer $STAMP_FIX); do /root/venv43/bin/python /root/w/geo/kit2/fixlod_rmv2.py -- $f $f 2>&1 | grep FIX >> $LOG; done; rm -f $STAMP_FIX
echo "OK gatehouse" >> $LOG

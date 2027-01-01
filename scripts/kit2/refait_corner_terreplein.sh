#!/bin/bash
# 20 Dec 2026: terre-plein salient corner, all states: build -> dirt -> chain dirt -> export -> LODs -> chain clipping -> textures -> fixlod -> ground -> tech -> working_models (+ mask), container side only.
# usage: bash refait_corner_terreplein.sh
cd /root/w/geo/kit2; export KIT=terreplein_corner FOND_PIED=0; P=/root/venv43/bin/python; K=jerusalem_fort_external_corner_terreplein; L=/root/w/geo/kit2/lot_corner_tp; LOG=/tmp/cr/refait.log; : > $LOG
timeout 900 $P kit_biais_terre.py -- /root/w/geo/gh2/gh2.blend terreplein_corner2.blend > /tmp/cr/build.log 2>&1 || echo "ECHEC build" >> $LOG; rm -f *.blend1
SAL_TALUS=14.75 timeout 1700 $P kit2_salissures.py -- terreplein_corner2.blend terreplein_corner2_sale.blend ${K}_reconstruction ${K}_dirtmask.png > /tmp/cr/sal.log 2>&1 || echo "ECHEC sal" >> $LOG; grep "masque :" /tmp/cr/sal.log >> $LOG
timeout 600 $P chaine_sale.py -- terreplein_corner2_sale.blend 2>&1 | grep chaines >> $LOG
timeout 900 $P export_tour.py > /tmp/cr/ex.log 2>&1 || echo "ECHEC export" >> $LOG
rm -rf $L; mkdir -p $L/$K; cp jeu_test_external_corner_terreplein/$K/${K}_piece0*_destruct01.rigid_model_v2 $L/$K/
for f in $L/$K/*.rigid_model_v2; do R=0.4; case $f in *piece01*) R=0.45;; esac; RATIO3=$R CORNICHE=1 timeout 600 $P lods_rmv2.py -- $f $f 2>&1 | grep LODS >> $LOG; done
python3 retarget_textures.py $L >> $LOG 2>&1 || echo "ECHEC retarget" >> $LOG
f=$L/$K/${K}_piece01_destruct01.rigid_model_v2; timeout 600 $P chaines_rmv2.py -- $f $f 2>&1 | grep CHAINES >> $LOG
for f in $L/$K/*.rigid_model_v2; do timeout 600 $P fixlod_rmv2.py -- $f $f 2>&1 | grep FIX | cut -c1-160 >> $LOG; done
SOL_COIN_X=-20 $P sol_terrain.py $L/$K/*.rigid_model_v2 >> $LOG 2>&1 || echo "ECHEC sol" >> $LOG
S=crusader_jerusalem_fort_straight_terreplein; python3 tech_corner_terreplein.py /root/w/wm/working_models/$S/compiles/${S}_tech.cs2.parsed $L/$K/${K}_tech.cs2.parsed >> $LOG 2>&1 || echo "ECHEC tech" >> $LOG
mkdir -p /root/w/wm/working_models/crusader_$K/compiles; (cd /root/w/wm && python3 reorg_un.py $L/$K corner_tp_$(date +%H%M) >> $LOG 2>&1)
# 20 Dec, 02 h: damaged and destroyed states composed from the straight (coin_tp_etats.py), except the corner's own intact end pieces
E=$L/etats; rm -rf $E; mkdir -p $E; python3 coin_tp_etats.py /root/w/wm/working_models/crusader_jerusalem_fort_straight_terreplein/compiles $E >> $LOG 2>&1 || echo "ECHEC etats" >> $LOG
for f in $E/*; do case $f in *piece02_destruct01.rigid_model_v2|*piece03_destruct01.rigid_model_v2) continue;; esac; cp $f /root/w/wm/working_models/crusader_$K/compiles/; done
N=crusader_${K}_dirtmask; D=/root/w/wm/working_models/Textures/a_traiter/dirtmasks; python3 /tmp/mp/mk_mask.py ${K}_dirtmask.png /tmp/cr/$N.png $D/$N.tga && convert /tmp/cr/$N.png -define dds:compression=dxt5 -define dds:mipmaps=11 $D/$N.dds
echo "FINI $(date +%T)" >> $LOG

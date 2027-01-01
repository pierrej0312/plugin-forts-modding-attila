# full chain of a straight citadel wall built by cit_mur.py: usage sh murcit.sh <short key> <half>
cd /root/w/geo/kit2; P=/root/venv43/bin/python; k=$1; export KIT=citadel_$k; K=jerusalem_citadel_fort_$k
$P cit_mur.py -- /root/w/geo/gh2/gh2.blend citadel_${k}2.blend > /tmp/${k}_b.log 2>&1
$P kit2_salissures.py -- citadel_${k}2.blend citadel_${k}2_sale.blend ${K}_reconstruction ${K}_dirtmask.png > /tmp/${k}_sal.log 2>&1
$P chaine_sale.py -- citadel_${k}2_sale.blend > /tmp/${k}_ch.log 2>&1
$P export_s.py > /tmp/${k}_ex.log 2>&1
sh /tmp/mur1.sh $k
$P assemble_murs.py $K > /tmp/${k}_as.log 2>&1
sh /tmp/pl_mur.sh $k $K jerusalem_citadel_fort_bridgingcolumn_$k $2 citadel_${k}2_sale.blend mur
sh /tmp/pl_mur.sh ${k}_v $K jerusalem_citadel_fort_bridgingcolumn_$k $2 citadel_${k}2_sale.blend ville
sh /tmp/ctl.sh $k; mv /tmp/ctl_${k}_2.log /tmp/ctl_${k}_2_sans_colonnes.log; sh /tmp/ctl2.sh $k $2
touch /tmp/murcit_$k.done

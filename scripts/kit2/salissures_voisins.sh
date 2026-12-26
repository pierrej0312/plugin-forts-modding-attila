# usage: sh un.sh <short key> <KIT> <blend stem>      dirt of one building baked with its neighbours; models untouched if the dirt UVs do not change
cd /root/w/geo/kit2; P=/root/venv43/bin/python; k=$1; KITN=$2; S=$3; K=jerusalem_citadel_fort_$k
python3 - <<PY
import json
d=json.load(open('/tmp/jonc2/voisins_par_batiment.json')); json.dump({'$KITN': d['$k']}, open('/tmp/jonc2/v_$k.json','w'))
PY
mkdir -p /tmp/jonc2/avant; cp ${S}_sale.blend /tmp/jonc2/avant/; cp ${K}_dirtmask.png /tmp/jonc2/avant/ 2>/dev/null
VOISINS=/tmp/jonc2/v_$k.json KIT=$KITN $P kit2_salissures.py -- ${S}.blend ${S}_sale.blend ${K}_reconstruction ${K}_dirtmask.png > /tmp/jonc2/${k}_sal.log 2>&1
KIT=$KITN $P chaine_sale.py -- ${S}_sale.blend > /tmp/jonc2/${k}_ch.log 2>&1
$P /tmp/jonc2/cmp_uv.py -- /tmp/jonc2/avant/${S}_sale.blend ${S}_sale.blend > /tmp/jonc2/${k}_cmp.log 2>&1
touch /tmp/jonc2/$k.ok

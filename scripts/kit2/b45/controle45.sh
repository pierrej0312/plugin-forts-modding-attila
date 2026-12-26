#!/bin/bash
# falls of a composed 45 degree piece: start against the state before, end against the state after (cmp45.py). usage: bash controle45.sh <name>
N=$1; K=crusader_jerusalem_fort_$N; O=/root/w/geo/kit2/b45/out/$N/${K}_; W=${LOT:-/root/w/wm/working_models/$K/compiles}/${K}_; cd /root/w/geo/kit2/b45
COLS=$(python3 - <<P
import sys; sys.path.insert(0,'/root/w/geo/kit2/b45'); import biais_cfg as C
G=C.setup('$N'); o=[]
for k in 'AB':
    g=G[k]; sd='left' if g['fe']>0 else 'right'
    o.append('/root/w/geo/kit2/coins24/src/crusader_jerusalem_fort_bridgingcolumn_%s/crusader_jerusalem_fort_bridgingcolumn_%s_piece01_destruct01.rigid_model_v2@%s,%s,%s'%(sd,sd,g['deg']+(180 if g['fe']>0 else 0),g['E'][0],g['E'][1]))
print(' '.join(o))
P
)
echo "fall 1 start / intact  : $(python3 cmp45.py 0 ${O}piece01_destruct01_anim.rigid_model_v2 -- ${W}piece01_destruct01.rigid_model_v2 | cut -d'|' -f2-)"
echo "fall 1 end / damaged   : $(python3 cmp45.py -1 ${O}piece01_destruct01_anim.rigid_model_v2 -- ${O}piece01_destruct02.rigid_model_v2 | cut -d'|' -f2-)"
echo "fall 2 start / damaged : $(python3 cmp45.py 0 ${O}piece01_destruct02_anim.rigid_model_v2 -- ${O}piece01_destruct02.rigid_model_v2 | cut -d'|' -f2-)"
echo "fall 2 end / destroyed + columns : $(python3 cmp45.py -1 ${O}piece01_destruct02_anim.rigid_model_v2 -- ${O}piece01_destruct03.rigid_model_v2 $COLS | cut -d'|' -f2-)"
for p in piece02 piece03; do
echo "$p fall start / intact : $(python3 cmp45.py 0 ${O}${p}_destruct01_anim.rigid_model_v2 -- ${W}${p}_destruct01.rigid_model_v2 | cut -d'|' -f2-)"
echo "$p fall end / broken   : $(python3 cmp45.py -1 ${O}${p}_destruct01_anim.rigid_model_v2 -- ${O}${p}_destruct02.rigid_model_v2 | cut -d'|' -f2-)"
done

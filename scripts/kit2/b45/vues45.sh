#!/bin/bash
# clay views of the three states of a 45 degree piece (pilot intact; composed damaged and destroyed). usage: bash vues45.sh <name> <cx game> <cz game> <azimuth of the outside, Blender degrees> <distance>
N=$1; CX=$(python3 -c "print(-($2))"); CY=$(python3 -c "print(-($3))"); AZ=$4; D=$5; AZ2=$(python3 -c "print(($4+180)%360)"); AZ3=$(python3 -c "print(($4+65)%360)")
K=crusader_jerusalem_fort_$N; O=/root/w/geo/kit2/b45/out/$N; W=/root/w/wm/working_models/$K/compiles; V=/root/w/geo/kit2/b45/vues; P=/root/venv43/bin/python; R=/root/w/geo/kit2/marche24/vue_rmv2.py
VW="[($AZ,24,$D,7,$CX,$CY),($AZ2,28,$D,7,$CX,$CY),($AZ3,55,$D,7,$CX,$CY)]"
$P $R -- $V/${N}_1 "$VW" $W/${K}_piece01_destruct01.rigid_model_v2 $W/${K}_piece02_destruct01.rigid_model_v2 $W/${K}_piece03_destruct01.rigid_model_v2 > /dev/null 2>&1
$P $R -- $V/${N}_2 "$VW" $O/${K}_piece01_destruct02.rigid_model_v2 $W/${K}_piece02_destruct01.rigid_model_v2 $W/${K}_piece03_destruct01.rigid_model_v2 > /dev/null 2>&1
$P $R -- $V/${N}_3 "$VW" $O/${K}_piece01_destruct03.rigid_model_v2 $O/${K}_piece02_destruct02.rigid_model_v2 $O/${K}_piece03_destruct02.rigid_model_v2 $EXTRA > /dev/null 2>&1
python3 - <<P2
from PIL import Image
S=Image.new('RGB',(3*600,3*427),(255,255,255))
for r in range(3):
    for c in range(3):
        try: S.paste(Image.open('$V/${N}_%d_%d.png'%(r+1,c)).convert('RGB').resize((600,427)),(c*600,r*427))
        except Exception as e: print(e)
S.save('$V/${N}_planche.jpg',quality=86)
P2
echo done $N

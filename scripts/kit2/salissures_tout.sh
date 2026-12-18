# dirt level-matching of the whole citadel. Fresh bakes (masks in kit2/ that are not the last matched output) are first copied to masques_cuits/ (the raw bakes),
# then sampled, matched and written back to kit2/ and into the *_sale.blend files.
cd /root/w/geo/kit2; P=/root/venv43/bin/python; S=/tmp/sal0
ALL="bastion e1 e2 m1 m10 m10b m12 m3a m3b m4 m6a m6b m6c m7 massif p1 p2 t1 t2 t3 t4_minaret t6 coin_m7_sud coin_m7_nord"
for k in $ALL; do f=jerusalem_citadel_fort_${k}_dirtmask.png; m=$(md5sum $f | cut -c1-32)
  if [ "$m" != "$(cat masques_cuits/$k.raccord.md5 2>/dev/null)" ]; then cp $f masques_cuits/$f; rm -f $S/tex_$k.npz; echo "cuisson fraiche $k"; fi; done > $S/tout.log
rm -f $S/pts_*.npz
MASKDIR=/root/w/geo/kit2/masques_cuits $P $S/echant.py > $S/echant.log 2>&1
R=1.0 python3 $S/compare.py > $S/compare_avant.txt 2>&1; R=0.5 python3 $S/compare.py | head -1 > $S/compare_avant_05.txt
MASKDIR=/root/w/geo/kit2/masques_cuits python3 $S/raccord.py > $S/raccord.log 2>&1 || { echo "ECHEC raccord" >> $S/tout.log; exit 1; }
MASKDIR=$S/new SUF=@n $P $S/echant.py > $S/echant_n.log 2>&1
R=1.0 SUF=@n python3 $S/compare.py > $S/compare_apres.txt 2>&1; R=0.5 SUF=@n python3 $S/compare.py | head -1 > $S/compare_apres_05.txt
for k in $ALL; do f=jerusalem_citadel_fort_${k}_dirtmask.png; cp $S/new/$f $f; md5sum $f | cut -c1-32 > masques_cuits/$k.raccord.md5; done
$P $S/repack.py -- /root/w/geo/kit2 bastion e1 e2 m1 m10 m10b m12 m3a m3b m4 m6a m6b m6c m7 massif t1 t2 t3 t4_minaret t6 coin_m7_sud coin_m7_nord > $S/repack.log 2>&1
touch $S/tout.done

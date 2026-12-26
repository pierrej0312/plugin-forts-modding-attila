# turn 1231, cloud workspace, second run (cd /root/w/wm && python3 - <<'E' ... E). Half-length bridge tech: platforms, lines and no-go removed (relief recipe), collision kept.
# The tech had been produced just before by: (cd /root/w/geo/kit2; bash refait_pont.sh pont_demi) then
#   cd /root/w/wm; mkdir -p working_models/crusader_jerusalem_fort_bridge_stone_half/compiles && python3 reorg_un.py /root/w/geo/kit2/lot_ponts/jerusalem_fort_bridge_stone_half pont_demi
# After this block, same command:
#   K=crusader_jerusalem_fort_bridge_stone_half; M=/tmp/masks_demi; cd $M && convert jerusalem_fort_bridge_stone_half_dirtmask.png -define dds:compression=dxt5 -define dds:mipmaps=11 ${K}_dirtmask.dds && convert jerusalem_fort_bridge_stone_half_dirtmask.png ${K}_dirtmask.tga && ls -la $M && identify ${K}_dirtmask.dds | head -2; rm -f /root/w/wm/working_models/$K/*.blend1; mkdir -p /mnt/user-data/outputs/pont_demi && cp /root/w/wm/working_models/$K/compiles/* /root/w/wm/working_models/$K/$K.blend $M/${K}_dirtmask.dds $M/${K}_dirtmask.tga /mnt/user-data/outputs/pont_demi/ && ls -la /mnt/user-data/outputs/pont_demi
import sys; sys.path.insert(0,'/root/w'); import cs2rw
k='crusader_jerusalem_fort_bridge_stone_half'; p='/root/w/wm/working_models/%s/compiles/%s_tech.cs2.parsed'%(k,k); t=cs2rw.read(open(p,'rb').read()); d=t['pieces'][0]['destructs'][0]
d['platforms']['polys']=[]; d['lines']=[]; d['nogo']=[]; open(p,'wb').write(cs2rw.write(t)); r=cs2rw.read(open(p,'rb').read())['pieces'][0]['destructs'][0]
print('tech recette relief: plateformes',len(r['platforms']['polys']),'lignes',len(r['lines']),'nogo',len(r['nogo']),'collision',len(r['collision']['verts']))

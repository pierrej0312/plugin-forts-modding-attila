# Turn 1243 - cloud workspace, one-off correction of the tech files of the two new half ramps
# (run inside: cd /root/w/wm && for s in 12 15; do K=crusader_jerusalem_fort_bridge_stone_half_ramp_$s; O=jerusalem_fort_bridge_stone_half_ramp_$s;
#   mkdir -p working_models/$K/compiles; python3 reorg_un.py /root/w/geo/kit2/lot_ponts/$O pont_demi_r$s 2>&1 | tail -1 | cut -c1-200; python3 - $K <<'E' ... E ; ... done)
# The resulting files were then copied to /mnt/user-data/outputs/$K/ and committed to the PC (working_models/<K>/compiles and final_mod/RigidModels/Buildings/<K>/).
# Original inline code (argument: the key K), verbatim:
import sys; sys.path.insert(0,'/root/w'); import cs2rw
k=sys.argv[1]; p='/root/w/wm/working_models/%s/compiles/%s_tech.cs2.parsed'%(k,k); t=cs2rw.read(open(p,'rb').read()); d=t['pieces'][0]['destructs'][0]
print('pieds',[round(v[1],3) for v in d['platforms']['polys'][0]['verts']])
d['platforms']['polys']=[]; d['lines']=[]; d['nogo']=[]; open(p,'wb').write(cs2rw.write(t))

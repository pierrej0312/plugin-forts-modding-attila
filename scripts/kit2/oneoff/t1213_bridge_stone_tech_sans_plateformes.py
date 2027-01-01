# turn 1213, run on the PC, same device_bash command as 0010, right after it. Shell lines before this block:
#   # tech : recette vanilla (ni plateforme, ni contour, ni zone interdite)
#   B="$W/_to_delete/rangement_2026-12-15/remplaces_22dec_pont_plat_relief"; mkdir -p "$B"; T="$W/final_mod/RigidModels/Buildings/$key/${key}_tech.cs2.parsed"; cp "$T" "$B/"
#   python3 - <<'E'   (the block below)
# Flat bridge tech: every platform, every line (hard outline...) and every no-go ring removed; collision kept.
import os,sys; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); k='crusader_jerusalem_fort_bridge_stone'
p=W+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k); t=cs2rw.read(open(p,'rb').read())
d=t['pieces'][0]['destructs'][0]; print('avant',len(d['platforms']['polys']),len(d['lines']),len(d['nogo']))
d['platforms']['polys']=[]; d['lines']=[]; d['nogo']=[]
b=cs2rw.write(t); open(p,'wb').write(b); open(W+'%s/compiles/%s_tech.cs2.parsed'%(k,k),'wb').write(b)
r=cs2rw.read(b)['pieces'][0]['destructs'][0]; print('apres',len(r['platforms']['polys']),len(r['lines']),len(r['nogo']),'collision',len(r['collision']['verts']))

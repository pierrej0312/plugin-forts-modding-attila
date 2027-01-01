# turn 1227, run on the PC inside one device_bash command. Shell lines before this block, same command:
#   cd "$HOME"; W="$HOME/mnt/attila modding/working_models"; k=crusader_jerusalem_fort_citadelle_massif; ls -d "$W"/$k "$W"/citadelle/*massif* 2>/dev/null; find "$W" -name "${k}_tech.cs2.parsed" -not -path "*_to_delete*" | head; B="$W/_to_delete/rangement_2026-12-15/remplaces_22dec_massif_ground_ad"; mkdir -p "$B"; cp "$W/final_mod/RigidModels/Buildings/$k/${k}_tech.cs2.parsed" "$B/"
#   python3 - <<'E'   (the block below)
# Citadel massif tech: every type-26 line (ground_ad) removed in every piece and state; written to every copy of the tech under working_models outside _to_delete.
import os,sys,glob; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); k='crusader_jerusalem_fort_citadelle_massif'
src=W+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k); t=cs2rw.read(open(src,'rb').read()); n=0
for p in t['pieces']:
    for d in p['destructs']:
        a=len(d['lines']); d['lines']=[l for l in d['lines'] if l['type']!=26]; n+=a-len(d['lines'])
        print(d['name'],'lignes restantes',[(l['name'].split('_')[-1],l['type']) for l in d['lines']])
b=cs2rw.write(t); print('lignes ground_ad retirees',n)
for f in glob.glob(W+'**/%s_tech.cs2.parsed'%k,recursive=True):
    if '_to_delete' in f: continue
    open(f,'wb').write(b); print('ecrit',f.replace(W,''))

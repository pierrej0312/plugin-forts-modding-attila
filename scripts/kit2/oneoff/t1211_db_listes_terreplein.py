# turn 1211, run on the PC as: cd "$HOME"; python3 - <<'E' ... E   (DATA file edit, recorded for completeness: it rewrites the EF and docking lists of the two terre-plein keys in ~/db_listes_19dec.json)
# Preceded in the same command by:
#   cd "$HOME"; W="$HOME/mnt/attila modding/working_models"; B="$W/_to_delete/rangement_2026-12-15/remplaces_22dec_terreplein_lignes"; cp db_listes_19dec.json db_listes_19dec_v_avant_tp_small_wall.json
#   for k in crusader_jerusalem_fort_straight_terreplein crusader_jerusalem_fort_external_corner_terreplein; do cp "$W/final_mod/RigidModels/Buildings/$k/${k}_tech.cs2.parsed" "$B/"; cp tmp/tp/${k}_tech.cs2.parsed "$W/final_mod/RigidModels/Buildings/$k/"; cp tmp/tp/${k}_tech.cs2.parsed "$W/$k/compiles/"; done
# (tmp/tp/*_tech.cs2.parsed = output of scripts/tech_terreplein_lignes_small_wall.py <final_mod tech> <out> straight|corner)
import os,sys,json,math; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); P=os.path.expanduser('~/db_listes_19dec.json'); J=json.load(open(P))
for k in ('crusader_jerusalem_fort_straight_terreplein','crusader_jerusalem_fort_external_corner_terreplein'):
    t=cs2rw.read(open(W+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k),'rb').read()); L=[]
    for p in t['pieces']:
        for d in p['destructs']:
            for e in d['eflines']:
                n=math.hypot(*e['dir']); L.append([e['name'],e['action']]+e['start']+e['end']+[c/n for c in e['dir']])
    print(k,'ef',len(J['ef'][k]),'->',len(L)); J['ef'][k]=L
J['dock']['crusader_jerusalem_fort_straight_terreplein']=[['DockingLine_piece01_destruct01_line01',10.0,0.0,-10.0,0.0,0.0,-1.0]]
J['dock']['crusader_jerusalem_fort_external_corner_terreplein']=[['DockingLine_piece01_destruct01_line01',0.0,0.0,-20.0,0.0,0.0,-1.0],['DockingLine_piece01_destruct01_line02',-20.0,0.0,-20.0,20.0,-1.0,0.0]]
json.dump(J,open(P,'w'))

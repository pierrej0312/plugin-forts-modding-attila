# Turn 1127, device_bash (PC session home). Inline code that added a docking line
# to the 4 gates in the db list json. Original shell context, kept as comments:
#
#   cd $HOME; cp db_listes_19dec.json db_listes_19dec_v_avant_docking_portes.json; python3 - <<'E'
#   ... (code below) ...
#   E
#   cp db_listes_19dec.json "$HOME/mnt/attila modding/working_models/final_mod/db/models_building_tables/listes_EF_accostage_19dec.json"
#   cd "$HOME/mnt/Total War Attila/data"; for p in crusader_models crusader_models_mod; do LISTES=$HOME/db_listes_19dec.json REPLACE=1 DB=1 python3 $HOME/packbuild4.py $p.pack $p.pack.ctp 2>&1 | tail -1; python3 $HOME/packbuild4.py $p.pack $p.pack.ctp; done
#
import json,os
p=os.path.expanduser('~/db_listes_19dec.json'); J=json.load(open(p))
print('exemple dock',J['dock']['crusader_jerusalem_fort_straight'], len(J['ef']),len(J['dock']))
for k in ('gateway','gatehouse','gate_damascus','citadelle_p1'):
    K='crusader_jerusalem_fort_'+k; assert K in J['ef'] and K not in J['dock'],K
    J['dock'][K]=[['DockingLine_piece01_destruct01_line01',0.126,0.5,-0.126,0.5,0.0,-1.0]]
json.dump(J,open(p,'w')); print('accostages',len(J['dock']))

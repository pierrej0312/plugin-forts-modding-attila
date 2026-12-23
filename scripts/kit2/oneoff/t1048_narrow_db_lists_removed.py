# Turn 1048, on the PC (device_bash), run from `cd $HOME` after:
#   cp -p db_listes_19dec.json db_listes_19dec_v_avant_narrow.json
# and followed by:
#   cp db_listes_19dec.json "$HOME/mnt/attila modding/working_models/final_mod/db/models_building_tables/listes_EF_accostage_19dec.json"
# NOTE: this edits a DATA file (json lists of EF / docking lines), not a script. Recorded because it is a hand correction.
import json
J=json.load(open('db_listes_19dec.json'))
for k in ['crusader_jerusalem_fort_straight_narrow','crusader_jerusalem_fort_bridgingcolumn_narrow_left','crusader_jerusalem_fort_bridgingcolumn_narrow_right']:
    print(k,'EF',len(J['ef'].get(k,[])),'accostage',len(J['dock'].get(k,[])))
    J['ef'][k]=[]; J['dock'].pop(k,None)
json.dump(J,open('db_listes_19dec.json','w'))
J=json.load(open('db_listes_19dec.json')); print('apres', len(J['ef']['crusader_jerusalem_fort_straight_narrow']), 'crusader_jerusalem_fort_straight_narrow' in J['dock'], 'murs avec accostage', len(J['dock']))

# -*- coding: utf-8 -*-
import json, os, re, csv, glob
WM = '/root/w/wm/working_models'; d = json.load(open('/root/w/wm/renommage.json')); inv = d['inventaire']
def typ(k, v):
    s = k.replace('crusader_jerusalem_fort_citadelle_', '').replace('crusader_jerusalem_fort_', '')
    if 'bridgingcolumn' in k: return 'colonne'
    if re.match(r't\d|tower', s): return 'tour'
    if s in ('p1', 'p2') or s.startswith(('gate', 'gateway')): return 'porte'
    if any(t in s for t in ('angled', 'external_corner', 'internal_corner')): return 'mur'
    if 'stepped' in s or len(v['etats']) < 2: return 'plein'
    return 'mur'
VAL = dict(mur=('fort_wall', '1250', '', 'fort_wall', '1250', '0.8', 'false', '1.0000'), colonne=('fort_wall', '1250', '', 'fort_wall', '1250', '0.8', 'true', '1.0000'),
           plein=('unbreachable_fort_wall', '1250', '', 'fort_wall', '1250', '', 'false', '1.0000'), tour=('fort_tower', '1250', 'att_tower_stone', 'fort_tower', '1750', '', 'false', '1.0000'),
           porte=('gate', '1250', '', 'gate', '1250', '', 'false', '10.0000'))
os.makedirs(f'{WM}/final_mod/db/battlefield_buildings_tables', exist_ok=True); os.makedirs(f'{WM}/final_mod/db/models_building_tables', exist_ok=True)
hb = ['key', 'category', 'model', 'audio_material', 'hit_points', 'gun_type', 'onscreen_name', 'ignition_threshold', 'radar_icon', 'visible_in_public_ted', 'fortwall_penetration_chance', 'collision_3d', 'destruct_thresholds', 'joiner', 'auxiliary', 'burn_rate', 'height_map_mesh', 'can_burn', 'visibility_mode', 'blood_pack_model_override_folder']
hm = ['key', 'display_path', 'model_file', 'entier', '(info) lignes EF dans le tech', '(info) type', '(info) dans final_mod']
RB = []; RM = []; T = {}
for k, v in sorted(inv.items()):
    t = typ(k, v); T[k] = t; cat, hp, gun, name, ign, thr, aux, burn = VAL[t]; cit = '_citadelle_' in k
    RB.append([k, cat, k, 'stone', hp, gun, name, ign, '', 'true', '0', 'true', thr, 'false', aux, burn, 'false', 'false', 'basic', ''])
    tf = glob.glob(f'{WM}/{k}/compiles/*_tech.cs2.parsed'); ef = 0
    if tf: ef = len(set(re.findall('EFline_'.encode('utf-16le') + rb'(?:[0-9a-z_]\x00)+', open(tf[0], 'rb').read())))
    RM.append([k, 'Crusader/Jerusalem/citadelle/' if cit else 'Crusader/Jerusalem/fort/', f'buildings\\{k}\\{k}_tech.cs2.parsed' if tf else '', '1', str(ef), t, 'oui' if tf else 'NON : pas de fichier tech'])
for p, h, R in ((f'{WM}/final_mod/db/battlefield_buildings_tables/lignes_a_ajouter_battlefield_buildings.tsv', hb, RB), (f'{WM}/final_mod/db/models_building_tables/lignes_a_ajouter_models_building.tsv', hm, RM)):
    w = csv.writer(open(p, 'w', newline='', encoding='utf-8'), delimiter='\t'); w.writerow(h); w.writerows(R)
json.dump(T, open('/root/w/wm/types.json', 'w'))
ET = {'destruct01': 'intact', 'destruct02': 'endommagé', 'destruct03': 'détruit'}
L = ['| Clé | Ancienne clé | Type | États compilés | Tech | Fichiers | Source |', '|---|---|---|---|---|---|---|']
for k, v in sorted(inv.items()):
    L.append(f"| `{k}` | `{v['ancienne_cle']}` | {T[k]} | {', '.join(ET[e] for e in v['etats'])} | {'oui' if v['tech'] else '**non**'} | {v['fichiers']} | {v['source']} |")
open('/root/w/wm/table_modeles.md', 'w').write('\n'.join(L) + '\n')
import collections; print(collections.Counter(T.values()), sum(1 for v in inv.values() if not v['tech']), 'sans tech')

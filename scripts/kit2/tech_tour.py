# -*- coding: utf-8 -*-
"""Copie de TEST du fichier tech de jerusalem_fort_tower : les 6 passages logiques en 2 groupes de 3, comme le vanilla
(eastern_fort_tower_c_straight_with_extension : entrees a x = +-1,5 / 2,55 / 3,6). Entrees au sol devant les 2 portes cote ville,
sorties sur le seuil des 2 baies du passage du chemin de ronde. Le tech du kit n'est pas touche."""
import sys, os, json
sys.path.insert(0, '/root/w'); import cs2rw
key = 'jerusalem_fort_tower'; d = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read()); R = []
ENT = (-3.6, -2.55, -1.5, 1.5, 2.55, 3.6); SOR = ((-4.05, -3.55), (-3.05, -2.55), (-2.05, -1.55), (1.55, 2.05), (2.55, 3.05), (3.55, 4.05))
ds = d['pieces'][0]['destructs'][0]; assert len(ds['pipes']) == 6
for p, xe, (xa, xb) in zip(ds['pipes'], ENT, SOR):
    av = [[round(c, 2) for c in v] for v in p['verts']]
    p['verts'][0][0] = xe; p['verts'][1][0] = xe; p['verts'][2][0] = xa; p['verts'][3][0] = xb
    R.append(dict(nom=p['name'], avant=av, apres=[[round(c, 2) for c in v] for v in p['verts']]))
O = f'/root/w/geo/kit2/jeu_test_tower/{key}'; os.makedirs(O, exist_ok=True); b = cs2rw.write(d); open(f'{O}/{key}_tech.cs2.parsed', 'wb').write(b); cs2rw.read(b)
json.dump(R, open('/root/w/geo/kit2/rapport_tech_tour.json', 'w'), indent=1); print(json.dumps(R)[:900])

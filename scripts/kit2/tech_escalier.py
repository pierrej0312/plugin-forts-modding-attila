# -*- coding: utf-8 -*-
"""Copie de TEST du fichier tech des murs a escalier cote ville, volees elargies de 3 m a 4,0 m de passage libre (le tech du kit n'est pas touche).
Ancien : volee haute z 9,0 .. 12,3 ; volee basse z 12,3 .. 15,3 ; contour jusqu'a 15,6.
Nouveau : volee haute z 9,0 .. 13,3 ; volee basse z 13,67 .. 17,67 ; contour jusqu'a 17,97 ; decrochement a 13,67."""
import sys, os, json
sys.path.insert(0, '/root/w'); import cs2rw
R = {}
def eq(a, b): return abs(a - b) < 0.02
for k in ('stairs_stone', 'stairs_wood'):
    key = f'jerusalem_fort_straight_{k}'; d = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read()); n = dict(plateformes_basses=0, plateformes_hautes=0, contour=0, lignes=0, bbox=0, autres_z_escalier=0)
    for pc in d['pieces']:
        for ds in pc['destructs']:
            for p in ds['platforms']['polys']:
                zs = [v[2] for v in p['verts']]
                if not any(eq(z, 12.3) or eq(z, 15.3) for z in zs): continue
                bas = any(eq(z, 15.3) for z in zs)                       # volee basse ou palier (touche le bord exterieur)
                for v in p['verts']:
                    if eq(v[2], 15.3): v[2] = 17.67
                    elif eq(v[2], 12.3): v[2] = 13.67 if bas else 13.3
                n['plateformes_basses' if bas else 'plateformes_hautes'] += 1
            for poly in ds['nogo']:
                for xy, t in poly:
                    if eq(xy[1], 15.6): xy[1] = 17.97; n['contour'] += 1
                    elif eq(xy[1], 12.3): xy[1] = 13.67; n['contour'] += 1
            for ln in ds['lines']:
                for v in ln['verts']:
                    if eq(v[2], 15.6): v[2] = 17.97; n['lignes'] += 1
                    elif eq(v[2], 12.3): v[2] = 13.67; n['lignes'] += 1
            # audit du 04/12 : paliers de 4,0 m. Palier intermediaire x 6,5 -> 5,7 ; palier haut x -6,2 -> -5,5 (plateformes de l'escalier et collision, z > 9)
            for p in ds['platforms']['polys']:
                if max(v[2] for v in p['verts']) < 8.9: continue      # le chemin de ronde partage le bord du palier haut (sommet x -6,2, z 9)
                for v in p['verts']:
                    if eq(v[0], 6.5): v[0] = 5.7; n['paliers'] = n.get('paliers', 0) + 1
                    elif eq(v[0], -6.2): v[0] = -5.5; n['paliers'] = n.get('paliers', 0) + 1
            col = ds['collision']
            for v in (col.get('verts', []) if isinstance(col, dict) else []):
                if v[2] > 9.2 and eq(v[0], 6.5): v[0] = 5.7; n['collision'] = n.get('collision', 0) + 1
                elif v[2] > 9.2 and eq(v[0], -6.2): v[0] = -5.5; n['collision'] = n.get('collision', 0) + 1
            for e in ds['eflines']:
                for q in (e['start'], e['end']):
                    if q[2] > 8.5 and (eq(q[0], 6.5) or eq(q[0], -6.2)): n['ef_a_voir'] = n.get('ef_a_voir', 0) + 1
            if eq(ds['bbox'][5], 15.6) or eq(ds['bbox'][5], 15.3): ds['bbox'][5] += 2.37; n['bbox'] += 1
            for e in ds['eflines']:
                if max(e['start'][2], e['end'][2]) > 9.6: n['autres_z_escalier'] += 1
            for pp in ds['pipes']:
                if any(v[2] > 9.6 for v in pp['verts']): n['autres_z_escalier'] += 1
    kit = 'straight_' + k; O = f'/root/w/geo/kit2/jeu_test_{kit}/{key}'; os.makedirs(O, exist_ok=True)
    b = cs2rw.write(d); open(f'{O}/{key}_tech.cs2.parsed', 'wb').write(b); cs2rw.read(b); R[key] = dict(n, octets=len(b), bbox_piece01=[round(x, 2) for x in d['pieces'][0]['destructs'][0]['bbox']], bbox_fichier=[round(x, 2) for x in d['bbox']])
print(json.dumps(R, indent=1)); json.dump(R, open('/root/w/geo/kit2/rapport_tech_escalier.json', 'w'), indent=1)

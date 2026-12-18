# -*- coding: utf-8 -*-
"""Pose table of the citadel, regenerated from the poses used by every check and render (cit_ensemble.POSE).
For each building: origin of its game frame in the citadel frame (x east, z north, metres), angle a of its x axis, and the citadel position of the
local points (10, 0) and (0, 10) so that the sign convention of a map editor can be checked on one building before placing the others:
    citadel x = ox + x cos a - z sin a ;  citadel z = oz + x sin a + z cos a      (x, z = game coordinates in the building)
Local footprint read on the delivered blend files (game x = -X Blender, game z = -Y Blender).
usage: python cit_table_pose.py -- <out folder>"""
import sys, os, math, json
import bpy
W = '/root/w/geo/kit2'; OUT = sys.argv[sys.argv.index('--') + 1]
src = open(f'{W}/cit_ensemble.py').read().split('\n'); sys.argv = ['x', '--', 'tout']; ns = {}
exec('\n'.join(l for l in src[6:24] if not l.startswith(('REPO', 'import bpy, io_scene', 'from io_scene'))), ns); POSE = ns['POSE']
T = {}
for k in sorted(POSE):
    fb, org, ang = POSE[k]
    with bpy.data.libraries.load(f'{W}/{fb}') as (s_, d_): d_.objects = list(s_.objects)
    P = [o.matrix_world @ v.co for o in d_.objects if o is not None and o.type == 'MESH' for v in o.data.vertices]
    pcs = sorted({o.name.split('_')[0] for o in d_.objects if o is not None and o.type == 'MESH' and o.name.startswith('piece')})
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    w = lambda x, z: (round(org[0] + x * c - z * s, 3), round(org[1] + x * s + z * c, 3))
    T['jerusalem_citadel_fort_' + k] = dict(x=round(org[0], 3), z=round(org[1], 3), angle=round(ang % 360.0, 3), pieces=pcs, blend=fb, point_10_0=w(10, 0), point_0_10=w(0, 10),
        local=dict(x=(round(min(-p.x for p in P), 2), round(max(-p.x for p in P), 2)), y=(round(min(p.z for p in P), 2), round(max(p.z for p in P), 2)), z=(round(min(-p.y for p in P), 2), round(max(-p.y for p in P), 2))))
    for o in d_.objects:
        if o is not None: bpy.data.objects.remove(o)
os.makedirs(OUT, exist_ok=True); json.dump(T, open(f'{OUT}/table_de_pose_v47.json', 'w'), indent=1)
L = ['# Table de pose de la citadelle (14 décembre 2026, lot v47)', '',
     'Repère de la citadelle : x vers l\'est, z vers le nord, en mètres. Pour chaque bâtiment : origine de son repère de jeu, angle `a` de son axe x.',
     'Un point local (x, z) du bâtiment se trouve en : `X = ox + x·cos a − z·sin a` ; `Z = oz + x·sin a + z·cos a`.',
     'Les deux dernières colonnes donnent la position des points locaux (10 ; 0) et (0 ; 10) : poser un bâtiment, vérifier ces deux points, et le sens de rotation de l\'éditeur est connu pour tous les autres.',
     'Non vérifié dans un éditeur de carte ni en jeu.', '',
     '| Clé | x | z | angle (°) | pièces | point local (10 ; 0) | point local (0 ; 10) | emprise locale x / y / z |', '|---|---|---|---|---|---|---|---|']
for k, t in T.items():
    L.append(f"| `{k}` | {t['x']} | {t['z']} | {t['angle']} | {', '.join(t['pieces'])} | {t['point_10_0'][0]} ; {t['point_10_0'][1]} | {t['point_0_10'][0]} ; {t['point_0_10'][1]} | {t['local']['x'][0]}..{t['local']['x'][1]} / {t['local']['y'][0]}..{t['local']['y'][1]} / {t['local']['z'][0]}..{t['local']['z'][1]} |")
open(f'{OUT}/table_de_pose_v47.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L)); os._exit(0)

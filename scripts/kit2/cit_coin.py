# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, the two fixed filling blocks at the ends of wall m7 (18 Dec 2026, author: 'Deux petits blocs fixes (indestructibles) en biais
qui comblent chaque coin', doc 32). m7 now runs at 289.10 degrees between m6c (moved 11 m east) and p2 (the kit arcade wall); its ends are square, so:
- coin_m7_sud: the court-side wedge between the end of m7 and the north edge of m6c's walkway (gap measured on the walkway tops: ~15 m2);
- coin_m7_nord (after p2 and m7 were put on one line): the court-side wedge between the court face of p2 and the east face of the massif (2 m2).
Each block: a prism from the foundation (-18 m) to the walkway (15 m), walkway top, stone faces; its polygon (draft world frame, read on the walkway tops of the
compiled models) is widened by 0.4 m so that it goes into its neighbours; only the court face stays free. Frame: game x = draft x - origin, z = draft z - origin,
no rotation. Blender frame: X = -x, Y = -z, Z = y.
usage: KIT=citadel_coin7s | citadel_coin7n python cit_coin.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism
from shapely.geometry import Polygon
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
WY, FOUND = 15.0, -18.0
SPEC = {'coin7s': dict(origin=(25.0, -66.4), poly=[(19.36, -66.736), (28.09, -65.156), (27.22, -67.236)]),          # 18 Dec, after p2 and m7 were put on one line at 280.224 degrees
        'coin7n': dict(origin=(20.2, -19.0), poly=[(20.64, -23.466), (19.84, -19.026), (20.03, -14.936)])}          # north: wedge between the court face of p2 and the east face of the massif
NAME = os.environ['KIT'].split('_', 1)[1]; S = SPEC[NAME]; OX, OZ_ = S['origin']
PG = Polygon(S['poly']).buffer(0.4, join_style=2)
PTS = [(-(x - OX), -(z - OZ_)) for x, z in list(PG.exterior.coords)[:-1]]
json.dump(dict(origin=S['origin'], poly_draft=[list(p) for p in list(PG.exterior.coords)[:-1]], poly_game=[[x - OX, z - OZ_] for x, z in list(PG.exterior.coords)[:-1]]), open(f'{CF.W}/citadel_{NAME}_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
tmp = bpy.data.collections.new('tmp'); sc.collection.children.link(tmp)
ADD = bpy.data.collections.new('add'); CUT = bpy.data.collections.new('cut'); tmp.children.link(ADD); tmp.children.link(CUT)
body = prism(tmp, 'coin', 'Z', PTS, FOUND, WY, 'courtine', cap='walk')
me = G.boolean(body, ADD, CUT); bm, bw, info = K.finish(me, None)
col = bpy.data.collections.new('piece01'); ROOT.children.link(col)
o1 = K.to_object(bm, 'piece01_pierre', col, [MP]); o2 = K.to_object(bw, 'piece01_chemin', col, [MC]) if len(bw.faces) else None
print('piece01', info, 'pierre', K.cg.stats(o1.data), 'aire', round(PG.area, 2))
for o in list(tmp.all_objects): bpy.data.objects.remove(o)
for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

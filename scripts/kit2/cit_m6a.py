# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, wall m6a: the south-west corner wall of the bastion, ONE building in two pans. LOD 0, intact state.
Author, 6 Dec 19:10: INDESTRUCTIBLE (the free part of each pan is about 7 m, the kit breach needs 16.8 m), and the south pan is SHORTENED by 2.1 m so that it stops
against the west face of the rebuilt t4_minaret (world x 6.95) instead of running under it.
Footprint read in the hard outline of the draft tech: pan S (outer face on the south) from t4 to the outer corner, pan W (outer face on the west) from the corner
north to wall m6b. Section of the kit walls (9.4 m thick, walkway 8.5 m, parapet 0.7 m, battered base 1.9 m). No arcade and no court kerb: the two court faces
stand against the solid block of the bastion, whose platform at 15 m touches the walkway.
Kit frame of pan S: x along the wall, outside towards z < 0, x axis at 0 degrees; origin (0, -7.99) in the draft frame: x = draft x, z = draft z + 7.99.
Blender frame: X = -x game, Y = -z game, Z = y game.
piece02 = the 2 m end of pan W against m6b (parapet + walkway strip of 2.5 m, as on the kit walls). No end piece towards t4 (t4 has no platform; none in the draft).
usage: KIT=citadel_m6a python cit_m6a.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
BAY, ASP, AFOND, ARW, AIH = 5.5, 8.0, -3.15, 0.35, 0.25
XE, XB = -11.45, 4.9                      # east end of pan S (west face of t4), outer (west) face of pan W; Blender X
YN = -16.74                               # north end of pan W (m6b), Blender Y
XBC = XB - 9.4
MB = Matrix(((0, 1, 0, XB - OZ), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))      # frame of pan W -> Blender: local x = -Y, local y (outside) = +X
LB0, LB1 = -PI_, -YN                      # pan W along its local x: from the back of the parapet of S to the north end (0.6 .. 16.74)
POLY = [(XE, CI), (XBC, CI), (XBC, YN), (XB, YN), (XB, OZ), (XE, OZ)]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
if area(POLY) < 0: POLY = POLY[::-1]
CCS, CCW = 2.0, 3.74                      # crenel centres (+ 4k) along each pan (local x)
json.dump(dict(XE=XE, XB=XB, YN=YN, CCS=CCS, CCW=CCW), open(f'{CF.W}/citadel_m6a_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC_ = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def moved(cols, M, fn):
    """runs fn (which adds objects to the collections, built in the frame of a pan) and moves what it added by M"""
    before = {o for c in cols for o in c.objects}; fn()
    for c in cols:
        for o in c.objects:
            if o not in before: o.data.transform(M); o.data.update()
def merlons(col, cut, x0, x1, cc, solid=(0.0, 0.0)):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((cc + 4 * k - 0.5, cc + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a < x0 + solid[0] or c > x1 - solid[1]: continue          # no crenel near a corner
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = MTOP + random.Random(1212 + int(abs(centre) * 100)).uniform(-1, 1) * 0.06
        box(col, 'merlon', a, c, PI_, OZ, SILL - 0.05, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, PI_ - 0.2, OZ + 0.2, 16.15, 16.6, 'parapet')
def piece(name, build):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC_]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'mur', 'Z', POLY, FOUND, WY, 'courtine', cap='courtine')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['walk']
    # battered base along the two outer faces (outside on the right of the polyline), mitred at the corner
    C.strip(ADD, [(XB, YN), (XB, OZ), (XE, OZ)], [(FOUND, 1.0), (7.0, 1.0), (10.0, 0.0)], 'fond')          # 16 Dec evening (author): plinth 1.0 m in front (2 m hit siege towers and ladders; vanilla wall: 0.4 m at 6 m), vertical to 6 m, 3 m of batter, foundations zone of the atlas          # 16 Dec: wall stone (the 'fond' zone follows the slope and streaks on the vertical plinth); below 0 the faces still go to 'fond'          # 16 Dec (author): up to 9 m, the height t4 had (was 2.5)
    # parapets: S from t4 to the outer corner, W from the back of the parapet of S to its end piece
    AC = [ADD, CUT]
    merlons(ADD, CUT, XE, XB, CCS, solid=(0.0, 1.5))
    moved(AC, MB, lambda: merlons(ADD, CUT, LB0, LB1 - 2.0, CCW, solid=(1.5, 0.0)))
    # seat of the end piece
    moved(AC, MB, lambda: box(CUT, 'siege_nord', LB1 - 2.0, LB1 + 0.5, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus'))
    def decor(bm):
        D = []
        def add(nom, fs, M=None):
            if M is not None:
                for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
            D.append((nom, fs))
        def run(x0, x1, M=None, garg=()):
            add('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 10.0, 10.3, 'cordon', back='y0', ends=False), M)
            add('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False), M)
            for gx in garg: add('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'), M)
        run(XE, XB + 0.15, None, garg=(-8.0, 0.0))
        run(-OZ - 0.15, LB1, MB, garg=(5.74, 13.74))
        return D
    return body, decor
def bout(x0, x1, cc, M=None):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1, cc)
        if M is not None:
            for o in [body] + list(ADD.objects) + list(CUT.objects): o.data.transform(M); o.data.update()
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01); P2 = piece('piece02', bout(LB1 - 2.0, LB1, CCW, MB))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

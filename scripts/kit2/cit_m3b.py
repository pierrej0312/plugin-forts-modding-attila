# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, wall m3b: ONE building in three pans (a step in plan), between wall m3a (north) and tower t3 (south). LOD 0, intact state.
Author, 6 Dec 18:09: INDESTRUCTIBLE (one state per piece). Footprint read in the hard outline of the draft tech: pan A runs south from m3a (outer face on the east,
in line with m3a), pan B turns west (outer face on the south), pan C runs south again to t3 (outer face on the east, 10.74 m west of A). Section of the kit walls
everywhere (9.4 m thick, walkway 8.5 m, parapet 0.7 m, battered base 1.9 m). Arcades of the kit (5.5 m, springing 8 m) on the court face of pan C only: stair e2
stands against the court faces of A and B (inventory of 29 Nov: arcades except behind e2).
Kit frame of pan A (as m3a, p1, m1): x along the wall, outside towards z < 0; origin at world (82.7, -80.0), x axis at 90 degrees, i.e. (7.7, 0) in the draft frame:
x = draft z, z = 7.7 - draft x. Blender frame: X = -x game, Y = -z game, Z = y game.
piece02 = the 2 m end of pan A against m3a; piece03 = the 2 m end of pan C against t3 (both: parapet + walkway strip of 2.5 m, as on the kit walls).
Crenels: pan A in phase with m3a (its last merlon goes on 0.5 m into m3b); no crenel within 1.5 m of a corner.
usage: KIT=citadel_m3b python cit_m3b.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
BAY, ASP, AFOND, ARW, AIH = 5.5, 8.0, -3.15, 0.35, 0.25
XN, XS = -16.25, 13.75                    # north end (m3a) and south end (t3), Blender X
XB = 0.37                                 # outer (south) face of pan B; its court face: XB - 9.4
DC = -6.24                               # pan C: the kit section shifted by DC along Y. 18 Dec (author): -10.74 -> -6.24, the court face of pan C in line with the west face of stair e2 (doc 32)
XBC = XB - 9.4; YCO, YCC = OZ + DC, CI + DC
MA = Matrix.Identity(4)
MB = Matrix(((0, 1, 0, XB - OZ), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))      # frame of pan B -> Blender: local x = -Y, local y (outside) = +X
MC = Matrix.Translation((0.0, DC, 0.0))
E2A, E2B = -11.03, 15.3                    # landing of e2 (draft): along pan A from X = E2A to the inner corner; along pan B from the corner to its local x = E2B (Blender Y = -15.3)
LB0, LB1 = -PI_, -YCO                     # pan B along its local x: from the back of the parapet of A to the face line of C (0.6 .. 10.64)
POLY = [(XN, CI), (XBC, CI), (XBC, YCC), (XS, YCC), (XS, YCO), (XB, YCO), (XB, OZ), (XN, OZ)]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
if area(POLY) < 0: POLY = POLY[::-1]
CCA, CCB, CCC = -15.25, 3.62, 2.5         # crenel centres (+ 4k) along each pan (local x)
def bays(a, b):
    n = max(1, int(round((b - a - 3.0) / (BAY + 3.0)))); pier = (b - a - n * BAY) / (n + 1)
    return [(a + pier + k * (BAY + pier), a + pier + k * (BAY + pier) + BAY) for k in range(n)]
ABC = bays(XBC, XS); print('bays pan C', [(round(a, 2), round(b, 2)) for a, b in ABC])
json.dump(dict(E2A=E2A, E2B=E2B, XN=XN, XS=XS, XB=XB, DC=DC, CCA=CCA, CCB=CCB, CCC=CCC, LB0=LB0, LB1=LB1), open(f'{CF.W}/citadel_m3b_geo.json', 'w'))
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
    # battered base along the three outer faces (outside on the right of the polyline), mitred at the two corners
    C.strip(ADD, [(XS, YCO), (XB, YCO), (XB, OZ), (XN, OZ)], [(FOUND, 1.9), (0.0, 1.9), (2.5, 0.0)], 'fond')
    # parapets: A up to the outer corner, B between the parapets of A and C, C from the inner corner
    AC = [ADD, CUT]
    merlons(ADD, CUT, XN + 2.0, XB, CCA, solid=(0.0, 1.5))
    moved(AC, MB, lambda: merlons(ADD, CUT, LB0, LB1, CCB, solid=(1.5, 1.5)))
    moved(AC, MC, lambda: merlons(ADD, CUT, XB + PI_ - OZ, XS - 2.0, CCC, solid=(1.5, 0.0)))
    # court kerbs, open where the top landing of stair e2 arrives (draft tech of e2: 2.3 m on the court edge of pan A, 6.3 m on the court edge of pan B, round the inner corner)
    box(ADD, 'rebord', XN, E2A, CI, LIP, WY - 0.05, 15.2, 'parapet')
    moved(AC, MB, lambda: box(ADD, 'rebord', E2B, -YCC, CI, LIP, WY - 0.05, 15.2, 'parapet'))
    moved(AC, MC, lambda: box(ADD, 'rebord', XBC + 0.3, XS, CI, LIP, WY - 0.05, 15.2, 'parapet'))
    # seats of the two end pieces
    box(CUT, 'siege_nord', XN - 0.5, XN + 2.0, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus')
    moved(AC, MC, lambda: box(CUT, 'siege_sud', XS - 2.0, XS + 0.5, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus'))
    # arcades of pan C (court face)
    for a, b in ABC: moved(AC, MC, lambda: G.arch_cut(CUT, 'arcade', a, b, ASP, -2.1, CI - 0.2, AFOND, G.arch_points(a, b, ASP, 12), 'courtine', 'courtine'))
    def decor(bm):
        D = []
        def add(nom, fs, M=None):
            if M is not None:
                for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
            D.append((nom, fs))
        def run(x0, x1, c0, c1, bl, M=None, garg=()):
            if x1 > x0:
                add('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False), M)
                add('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False), M)
            add('corniche_ville', open_box(bm, c0, c1, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False), M)
            for a, b in bl:
                ap = G.arch_points(a, b, ASP, 12); op = G.arch_points(a - ARW, b + ARW, ASP, 12)
                add('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), CI, CI - 0.06), M)
                for ia, ib in ((a - 0.6, a), (b, b + 0.6)): add('imposte', open_box(bm, ia, ib, CI - 0.08, CI, ASP - AIH, ASP, 'cordon', back='y1'), M)
            for gx in garg: add('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'), M)
        run(XN, XB + 0.15, XN, XBC - 0.15, [], None, garg=(-11.25, -3.25))
        run(-OZ - 0.15, LB1, -CI + 0.15, -YCC, [], MB, garg=(5.62,))
        run(XB + 0.15, XS, XBC - 0.15, XS, ABC, MC, garg=(4.5, 8.5))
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
P1 = piece('piece01', b01); P2 = piece('piece02', bout(XN, XN + 2.0, CCA)); P3 = piece('piece03', bout(XS - 2.0, XS, CCC, MC))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

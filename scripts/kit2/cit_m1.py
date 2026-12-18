# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, wall m1: the short curtain between gate p1 and tower t1. LOD 0, intact state.
Read in the draft tech: the section of the kit wall (outer face on the east, 9.4 m thick, walkway 8.5 m), one end square against p1 (world z -12.85), the other end
cut obliquely by the south face of t1 (26.57 degrees): 9.71 m long on the outer face, 5.01 m on the court face. Built in the kit frame (x along the wall, outside
towards z < 0): origin at world (87.55, -8.0), x axis at 90 degrees (the frame of p1), i.e. (1.55, 0.5) in the draft frame of m1.
piece02 = the 2 m end of the kit walls on the p1 side (x -4.855..-2.855); piece03 = the joint tile against the tile of t1 (parallelogram, 2 m along the wall).
No arcade: the court face stands against block m12 (16.8 m). Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_m1 python cit_m1.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box
from mathutils import Matrix
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
XB = 4.855; EB = XB - 2.0                               # p1 end (Blender X = -x): the 2 m end piece of the kit
XT0, SL = -4.855, 0.5                                   # t1 end on the outer face (Y = 0.1), and its slope: X = XT0 - SL * (Y - 0.1)
def xt(y): return XT0 - SL * (y - 0.1)
J3 = [(-3.71, -2.19), (-2.59, -4.43), (-0.59, -4.43), (-1.71, -2.19)]      # joint tile against t1 (Blender): its edge on the face of t1 matches the tile of t1
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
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
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    wall = [(2.0, FOUND), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, FOUND)]
    body = prism(tmp, 'mur', 'X', wall, -8.0, EB, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
    low = [(2.0, FOUND), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, FOUND)]
    prism(ADD, 'bout_bas', 'X', low, EB - 0.05, XB, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine')
    box(ADD, 'bout_haut', EB - 0.05, XB, CI, -3.0, 10.95, WY, 'courtine', top='walk')
    # no kerb on the court side (author, 13 Dec 23:27: 'M1 a comme une plateforme surelevee, il faut tout au meme niveau (tunnel T1, m1, m12)'): the walkway runs level into the terrace of block m12. Before: box 'rebord' CI..LIP, 15.2 m
    merlons(ADD, CUT, -8.0, EB)
    # oblique end: everything beyond the south face of t1 is removed
    prism(CUT, 'face_t1', 'Z', [(xt(4.0), 4.0), (xt(-11.0), -11.0), (-14.0, -11.0), (-14.0, 4.0)], FOUND - 1.0, 22.0, 'x', cap='x')
    o = prism(CUT, 'siege_03', 'Z', [J3[0], J3[1], J3[2], J3[3]], 11.0, WY + 0.5, 'courtine', cap='courtine')
    for p in o.data.polygons:
        if p.normal.z < -0.9: p.material_index = G.RI['dessus']
    def decor(bm):
        D = [('cordon', open_box(bm, xt(0.22), XB, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)),
             ('corniche', open_box(bm, xt(0.25), XB, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)),
             ('gargouille', open_box(bm, -0.13, 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'))]
        return D
    return body, decor
def bout(x0, x1):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1)
        return body, (lambda bm: [])
    return b
def tuile(tmp, ADD, CUT):
    body = prism(tmp, 'dalle', 'Z', J3, 11.0, WY, 'courtine', cap='courtine')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = G.RI['walk']
    return body, (lambda bm: [])
P1 = piece('piece01', b01); P2 = piece('piece02', bout(EB, XB)); P3 = piece('piece03', tuile)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

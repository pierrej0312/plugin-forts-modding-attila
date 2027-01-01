# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, wall m3a: the short curtain between tower t2 (north) and wall m3b (south). LOD 0, intact state. Indestructible like m1 (13.15 m long).
Read in the draft tech: the section of the kit wall (outer face on the east, footprint 11.3 m with the battered base, walkway 8.5 m), both ends square, 13.15 m long
(draft z -6.75..6.4). Built in the kit frame (x along the wall, outside towards z < 0): origin at world (82.7, -57.175), x axis at 90 degrees (the frame of p1 and m1),
i.e. (1.7, -0.175) in the draft frame of m3a. Kit x -6.575 = south end (m3b), +6.575 = north end (t2).
piece02 = the 2 m end of the kit walls on the m3b side (x -6.575..-4.575, parapet + walkway z 0.5..3.0), against piece02 of m3b (draft);
piece03 = the joint tile at the t2 end (x 4.575..6.575, z 2.0..4.5: world x 78.2..80.7, the tile of the draft and of the rebuilt t2).
Crenels (1 m) centred on kit x 0.425 + 4k so that no sliver of merlon is left at the ends and the EF slots do not straddle a piece boundary.
No arcade: stair e2 stands against the court face. Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_m3a python cit_m3a.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box
from mathutils import Matrix
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
H = 6.575; XB = H; EB = XB - 2.0                        # m3b end (Blender X = -x): the 2 m end piece of the kit
CC = -0.425                                             # crenel centres at CC + 4k (Blender X)
J3 = [(-H, -4.5), (-H + 2.0, -4.5), (-H + 2.0, -2.0), (-H, -2.0)]          # joint tile at the t2 end (Blender)
J3S = [(-H - 0.5, -4.5), (-H + 2.0, -4.5), (-H + 2.0, -2.0), (-H - 0.5, -2.0)]   # its seat, cut a little beyond the end face
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((CC + 4 * k - 0.5, CC + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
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
    body = prism(tmp, 'mur', 'X', wall, -H, EB, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
    low = [(2.0, FOUND), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, FOUND)]
    prism(ADD, 'bout_bas', 'X', low, EB - 0.05, XB, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine')
    box(ADD, 'bout_haut', EB - 0.05, XB, CI, -3.0, 10.95, WY, 'courtine', top='walk')
    box(ADD, 'rebord', -H, XB, CI, LIP, WY - 0.05, 15.2, 'parapet')
    merlons(ADD, CUT, -H, EB)
    o = prism(CUT, 'siege_03', 'Z', J3S, 11.0, WY + 0.5, 'courtine', cap='courtine')
    for p in o.data.polygons:
        if p.normal.z < -0.9: p.material_index = G.RI['dessus']
    def decor(bm):
        D = [('cordon', open_box(bm, -H, XB, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)),
             ('corniche', open_box(bm, -H, XB, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)),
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

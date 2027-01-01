# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, the bastion block (the author calls it "massif"): the solid block behind walls m6a, m6b, m6c, level with their walkway (15 m). LOD 0.
One state (a solid block is not a wall). Footprint: the hard outline of the draft tech, changed where its neighbours changed (author, 6 Dec 20:31: the hole
between the end of m6a, the block and t4 must be filled and become a playable platform):
- towards t4_minaret (rebuilt from the author's sketch): the block stops on the outline of t4 (x 14.5 from z -120 to -107.9, then its north line up to x 26.5);
  it gives up the strip x 14.5..21.25, z -114.85..-108 that t4 now covers and takes the hole x 6.95..14.5, z -120..-115.19 up to the tower of t4;
- towards m6a (shortened): the block follows its new east end (x 6.95);
- the pocket of 0.85 m between the block, the foot of m4 and t4 (x 25.65..26.5, z -108..-105.35) is filled.
Top: walkway paving at 15 m, playable (tech_cit_bastion.py). A kerb along the east edge above stair e1. piece02 = the joint tile towards m4, moved by 0.1 m onto
the tile of m4 (kit convention). Frame: the DRAFT frame of the bastion (world - (20.5, -100.5), no rotation). Blender frame: X = -x, Y = -z, Z = y.
usage: KIT=citadel_bastion python cit_bastion.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
WY, FOUND = 15.0, -18.0
def b(xw, zw): return (-(xw - 20.5), -(zw + 100.5))          # world -> Blender
# 14 Dec: the ear between the block, t4 and m4 goes up to z -103.3 (0.2 m into m4). It stopped at -105.35: a pocket of 0.85 x 1.85 m open down to the ground
# was left between the three buildings (junction audit of 13 Dec, doc 23v).
WORLD = [(0.0, -79.72), (16.03, -79.72), (16.03, -94.05), (25.65, -94.05), (25.65, -103.3), (26.5, -103.3), (26.5, -108.0), (14.5, -107.9), (14.5, -120.0), (6.95, -120.0), (6.95, -115.19), (0.0, -115.19)]
TILE = (23.65, 25.65, -102.85, -100.35)                      # joint tile towards m4 (world x0, x1, z0, z1): against the tile of m4 (x 25.65..27.65, same z)
json.dump(dict(world=WORLD, tile=TILE), open(f'{CF.W}/citadel_bastion_geo.json', 'w'))
POLY = [b(*p) for p in WORLD]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
if area(POLY) < 0: POLY = POLY[::-1]
def bx(col, name, x0, x1, z0, z1, y0, y1, role, **kw):
    (X0, Y0), (X1, Y1) = b(x0, z0), b(x1, z1); return box(col, name, min(X0, X1), max(X0, X1), min(Y0, Y1), max(Y0, Y1), y0, y1, role, **kw)
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def piece(name, build):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    if not ADD.objects:          # the boolean needs one object in the collection: a 10 cm cube INSIDE the body (it was at 600 m and stayed in the model: bastion piece02, found on 13 Dec)
        from mathutils import Vector as _V; c = sum((_V(v.co) for v in body.data.vertices), _V()) / len(body.data.vertices); box(ADD, 'rien', c.x - 0.05, c.x + 0.05, c.y - 0.05, c.y + 0.05, c.z - 0.05, c.z + 0.05, 'x')
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'bloc', 'Z', POLY, FOUND, WY, 'courtine', cap='courtine')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['walk']
    bx(ADD, 'rebord', 15.73, 16.03, -94.05, -79.72, WY - 0.05, 15.2, 'parapet')          # kerb above stair e1
    bx(CUT, 'siege_m4', TILE[0], TILE[1] + 0.5, TILE[2], TILE[3], 11.0, 18.0, 'dessus')
    def decor(bm):
        (X0, Y0), (X1, Y1) = b(16.03, -94.05), b(16.03, -79.72)
        return [('corniche_ville', open_box(bm, X0 - 0.15, X0, min(Y0, Y1), max(Y0, Y1), 14.75, 15.0, 'corniche', back='x1', ends=False))]
    return body, decor
def b02(tmp, ADD, CUT):
    body = bx(tmp, 'dalle', TILE[0], TILE[1], TILE[2], TILE[3], 11.0, WY, 'courtine', top='walk'); return body, (lambda bm: [])
P1 = piece('piece01', b01); P2 = piece('piece02', b02)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, stair e2: one straight flight on the court side, along the court faces of wall m3a and of pan A of m3b, from the ground up to a landing at
15 m in the inner corner of m3b. LOD 0, intact state. One state only (it leans on m3a and m3b, both indestructible by the author's decision of 6 Dec).
Read in the draft tech of e2: flight 6.0 m wide, 18.22 m long for 15 m (39.5 degrees; vanilla stairs go up to 40, doc 21 section 11.7), landing of 2.0 m up to the
court face of pan B. The landing meets the walkway of m3b on two edges (its kerb is open there, cit_m3b.py).
Kit rules for stone stairs (doc 21 section 11.7): solid down to the ground, 60 steps of 0.25 m whose tops lie on the sloping platform of the tech file at mid-tread
(+-12.5 cm), masonry guard wall on the open side, OUTSIDE the 6.0 m of free passage (so the footprint is 0.3 m wider than the draft on the court side).
Two blind pointed bays in the flank (decor). Foundations down to -18 m.
Frame (as m3a, m3b): x along the walls, origin at world (73.4, -60.0), x axis at 90 degrees, i.e. (2.9, 0) in the draft frame of e2: x = draft z, z = 2.9 - draft x.
Blender frame: X = -x game, Y = -z game, Z = y game. The wall face is the plane Y = 0, the court is towards Y < 0; the flight climbs towards +X (south).
usage: KIT=citadel_e2 python cit_e2.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
X0, X1, X2 = -9.25, 8.97, 10.97          # foot of the flight, top of the flight, end of the landing (court face of pan B of m3b)
YW, YC = 0.0, -6.0                       # wall face, open side of the free passage
WY, FOUND, N, RH, RT = 15.0, -18.0, 60, 1.0, 0.3
TR = (X1 - X0) / N; RI_ = WY / N
def h(x): return WY * (x - X0) / (X1 - X0)
BAYS = [(3.0, 7.0), (-2.5, 1.0)]; ND = 0.6
def spring(a, b): return round(h(a) - 0.8 - 0.866 * (b - a) - 0.05, 1)
json.dump(dict(X0=X0, X1=X1, X2=X2, YW=YW, YC=YC, RT=RT, RH=RH), open(f'{CF.W}/citadel_e2_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def piece(name, build):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    # flight + landing, one solid: step k (from the bottom) has its top at 0.25 k - 0.125, i.e. on the tech slope at mid-tread
    P = [(X0, FOUND)]; R = []
    for k in range(1, N + 1):
        t = RI_ * k - RI_ / 2; P += [(X0 + (k - 1) * TR, t), (X0 + k * TR, t)]; R += ['courtine', 'walk']
    P += [(X1, WY), (X2, WY), (X2, FOUND)]; R += ['courtine', 'walk', 'courtine', 'x']
    assert len(R) == len(P)
    body = prism(tmp, 'volee', 'Y', P, YC, YW, R, cap='courtine')
    # guard wall on the open side, outside the free passage, along the flight and the landing
    rail = [(X0, FOUND), (X0, RH), (X1, WY + RH), (X2, WY + RH), (X2, FOUND)]
    prism(ADD, 'garde_corps', 'Y', rail, YC - RT, YC + 0.02, 'courtine', cap='courtine')
    # blind bays in the flank
    for a, b in BAYS:
        G.arch_cut(CUT, 'niche', a, b, spring(a, b), -0.5, YC - RT - 0.05, YC - RT + ND, G.arch_points(a, b, spring(a, b), 12), 'courtine', 'courtine')
    def decor(bm):
        D = []
        for a, b in BAYS:
            s = spring(a, b); ap = [(a, 0.0)] + G.arch_points(a, b, s, 12) + [(b, 0.0)]; op = [(a - 0.35, 0.0)] + G.arch_points(a - 0.35, b + 0.35, s, 12) + [(b + 0.35, 0.0)]
            D.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), YC - RT, YC - RT - 0.06)))
        return D
    return body, decor
print('tread', round(TR, 4), 'riser', RI_, 'slope', round(math.degrees(math.atan2(WY, X1 - X0)), 1), 'bays', [(a, b, spring(a, b)) for a, b in BAYS])
P1 = piece('piece01', b01)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, stair e1: one straight flight from the court up to the bastion block (15 m), along the east face of the bastion and of the end of m6c.
LOD 0. One state (author, 13 Dec 2026: 'e1 : un seul etat, comme e2 ? Oui'; form of the draft, usual details).
Read in the draft tech of e1: flight 8.4 m wide (world x 16.03 to 24.43), from the ground at world z -73.4 up to 15 m at z -94.05 (20.65 m, 36 degrees), where it
meets the north edge of the bastion platform. No landing. Kit rules for stone stairs (doc 21 section 11.7): solid down to the ground, 60 steps of 0.25 m whose tops
lie on the sloping platform of the tech file at mid-tread, masonry guard wall on the open (east) side OUTSIDE the 8.4 m of free passage, two blind pointed bays in
the flank, foundations down to -18 m.
Frame: origin at world (16.03, -83.725), game x axis at 270 degrees (towards the south), i.e. (-4.47, -0.225) in the draft frame of e1.
Blender frame: X = -x game, Y = -z game, Z = y game. The wall face (bastion) is the plane Y = 0, the court is towards Y < 0; the flight climbs towards -X (south).
North of the bastion (world z > -79.72) the flight leans on the slanting east face of m6c: the body is cut along that face.
usage: KIT=citadel_e1 python cit_e1.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
X0, X1 = 10.325, -10.325                 # foot of the flight (north), top of the flight (south, edge of the bastion platform)
YW, YC = 0.0, -8.4                       # wall face, open side of the free passage
WY, FOUND, N, RH, RT = 15.0, -18.0, 60, 1.0, 0.3
XN, NA, NB = 4.005, 0.0, 0.0          # 13 Dec 23:27: m6c now has its court face on the line of the bastion, the flight is straight (before: 0.28, 0.67 and a cut)
_OLD = (4.005, 0.28, 0.67)           # from world z -79.72 (end of the bastion) to the foot, the wall face is the east face of m6c: 0.28 m then 0.67 m further east (draft outline of e1, tech outline of m6c)
TR = (X0 - X1) / N; RI_ = WY / N
def h(x): return WY * (X0 - x) / (X0 - X1)
BAYS = [(-8.0, -4.0), (-2.5, 1.0)]; ND = 0.6
def spring(a, b): return round(min(h(a), h(b)) - 0.8 - 0.866 * (b - a) - 0.05, 1)
json.dump(dict(XN=XN, NA=NA, NB=NB, X0=X0, X1=X1, YW=YW, YC=YC, RT=RT, RH=RH), open(f'{CF.W}/citadel_e1_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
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
    # flight, one solid: step k (from the bottom) has its top at 0.25 k - 0.125, i.e. on the tech slope at mid-tread. Built with u = distance from the foot, then X = X0 - u
    P = [(0.0, FOUND)]; R = []
    for k in range(1, N + 1):
        t = RI_ * k - RI_ / 2; P += [((k - 1) * TR, t), (k * TR, t)]; R += ['courtine', 'walk']
    P += [(N * TR, FOUND)]; R += ['courtine', 'x']          # the top riser is the bastion; bottom face
    assert len(R) == len(P); n = len(P)
    P2 = [(X0 - u, z) for u, z in P][::-1]; R2 = [R[n - 2 - i] for i in range(n - 1)] + [R[n - 1]]          # mirrored: reverse the loop to keep its orientation
    body = prism(tmp, 'volee', 'Y', P2, YC, YW, R2, cap='courtine')
    if NB > 0: prism(CUT, 'contre_m6c', 'Z', [(XN, 0.2), (XN, -NA), (X0 + 0.1, -NB - 0.1 * (NB - NA) / (X0 - XN)), (X0 + 0.1, 0.2)], FOUND - 1.0, WY + 2.0, 'x', cap='x')          # north of the bastion the flight leans on the slanting east face of m6c
    rail = [(X1, FOUND), (X1, WY + RH), (X0, RH), (X0, FOUND)]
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
print('tread', round(TR, 4), 'riser', RI_, 'slope', round(math.degrees(math.atan2(WY, X0 - X1)), 1), 'bays', [(a, b, spring(a, b)) for a, b in BAYS])
P1 = piece('piece01', b01)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, tower t1 (the big rectangular tower of the north corner, between wall m10b and wall m1), rebuilt with the kit rules. LOD 0, intact state.
From the draft tech file (collision and platforms): body 37.8 x 31.5 m, turned by 26.58 degrees in the draft frame, centre (-5.55, -1.63). The building is now built in its
OWN frame (game x along the long side, towards the outside = east; z along the short side), so it will be posed with a rotation. Walkway level 15 m, crossing the tower
OBLIQUELY (14.4 degrees) as in the draft: south mouth centred on x -12.8 (wall m1), north mouth centred on x -4.73 (return of wall m10b). The tunnel has the section of
the kit towers: 5 m wide, drop arch, springing 18 m. Top: a full terrace at 30 m (author, 29 Nov: complete tower, no playable stair to the top), DECOR: no platform.
Author, 6 Dec: a DECOR stair shows that the top is reached from inside: in the middle of the width and one third from the rear (court side), a door 3 m below the terrace
floor and an L-shaped stair up to the floor (a well cut in the terrace).
Faces: east (x +18.9) outside; south (z -15.75): m1 abuts x -18.17..-5.88, outside beyond; north (z +15.75): m10b abuts x -10.53..2.01, outside to the east, court to the
west; west (x -18.9): court side, block m12 (top 16.8 m) stands against it from z -9.04 to 10.11.
piece01 = the tower; piece02 / piece03 = the joint tiles of the walkway at the south (m1) and north (m10b) mouths, same places as in the draft tech.
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_t1 python cit_t1.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
XE, XW, YS, YN = -16.9, 18.9, 15.75, -15.75          # outer faces (Blender): east, west (court), south, north      # 18 Dec (author): east face (town side) 2 m closer, XE -18.9 -> -16.9 (doc 32)
FOUND, WY, SLAB, TOP, OV = -18.0, 15.0, 29.0, 30.0, C.OV
MS, MN = 12.8, 4.73                                  # centres of the south and north mouths (Blender X)
TH = math.atan2(MS - MN, YS - YN); CT, ST = math.cos(TH), math.sin(TH)
M = Matrix.Translation(((MS + MN) / 2, 0.0, 0.0)) @ Matrix.Rotation(-TH, 4, 'Z')      # tunnel frame -> Blender: local Y along the axis (towards the south), local X towards the court
HW, PSP = 2.5, 18.0                                  # half width and springing of the tunnel (kit towers)
MW = HW / CT                                         # half width of a mouth measured on the face
GH, GO = 15.0, 1.0                                    # battered base: height, thickness at the ground
XGS, XGN = 8.28, 0.36                                # 8 Dec: the base (and its band) goes on 0.3 m INTO m1 (south face) and m10b (north face); measured in the assembly: it stopped 2.10 m and 2.07 m short, ends in view. Before: 5.88, -2.01
A12 = (-10.11, 9.04)                                 # Y range of the court face hidden by block m12 (up to 16.8 m)
XNW = 10.53                                          # north face: court part from here to XW
TD = 2.0 / CT                                        # joint tiles: 2.5 m along the face, 2 m deep along the tunnel axis (draft)
J2 = [(MS - MW, YS), (MS - MW + 2.5, YS), (MS - MW + 2.5 - ST * TD, YS - 2.0), (MS - MW - ST * TD, YS - 2.0)]      # against the east jamb of the south mouth (draft: x -12.5..-10.0, its mouth was 5.59 m wide on the face)
J3 = [(MN - MW, YN), (MN - MW + 2.5, YN), (MN - MW + 2.5 + ST * TD, YN + 2.0), (MN - MW + ST * TD, YN + 2.0)]      # against the east jamb of the north mouth
# decor stair well: middle of the width, one third from the court face. Door landing at 27.0, 8 steps along Y, corner landing at 28.6, 7 steps along -X up to 30.0
PX0, PX1, PX2 = 4.85, 6.65, 8.05; PY0, PYA, PY1, PY2 = -2.6, -1.2, 1.2, 2.6; PZ = TOP - 3.0
BRE = {'E': (-7.0, 7.0), 'S': (-6.5,), 'N': (-10.5,)}
DOOR, EXIT = -12.9, -6.0                             # ground door: Y of its axis on the court face (the blind bay north of m12); exit: position along the tunnel axis (tunnel frame)
DGW, DGS, DHW, DHS = 3.1, 2.4, 2.8, 16.0             # ground door: width, springing; exit: width, springing (kit towers)
GEMW = (-10.5, -3.5, 3.5, 10.5); GS, GSP, GLS = 19.0, 21.3, 20.8          # walled-up twin windows of the court face: axes; sill, springing of the relieving arch, springing of the lights
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def piece(name, build, **kw):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def para(col, name, pts, z0, z1, role, top=None):
    o = prism(col, name, 'Z', pts, z0, z1, role, cap=role)
    if top:
        for p in o.data.polygons:
            if p.normal.z > 0.9: p.material_index = RI[top]
    return o
def grow(pts, face_y, d):          # the tile outline pushed out of the face by d (seat cut)
    sg = 1 if face_y > 0 else -1          # along the tunnel axis, so that the seat keeps the width of the tile
    return [(x + sg * d * ST / CT, y + sg * d) if abs(y - face_y) < 1e-6 else (x, y) for x, y in pts]
def gem(CUT, axis, f, sg, c):
    C.baie(CUT, axis, f, sg, c - 1.5, c + 1.5, GSP, 0.12, GS, pts=G.drop_arch(c - 1.5, c + 1.5, GSP, 10, 0.6))
    for o in (-0.72, 0.72): C.baie(CUT, axis, f, sg, c + o - 0.5, c + o + 0.5, GLS, 0.3, GS, pts=G.drop_arch(c + o - 0.5, c + o + 0.5, GLS, 8, 0.6))
PA = G.drop_arch(-HW, HW, PSP, 12, 0.6)
def mouth(c, w):                   # arch of a mouth on its face: the tunnel section stretched by 1 / cos
    return [(c + x * w / HW / CT, z) for x, z in G.drop_arch(-HW, HW, PSP, 12, 0.6)] if w == HW else [(c + x / CT, z) for x, z in G.drop_arch(-w, w, PSP, 12, 0.6)]
BLIND = [('X', XW, 1, -12.9), ('X', XW, 1, 12.4), ('Y', YN, -1, 14.7)]      # blind pointed bays at the ground, on the court faces left free by m12, m1 and m10b
def b01(tmp, ADD, CUT):
    body = box(tmp, 'corps', XE, XW, YN, YS, FOUND, SLAB, 'bossage')
    C.strip(ADD, [(XGS, YS), (XE, YS), (XE, YN), (XGN, YN)], [(FOUND, GO), (GH - 5.0, GO), (GH, 0.0)], 'fond')          # 16 Dec evening (author): | / | : plinth 1.0 m in front, vertical to GH - 5 = 12 m, 5 m of batter up to 17 m, foundations zone (P8) of the atlas
    # crown on corbels, terrace at 30 m, merlons all round
    x0, x1, y0, y1 = XE - OV, XW + OV, YN - OV, YS + OV
    box(ADD, 'couronne', x0, x1, y0, y1, SLAB - 0.02, TOP, 'corniche', top='walk')
    C.consoles(ADD, 'X', XE, -1, YN, YS, SLAB); C.consoles(ADD, 'X', XW, 1, YN, YS, SLAB); C.consoles(ADD, 'Y', YS, 1, XE, XW, SLAB); C.consoles(ADD, 'Y', YN, -1, XE, XW, SLAB)
    C.merlons(ADD, CUT, 'X', x0 + 1.0, x1 - 1.0, y0, y0 + C.MT, TOP); C.merlons(ADD, CUT, 'X', x0 + 1.0, x1 - 1.0, y1 - C.MT, y1, TOP)
    C.merlons(ADD, CUT, 'Y', y0 + 1.0, y1 - 1.0, x0, x0 + C.MT, TOP); C.merlons(ADD, CUT, 'Y', y0 + 1.0, y1 - 1.0, x1 - C.MT, x1, TOP)
    for cx in (x0, x1 - 1.0):
        for cy in (y0, y1 - 1.0): C.coin(ADD, cx, cy, TOP)
    # the oblique tunnel at the walkway level, and the seats of the two joint tiles
    G.arch_cut(CUT, 'passage', -HW, HW, PSP, WY, -17.8, 17.8, PA, 'bossage', 'x').data.transform(M)
    para(CUT, 'siege_02', grow(J2, YS, 0.9), 11.0, WY + 0.5, 'bossage', top='dessus'); para(CUT, 'siege_03', grow(J3, YN, 0.9), 11.0, WY + 0.5, 'bossage', top='dessus')
    # decor stair well in the terrace (author, 6 Dec)
    P = [(PY0, PZ), (PYA, PZ)]; R = ['walk']
    for k in range(8):
        y = PYA + 0.3 * k; P += [(y, PZ + 0.2 * (k + 1)), (y + 0.3, PZ + 0.2 * (k + 1))]; R += ['bossage', 'walk']
    P += [(PY2, PZ + 1.6), (PY2, TOP + 0.6), (PY0, TOP + 0.6)]; R += ['walk', 'bossage', 'x', 'bossage']
    assert len(P) == len(R) and abs(P[-4][0] - PY1) < 1e-6
    prism(CUT, 'puits_volee1', 'X', P, PX1, PX2, R, cap='bossage')
    Q = [(PX1 + 0.05, PZ + 1.6), (PX1, PZ + 1.6)]; RQ = ['walk']
    for k in range(6):                                                    # 7 risers; the last one arrives at the terrace floor
        x = PX1 - 0.3 * k; Q += [(x, PZ + 1.6 + 0.2 * (k + 1)), (x - 0.3, PZ + 1.6 + 0.2 * (k + 1))]; RQ += ['bossage', 'walk']
    Q += [(PX0, TOP + 0.6), (PX1 + 0.05, TOP + 0.6)]; RQ += ['bossage', 'x', 'x']
    assert len(Q) == len(RQ) and abs(Q[-3][0] - PX0) < 1e-6
    prism(CUT, 'puits_volee2', 'Y', Q, PY1, PY2, RQ, cap='bossage')
    a, b = PX1 + 0.15, PX2 - 0.15                                         # the door at the bottom, in the wall behind the landing: darkened recess
    C.baie(CUT, 'Y', PY0, 1, a, b, PZ + 1.75, 0.8, PZ, back='noir', pts=G.drop_arch(a, b, PZ + 1.75, 8, 0.6))
    kz = (TOP - 0.05, TOP + 0.5)                                          # kerb round the well, open at the head of the stair
    for kx0, kx1, ky0, ky1 in ((PX2, PX2 + 0.3, PY0 - 0.3, PY2 + 0.3), (PX1 - 0.3, PX2, PY0 - 0.3, PY0), (PX1 - 0.3, PX1, PY0, PY1), (PX0, PX1 - 0.3, PY1 - 0.3, PY1), (PX0, PX2, PY2, PY2 + 0.3)):
        box(ADD, 'bahut_puits', kx0, kx1, ky0, ky1, kz[0], kz[1], 'parapet')
    # brattices and loops on the outer faces
    for c in BRE['E']: C.breteche(ADD, CUT, 'X', XE, -1, c, 22.6)
    for c in BRE['S']: C.breteche(ADD, CUT, 'Y', YS, 1, c, 22.6)
    for c in BRE['N']: C.breteche(ADD, CUT, 'Y', YN, -1, c, 22.6)
    # author, 6 Dec: too many loops in the first pass (39). Now 14 with the brattices, the level of the kit towers (13 or 14 emitters): one row at 19.5 m
    for y in (-12.5, 0.0, 12.5): C.slit(CUT, 'X', XE, -1, y, 19.5, 21.0)
    for x in (-14.0, 1.0): C.slit(CUT, 'Y', YS, 1, x, 19.5, 21.0)
    C.slit(CUT, 'Y', YN, -1, -4.5, 19.5, 21.0)
    # court faces: blind pointed bays at the ground where the face is free, walled-up twin windows above the level of m12
    for ax, f, sg, c in BLIND: C.baie(CUT, ax, f, sg, c - 1.75, c + 1.75, 9.0, 0.6, 0.03)
    for c in GEMW: gem(CUT, 'X', XW, 1, c)
    # author, 6 Dec: a passage next to the joint with m12, to climb to the walkway in the tunnel. Ground door in the blind bay of the court face north of m12
    # (drawing of the kit towers, as on t2): corridor of 1 m, landing, flight of 14 steps into the dark
    c = DOOR; a, b = c - DGW / 2, c + DGW / 2; x0 = XW - 0.6 - 1.0
    dc = C.baie(CUT, 'X', XW, 1, a, b, DGS, 1.6, 0.03, pts=G.drop_arch(a, b, DGS, 8, 0.6))
    for p in dc.data.polygons:
        if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
    P = [(x0 + 0.05, 0.03), (x0 - 1.0, 0.03)]; R = ['walk']
    for k in range(14):
        x = x0 - 1.0 - 0.3 * k; P += [(x, 0.2 * (k + 1)), (x - 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
    P += [(x0 - 5.2, 6.1), (x0 + 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
    prism(CUT, 'volee_sol', 'Y', P, a, b, R, cap='bossage')
    # the exit, built in the tunnel frame (local X towards the court) and turned with the tunnel: bay of 0.6 m, cage with landing, 5 steps down along the wall, quarter turn, 6 steps into the dark
    a, b = EXIT - DHW / 2, EXIT + DHW / 2
    C.baie(CUT, 'X', HW, -1, a, b, DHS, 0.62, WY, pts=G.drop_arch(a, b, DHS, 8, 0.6)).data.transform(M)
    P = [(a - 0.05, WY), (a + 1.5, WY)]; R = ['walk']
    for k in range(5):
        y = a + 1.5 + 0.3 * (k + 1); P += [(y - 0.3, WY - 0.2 * (k + 1)), (y, WY - 0.2 * (k + 1))]; R += ['bossage', 'walk']
    P += [(a + 4.05, WY - 1.0), (a + 4.05, WY + 2.8), (a - 0.05, WY + 2.8)]; R += ['walk', 'bossage', 'noir', 'bossage']
    xb = HW + 0.6 + 1.9; prism(CUT, 'cage_escalier', 'X', P, HW + 0.6, xb, R, cap='bossage').data.transform(M)
    ZB = WY - 1.0; Q = [(xb - 0.05, ZB), (xb + 0.3, ZB)]; RQ = ['walk']
    for k in range(6):
        x = xb + 0.3 + 0.3 * k; Q += [(x, ZB - 0.2 * (k + 1)), (x + 0.3, ZB - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
    Q += [(xb + 2.1, ZB - 1.2 + 1.9), (xb - 0.05, ZB + 1.9)]; RQ += ['noir', 'noir', 'x']
    prism(CUT, 'descente', 'Y', Q, a + 3.0, a + 4.05, RQ, cap='bossage').data.transform(M)
    gem(CUT, 'Y', YN, -1, 14.7)
    def decor(bm):
        D = []; e = 0.15
        # band at the walkway level, all round, cut at the two mouths
        D.append(('corniche', open_box(bm, XE - e, XE, YN, YS, 14.75, 15.0, 'corniche', back='x1'))); D.append(('corniche', open_box(bm, XW, XW + e, YN, YS, 14.75, 15.0, 'corniche', back='x0')))
        for a, b in ((XE - e, MS - MW - 0.45), (MS + MW + 0.45, XW + e)): D.append(('corniche', open_box(bm, a, b, YS, YS + e, 14.75, 15.0, 'corniche', back='y0')))
        for a, b in ((XE - e, MN - MW - 0.45), (MN + MW + 0.45, XW + e)): D.append(('corniche', open_box(bm, a, b, YN - e, YN, 14.75, 15.0, 'corniche', back='y1')))
        # band on top of the battered base
        D.append(('corniche', open_box(bm, XE - e, XE, YN - e, YS + e, GH, GH + 0.25, 'corniche', back='x1')))
        D.append(('corniche', open_box(bm, XE - e, XGN, YN - e, YN, GH, GH + 0.25, 'corniche', back='y1'))); D.append(('corniche', open_box(bm, XE - e, XGS, YS, YS + e, GH, GH + 0.25, 'corniche', back='y0')))
        # string course on the free court faces, cut at the blind bays
        for y0_, y1_ in ((YN, -12.9 - 2.1), (-12.9 + 2.1, A12[0]), (A12[1], 12.4 - 2.1), (12.4 + 2.1, YS)): D.append(('cordon', open_box(bm, XW, XW + 0.12, y0_, y1_, 2.5, 2.8, 'cordon', back='x0')))
        for a, b in ((XNW, 14.7 - 2.1), (14.7 + 2.1, XW + 0.12)): D.append(('cordon', open_box(bm, a, b, YN - 0.12, YN, 2.5, 2.8, 'cordon', back='y1')))
        # spouts under the crown
        for y in (-12.0, 0.0, 12.0): D.append(('gargouille', open_box(bm, XE - OV - 0.6, XE - OV, y - 0.13, y + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x1')))
        for y in (-7.0, 7.0): D.append(('gargouille', open_box(bm, XW + OV, XW + OV + 0.6, y - 0.13, y + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x0')))
        for x in (-13.0, 0.0, 13.0):
            D.append(('gargouille', open_box(bm, x - 0.13, x + 0.13, YN - OV - 0.6, YN - OV, TOP - 0.3, TOP - 0.1, 'corniche', back='y1')))
            D.append(('gargouille', open_box(bm, x - 0.13, x + 0.13, YS + OV, YS + OV + 0.6, TOP - 0.3, TOP - 0.1, 'corniche', back='y0')))
        # archivolts of the two mouths (on the faces: the tunnel section stretched by 1 / cos)
        fw = 0.45
        for c, yf, s in ((MS, YS, 1), (MN, YN, -1)):
            inn = [(c - MW, WY)] + [(c + x / CT, z) for x, z in PA] + [(c + MW, WY)]
            out = [(c - MW - fw, WY)] + [(c + x / CT, z) for x, z in G.drop_arch(-HW - fw * CT, HW + fw * CT, PSP, 12, 0.6)] + [(c + MW + fw, WY)]
            D.append(('archivolte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), yf, yf + s * 0.12)))
        # frames of the blind bays and of the twin windows, sills
        for ax, f, sg, c in BLIND:
            inn, out = G.arch_points(c - 1.75, c + 1.75, 9.0, 12), G.arch_points(c - 2.1, c + 2.1, 9.0, 12)
            D.append(('archivolte', K.anneau(bm, inn, out, (lambda p, d: (d, p[0], p[1])) if ax == 'X' else (lambda p, d: (p[0], d, p[1])), f, f + sg * 0.12)))
        for ax, f, sg, c in [('X', XW, 1, c) for c in GEMW] + [('Y', YN, -1, 14.7)]:
            a, b, fr = c - 1.5, c + 1.5, 0.25
            inn = [(a, GS)] + G.drop_arch(a, b, GSP, 10, 0.6) + [(b, GS)]; out = [(a - fr, GS)] + G.drop_arch(a - fr, b + fr, GSP, 10, 0.6) + [(b + fr, GS)]
            D.append(('archivolte', K.anneau(bm, inn, out, (lambda p, d: (d, p[0], p[1])) if ax == 'X' else (lambda p, d: (p[0], d, p[1])), f, f + sg * 0.1)))
            if ax == 'X': D.append(('corniche', open_box(bm, f, f + 0.15, a - fr, b + fr, GS - 0.2, GS, 'corniche', back='x0')))
            else: D.append(('corniche', open_box(bm, a - fr, b + fr, f - 0.15, f, GS - 0.2, GS, 'corniche', back='y1')))
        a, b, fe = EXIT - DHW / 2, EXIT + DHW / 2, 0.3                  # frame of the exit, on the wall of the tunnel
        inn = [(a, WY)] + G.drop_arch(a, b, DHS, 8, 0.6) + [(b, WY)]; out = [(a - fe, WY)] + G.drop_arch(a - fe, b + fe, DHS, 8, 0.6) + [(b + fe, WY)]
        D.append(('archivolte_sortie', K.anneau(bm, inn, out, lambda p, d: tuple(M @ Vector((d, p[0], p[1]))), HW, HW - 0.12)))
        return D
    return body, decor
P1 = piece('piece01', b01, z_parapet_refs=(15.0, TOP), bossage_slices=(-10.08, 10.08, 20.16))
def joint(J):
    def f(tmp, ADD, CUT):
        body = para(tmp, 'bout', J, 11.0, WY, 'bossage', top='walk'); box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x'); return body, (lambda bm: [])
    return f
P2 = piece('piece02', joint(J2), bossage_slices=(10.08,)); P3 = piece('piece03', joint(J3), bossage_slices=(10.08,))
import kit2_bois as KB          # wooden leaves at the ground door, open at 90 degrees against the reveals (kit rule of 5 Dec)
MB = MC.copy(); MB.name = 'bois'; _ti = next(n_ for n_ in MB.node_tree.nodes if n_.type == 'TEX_IMAGE')
_ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
Bv = KB.Bois(); xd = XW - 0.6
for ya, yb in ((DOOR - DGW / 2 + 0.01, DOOR - DGW / 2 + 0.08), (DOOR + DGW / 2 - 0.08, DOOR + DGW / 2 - 0.01)):
    Bv.membre_y('vantail', [(xd - 0.10, 0.04), (xd - 1.00, 0.04), (xd - 1.00, DGS - 0.05), (xd - 0.10, DGS - 0.05)], ya, yb, (0, 0, 1), 0)
_ov = K.to_object(Bv.finir(), 'piece01_bois_portes', bpy.data.collections['piece01'], [MB]); print('door leaves', K.cg.stats(_ov.data))
n = C.chains('piece01', MA, [((XE, YS), -1, 1, GH + 0.25), ((XE, YN), -1, -1, GH + 0.25), ((XW, YS), 1, 1, 17.0), ((XW, YN), 1, -1, 2.8)], SLAB - 0.7); print('chains: faces', n)
json.dump(C.LOOPS, open(f'{CF.W}/citadel_t1_loops.json', 'w'))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

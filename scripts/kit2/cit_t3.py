# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, tower t3 (pilot), rebuilt with the kit rules (docs 21 to 21j). LOD 0, intact state.
piece01 = the tower; piece02 / piece03 = the two 2 m joint tiles of the landing where the walkways of m3b and m4 arrive (same place as in the draft tech).
Author's decision of 6 Dec: the centre of the tower is a court AT THE WALKWAY LEVEL (15 m), open towards the landing where the two
walkways meet; walls 4 m thick around it rise to 24 m with pointed arcades on the court side; a small stair (decor, not playable)
climbs to the top of the walls; one corner block is 4.5 m higher (decor) and the outer faces carry brattices on corbels.
Footprint, wall thickness and levels come from the draft tech file (jerusalem_citadel_fort_t3_tech.cs2.parsed).
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: python cit_t3.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
import cit_lib as C          # shared pillar of the machicolations (rule of 7 Dec)
from gh2_build import prism, box, open_box, RI
from mathutils import Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
XE, XW, YS, YN = -7.55, 10.05, 9.25, -13.25      # outer faces: east, west, south, north (of the high block)
YL, XL, XLW = -4.25, -0.356, 8.65                # limit body / landing, west face of the high block, west edge of the landing
TW = 4.0; CX0, CX1, CY1 = XE + TW, XW - TW, YS - TW      # court: X CX0..CX1, Y YL..CY1
FOUND, WY, SLAB, TOP, BTOP, OV = -18.0, 15.0, 23.0, 24.0, 28.5, 0.35
MH, MT = 1.5, 0.6                                # merlons: height, thickness
NOP, NSP, NDP = 3.0, 18.6, 2.5                   # court arcades: opening, springing, depth of the bays
SW_, SR = 1.1, 0.25                              # decor stair: width, rise = going (36 steps, 45 degrees)
BZ0, BZ1, BW, BPR = 18.6, 21.0, 2.6, 1.1         # brattices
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
def socle(col):
    """battered plinth along the outer faces only (north of the block, east, south, west): vertical from the foundation to 0 at +0.6 m,
    then a batter up to the face at 2.5 m. No plinth on the two edges that face the landing."""
    P = [(XL, YN), (XE, YN), (XE, YS), (XW, YS), (XW, YL), (XL, YL)]; A = [1, 1, 1, 1, 0, 0]; n = len(P); p = 0.6
    def nrm(i):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; d = Vector((x1 - x0, y1 - y0)).normalized(); return Vector((d.y, -d.x))
    cx = sum(q[0] for q in P) / n; cy = sum(q[1] for q in P) / n
    N = [nrm(i) for i in range(n)]
    if N[0].dot(Vector((P[0][0] + P[1][0], P[0][1] + P[1][1])) / 2 - Vector((cx, cy))) < 0: N = [-v for v in N]
    def off(i, a): v = Vector(P[i]) + a * (A[i - 1] * N[i - 1] + A[i] * N[i]); return (v.x, v.y)
    bm = bmesh.new(); L = [(FOUND, p), (0.0, p), (2.5, 0.0)]
    V = [[bm.verts.new((*off(i, a), z)) for i in range(n)] for z, a in L]
    for k in range(2):
        for i in range(n): bm.faces.new((V[k][i], V[k][(i + 1) % n], V[k + 1][(i + 1) % n], V[k + 1][i])).material_index = RI['fond']
    bm.faces.new(V[0][::-1]).material_index = RI['x']; bm.faces.new(V[2]).material_index = RI['x']
    return G.new_obj('socle', bm, col)
def consoles(col, axis, f, sg, a0, a1, zt):
    """corbels under an overhang: face at (axis = f), outward sign sg, along the other axis from a0 to a1, top at zt"""
    k = 0
    while True:
        t = a0 + 0.35 + k * 1.1
        if t > a1 - 0.3: break
        C.corbeau(col, 'X' if axis == 'Y' else 'Y', sg, f, OV - 0.02, zt + 0.02, 0.72, t - 0.14, t + 0.14); k += 1          # rounded corbel, rule of 8 Dec (cit_lib.corbeau)
def rang(a0, a1):
    n = max(1, int(round((a1 - a0) / 2.4))); w = (a1 - a0) / n
    return [(a0 + k * w + 0.5, a0 + (k + 1) * w - 0.5) for k in range(n)]
def merlons(ADD, CUT, axis, a0, a1, t0, t1, z):
    """row of merlons along 'axis' from a0 to a1, t0..t1 across; loops cut through"""
    for a, b in rang(a0, a1):
        m = (a + b) / 2
        if axis == 'X':
            box(ADD, 'merlon_t', a, b, t0, t1, z - 0.05, z + MH, 'parapet'); box(CUT, 'archere_t', m - 0.06, m + 0.06, t0 - 0.2, t1 + 0.2, z + 0.3, z + 1.1, 'parapet')
        else:
            box(ADD, 'merlon_t', t0, t1, a, b, z - 0.05, z + MH, 'parapet'); box(CUT, 'archere_t', t0 - 0.2, t1 + 0.2, m - 0.06, m + 0.06, z + 0.3, z + 1.1, 'parapet')
def coin(ADD, x, y, z): box(ADD, 'merlon_angle', x, x + 1.0, y, y + 1.0, z - 0.05, z + MH, 'parapet')
def slit(CUT, axis, f, sg, c, z0, z1, D=0.35):
    lo, hi = sorted((f - sg * D, f + sg * 0.1))
    if axis == 'Y': box(CUT, 'meurtriere', c - 0.07, c + 0.07, lo, hi, z0, z1, 'noir')
    else: box(CUT, 'meurtriere', lo, hi, c - 0.07, c + 0.07, z0, z1, 'noir')
def breteche(ADD, CUT, axis, f, sg, c):
    """box brattice on 3 corbels, lean-to stone roof, 2 darkened loops (same as the kit tower)"""
    x0, x1 = c - BW / 2, c + BW / 2; o = f + sg * BPR; lo, hi = sorted((f - sg * 0.1, o)); ax = 'X' if axis == 'Y' else 'Y'
    if axis == 'Y': box(ADD, 'breteche', x0, x1, lo, hi, BZ0, BZ1, 'bossage')
    else: box(ADD, 'breteche', lo, hi, x0, x1, BZ0, BZ1, 'bossage')
    prism(ADD, 'toit_breteche', ax, [(o + sg * 0.12, BZ1 - 0.02), (o + sg * 0.12, BZ1 + 0.2), (f - sg * 0.1, BZ1 + 0.7), (f - sg * 0.1, BZ1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche')
    for k in range(3):          # pillars with rounded steps: rule for every machicolation of the citadel (cit_lib.pilier); before: cit_t3_v_consoles_triangle.py
        t = x0 + 0.2 + (BW - 0.4) * k / 2; C.pilier(ADD, ax, sg, f, BPR, BZ0 + 0.02, 1.0, t - 0.16, t + 0.16, name='console_b')
    for k in range(2):
        t = x0 + BW * (k + 1) / 3; lo, hi = sorted((o - sg * 0.35, o + sg * 0.1))
        if axis == 'Y': box(CUT, 'meurtriere_b', t - 0.07, t + 0.07, lo, hi, BZ0 + 0.5, BZ1 - 0.4, 'noir')
        else: box(CUT, 'meurtriere_b', lo, hi, t - 0.07, t + 0.07, BZ0 + 0.5, BZ1 - 0.4, 'noir')
def baie(CUT, axis, f, sg, a, b, spring, depth, zb, back='bossage', pts=None):
    """pointed bay cut into a face: opening a..b along the face, 'depth' into the wall (sg = outward sign of the face)"""
    ap = pts or G.arch_points(a, b, spring, 12); lo, hi = sorted((f + sg * 0.05, f - sg * depth))
    prof = [(a, zb), (b, zb)] + ap[::-1]; roles = ['x', 'bossage'] + ['voute'] * (len(ap) - 1) + ['bossage']
    return prism(CUT, 'baie', 'Y' if axis == 'Y' else 'X', prof, lo, hi, roles, cap=back)
SB = [(-2.1, 0.9), (2.4, 5.4)]                   # bays of the south wall (X)
WB = [(-3.4, -0.4), (1.4, 4.4)]                  # bays of the west wall (Y)
BC = {'E': 2.5, 'S': 1.25, 'W': 2.5}             # centre of the brattice on each outer face
YT = CY1 - 36 * SR                               # top of the stair flight (Y)
# joint tiles (X0, X1, Y0, Y1): piece02 towards m3b (north edge of the landing), piece03 towards m4 (west edge, against the parapet of m4)
JT = {'piece02': (XL, 2.14, YN, YN + 2.0), 'piece03': (XLW - 2.0, XLW, YL - 2.4, YL)}
def b01(tmp, ADD, CUT):
    # mass up to the walkway level: body + landing in one prism, top = walking surface
    body = prism(tmp, 'masse', 'Z', [(XLW, YN), (XE, YN), (XE, YS), (XW, YS), (XW, YL), (XLW, YL)], FOUND, WY, 'bossage', cap='bossage')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['walk']
    socle(ADD)
    box(CUT, 'siege_02', JT['piece02'][0], JT['piece02'][1], JT['piece02'][2] - 0.5, JT['piece02'][3], 11.0, 16.0, 'bossage', top='dessus')
    box(CUT, 'siege_03', JT['piece03'][0], JT['piece03'][1] + 0.5, JT['piece03'][2], JT['piece03'][3], 11.0, 16.0, 'bossage', top='dessus')
    # walls around the court (15 -> 23) and their crown (23 -> 24, overhang on the outer faces only)
    box(ADD, 'mur_est', XE, CX0, YL - 0.1, YS, WY - 0.05, SLAB, 'bossage')
    box(ADD, 'mur_sud', XE, XW, CY1, YS, WY - 0.05, SLAB, 'bossage')
    box(ADD, 'mur_ouest', CX1, XW, YL, YS, WY - 0.05, SLAB, 'bossage')
    box(ADD, 'couronne_est', XE - OV, CX0, YL - 0.1, YS + OV, SLAB - 0.02, TOP, 'corniche', top='walk')
    box(ADD, 'couronne_sud', XE - OV, XW + OV, CY1, YS + OV, SLAB - 0.02, TOP, 'corniche', top='walk')
    box(ADD, 'couronne_ouest', CX1, XW + OV, YL, YS + OV, SLAB - 0.02, TOP, 'corniche', top='walk')
    # high corner block (decor): 4.5 m above the walls, its own crown and merlons; the band of the crown runs on around it
    box(ADD, 'bloc', XE, XL, YN, YL, WY - 0.05, BTOP - 1.0, 'bossage')
    box(ADD, 'couronne_bloc', XE - OV, XL + OV, YN - OV, YL + OV, BTOP - 1.02, BTOP, 'corniche', top='walk')
    box(ADD, 'bandeau_bloc_e', XE - OV, XE + 0.1, YN - OV, YL, SLAB - 0.02, TOP, 'corniche')
    box(ADD, 'bandeau_bloc_n', XE - OV, XL, YN - OV, YN + 0.1, SLAB - 0.02, TOP, 'corniche')
    # corbels
    consoles(ADD, 'X', XE, -1, YL, YS, SLAB); consoles(ADD, 'Y', YS, 1, XE, XW, SLAB); consoles(ADD, 'X', XW, 1, YL, YS, SLAB)
    consoles(ADD, 'X', XE, -1, YN, YL, SLAB); consoles(ADD, 'Y', YN, -1, XE, XL, SLAB)
    consoles(ADD, 'X', XE, -1, YN, YL, BTOP - 1.0); consoles(ADD, 'Y', YN, -1, XE, XL, BTOP - 1.0)
    consoles(ADD, 'X', XL, 1, YN, YL, BTOP - 1.0); consoles(ADD, 'Y', YL, 1, XE, XL, BTOP - 1.0)
    # merlons of the walls (outer edges and the end of the west wall above the landing)
    merlons(ADD, CUT, 'Y', YL + OV, YS + OV - 1.0, XE - OV, XE - OV + MT, TOP)
    merlons(ADD, CUT, 'X', XE - OV + 1.0, XW + OV - 1.0, YS + OV - MT, YS + OV, TOP)
    merlons(ADD, CUT, 'Y', YL + 1.0, YS + OV - 1.0, XW + OV - MT, XW + OV, TOP)
    merlons(ADD, CUT, 'X', CX1, XW + OV - 1.0, YL, YL + MT, TOP)
    coin(ADD, XE - OV, YS + OV - 1.0, TOP); coin(ADD, XW + OV - 1.0, YS + OV - 1.0, TOP); coin(ADD, XW + OV - 1.0, YL, TOP)
    # merlons of the block
    bx0, bx1, by0, by1 = XE - OV, XL + OV, YN - OV, YL + OV
    merlons(ADD, CUT, 'X', bx0 + 1.0, bx1 - 1.0, by0, by0 + MT, BTOP); merlons(ADD, CUT, 'X', bx0 + 1.0, bx1 - 1.0, by1 - MT, by1, BTOP)
    merlons(ADD, CUT, 'Y', by0 + 1.0, by1 - 1.0, bx0, bx0 + MT, BTOP); merlons(ADD, CUT, 'Y', by0 + 1.0, by1 - 1.0, bx1 - MT, bx1, BTOP)
    for cx in (bx0, bx1 - 1.0):
        for cy in (by0, by1 - 1.0): coin(ADD, cx, cy, BTOP)
    # brattices on corbels and darkened loops on the outer faces
    breteche(ADD, CUT, 'X', XE, -1, BC['E']); breteche(ADD, CUT, 'Y', YS, 1, BC['S']); breteche(ADD, CUT, 'X', XW, 1, BC['W'])
    for d in (-3.6, 3.6):
        slit(CUT, 'X', XE, -1, BC['E'] + d, 17.5, 19.0); slit(CUT, 'Y', YS, 1, BC['S'] + d * 1.6, 17.5, 19.0); slit(CUT, 'X', XW, 1, BC['W'] + d, 17.5, 19.0)
    # author, 6 Dec: not too many loops. 14 with the brattices (kit towers: 13 or 14 emitters); before: 20 (a low row at 8 m and a second level on the block)
    slit(CUT, 'X', XE, -1, (YN + YL) / 2, 25.2, 26.7); slit(CUT, 'Y', YN, -1, (XE + XL) / 2, 25.2, 26.7)
    # court arcades: two bays in the south wall, two in the west wall (decor: the bays are not part of the platform)
    for a, b in SB: baie(CUT, 'Y', CY1, -1, a, b, NSP, NDP, WY + 0.03)
    for a, b in WB: baie(CUT, 'X', CX1, -1, a, b, NSP, NDP, WY + 0.03)
    # blind bay on the face of the block towards the landing, small doors (darkened) at the court level and at the top of the stair
    baie(CUT, 'X', XL, 1, (YN + YL) / 2 - NOP / 2, (YN + YL) / 2 + NOP / 2, NSP, 1.2, WY + 0.03)
    baie(CUT, 'Y', YL, 1, -2.25, -0.85, 16.6, 0.7, WY + 0.03, back='noir', pts=G.drop_arch(-2.25, -0.85, 16.6, 8, 0.6))
    # author, 6 Dec (12:25): the decor stair against the east wall is removed (version kept: cit_t3_v_avec_escalier.py), with its relieving arch and the small door at its top
    def decor(bm):
        Dc = []
        # string course at 2.5 m and band at the walkway level on the outer faces
        for z0, z1, r, e in ((2.5, 2.8, 'cordon', 0.12), (14.75, 15.0, 'corniche', 0.15)):
            Dc.append((r, open_box(bm, XE - e, XE, YN, YS, z0, z1, r, back='x1')))
            Dc.append((r, open_box(bm, XE - e, XW + e, YS, YS + e, z0, z1, r, back='y0')))
            Dc.append((r, open_box(bm, XW, XW + e, YL, YS, z0, z1, r, back='x0')))
            Dc.append((r, open_box(bm, XE - e, XL, YN - e, YN, z0, z1, r, back='y1')))
        # stone spouts draining the top of the walls, two per outer face, either side of the brattice
        for d in (-4.6, 4.6):
            Dc.append(('gargouille', open_box(bm, XE - OV - 0.6, XE - OV, BC['E'] + d - 0.13, BC['E'] + d + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x1')))
            Dc.append(('gargouille', open_box(bm, BC['S'] + d - 0.13, BC['S'] + d + 0.13, YS + OV, YS + OV + 0.6, TOP - 0.3, TOP - 0.1, 'corniche', back='y0')))
            Dc.append(('gargouille', open_box(bm, XW + OV, XW + OV + 0.6, BC['W'] + d - 0.13, BC['W'] + d + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x0')))
        # arch rings of the court bays and of the blind bay
        fw = 0.35
        def ring(a, b, sp, to3d, wall, face):
            inn = G.arch_points(a, b, sp, 12); out = G.arch_points(a - fw, b + fw, sp, 12)
            Dc.append(('archivolte', K.anneau(bm, inn, out, to3d, wall, face)))
        for a, b in SB: ring(a, b, NSP, lambda p, d: (p[0], d, p[1]), CY1, CY1 - 0.12)
        for a, b in WB: ring(a, b, NSP, lambda p, d: (d, p[0], p[1]), CX1, CX1 - 0.12)
        m = (YN + YL) / 2; ring(m - NOP / 2, m + NOP / 2, NSP, lambda p, d: (d, p[0], p[1]), XL, XL + 0.12)
        return Dc
    return body, decor
P1 = piece('piece01', b01, z_parapet_refs=(15.0, TOP, BTOP), bossage_slices=(-10.08, 10.08, 20.16))
def joint(nm):
    def b(tmp, ADD, CUT):
        x0, x1, y0, y1 = JT[nm]; body = box(tmp, 'bout', x0, x1, y0, y1, 11.0, WY, 'bossage', top='walk')
        box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x'); return body, (lambda bm: [])
    return b
P2 = piece('piece02', joint('piece02'), bossage_slices=(10.08,)); P3 = piece('piece03', joint('piece03'), bossage_slices=(10.08,))
# ---- corner chains (overlay P9) on the three outer corners, from the string course (2.8) to under the corbels (22.3)
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.012; WCH = 1.2; ZC = SLAB - 0.7
def bande(corner, d_along, n_out, gauche, k_var):
    cx, cy = corner; z = 2.8
    while z < ZC - 1e-6:
        k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, ZC); var = (k + k_var) % 2
        o = Vector((cx + n_out[0] * EPS, cy + n_out[1] * EPS, 0)); a = Vector((d_along[0], d_along[1], 0)) * WCH
        q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(Vector((n_out[0], n_out[1], 0))) < 0: f.normal_flip()
        for l in f.loops:
            p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
            px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
            l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
        z = z1
for (cx, cy), sx, sy in (((XE, YS), -1, 1), ((XW, YS), 1, 1), ((XE, YN), -1, -1)):
    fg = sx * sy > 0; kv = (0 if sx > 0 else 1) + (0 if sy > 0 else 1)
    bande((cx, cy), (0, -sy), (sx, 0), fg, kv); bande((cx, cy), (-sx, 0), (0, sy), not fg, kv)
me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); nch = len(bm.faces); bm.free(); me.materials.append(MA)
oc = bpy.data.objects.new('piece01_chaine', me); bpy.data.collections['piece01'].objects.link(oc); print('chains: faces', nch)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

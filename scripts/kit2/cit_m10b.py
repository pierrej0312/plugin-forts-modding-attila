# -*- coding: utf-8 -*-
"""Citadel of Jerusalem: wall m10b, ONE L-shaped building (author's choice, 6 Dec). LOD 0, intact state.
Footprint read in the draft tech file (hard outline of jerusalem_citadel_fort_m10b_tech.cs2.parsed) and put in the kit frame of its long pan:
long pan along x (court face from x game -15.494 to 15.494, outer face at z -0.1, court face at z 9.3), then the wall turns by 92.4 degrees
at the low x end and runs 10.6 m (court side) to the face of tower T1. Outer side = outside of the L. Same section, parapet, merlons, string course,
cornices, spouts and arcades as the kit wall with arcades. End pieces: piece03 at the high x end of the long pan, piece02 at the end of the return.
The body is ONE prism (no union of two walls); what belongs to the return is built in its own kit frame and moved by M2.
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_m10b python cit_m10b.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
HF = CF.CFG['half']; OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
BAY, ASP, AFOND, ARW, AIH = 5.5, 8.0, -3.15, 0.35, 0.25
# return: kit frame of its own. Game: origin O2, x' axis ex2 (from T1 towards the corner), z' axis ez2 (towards the court). E and D are the two ends of its court face.
E_, D_ = (-15.494, 9.3), (-15.047, 19.911); L2 = math.hypot(D_[0] - E_[0], D_[1] - E_[1]); ex2 = ((E_[0] - D_[0]) / L2, (E_[1] - D_[1]) / L2); ez2 = (-ex2[1], ex2[0])
O2 = (E_[0] - 9.3 * ez2[0], E_[1] - 9.3 * ez2[1]); R2 = 10.7            # the return is built 10.7 m long: its end is cut askew by the face of T1 (10.62 m on the court side), the rest is inside the tower
M2 = Matrix(((ex2[0], ez2[0], 0, -O2[0]), (ex2[1], ez2[1], 0, -O2[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
def w2(x2, y2): v = M2 @ Vector((x2, y2, 0)); return (v.x, v.y)
XB2 = (OZ + O2[1] - OZ * ez2[1]) / ex2[1]                                 # outer corner: where the outer face of the return (Y2 = OZ) meets the outer face of the long pan (Y = OZ)
XC = w2(XB2, OZ)[0]                                                       # Blender X of the outer corner
POLY = [(-HF, CI), (HF, CI), w2(R2, CI), w2(R2, OZ), w2(XB2, OZ), (-HF, OZ)]
print('outer corner X', round(XC, 3), 'XB2', round(XB2, 3), 'return axis', [round(v, 4) for v in ex2], 'polygon', [(round(a, 2), round(b, 2)) for a, b in POLY])
def bays(a, b):
    n = max(1, int(round((b - a - 3.0) / (BAY + 3.0)))); pier = (b - a - n * BAY) / (n + 1)
    return [(a + pier + k * (BAY + pier), a + pier + k * (BAY + pier) + BAY) for k in range(n)]
AB1 = bays(-HF, HF); AB2 = bays(0.0, L2)
print('bays long pan', len(AB1), 'return', len(AB2))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def moved(col, fn):
    """runs fn (which adds objects to col, built in the frame of the return) and moves what it added by M2"""
    before = set(col.objects); fn()
    for o in col.objects:
        if o not in before: o.data.transform(M2); o.data.update()
def merlons(col, cut, x0, x1, bahut=None):
    b0, b1 = bahut or (x0, x1)
    box(col, 'bahut', b0, b1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        if c - a < 0.4: continue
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
def socle(col):
    """battered plinth along the two outer faces, mitred at the outer corner: vertical at +1.9 m from the foundation to 0, batter up to the face at 2.5 m"""
    n = len(POLY); A = [0, 0, 0, 1, 1, 0]; p = 1.9          # edges 3 (end of the return -> corner) and 4 (corner -> end of the long pan) are the outer faces
    def nrm(i):
        (x0, y0), (x1, y1) = POLY[i], POLY[(i + 1) % n]; d = Vector((x1 - x0, y1 - y0)).normalized(); return Vector((d.y, -d.x))
    N = [nrm(i) for i in range(n)]
    if N[4].y < 0: N = [-v for v in N]                       # outer normal of the long pan is +Y
    def off(i, a):
        na, nb = A[i - 1] * N[i - 1], A[i] * N[i]
        if A[i - 1] and A[i]: m = (na + nb); m = m / (1.0 + na.dot(nb)); v = Vector(POLY[i]) + a * m      # true mitre at the outer corner
        else:                                                                                              # end of an outer face: slide along the neighbouring edge
            k = i if A[i] else i - 1; o = N[k]; e = (Vector(POLY[i]) - Vector(POLY[i - 1 if A[i] else (i + 1) % n])).normalized()
            v = Vector(POLY[i]) + (a / max(0.2, abs(o.dot(e))) * e * (1 if o.dot(e) > 0 else -1) if abs(o.dot(e)) > 0.2 else a * o)
        return (v.x, v.y)
    idx = [3, 4, 5]                                         # the plinth is a strip along the outer faces only
    bm = bmesh.new(); L = [(FOUND, p), (0.0, p), (2.5, 0.0)]
    V = [[bm.verts.new((*off(i, a), z)) for i in idx] for z, a in L]; W = [bm.verts.new((*POLY[i], z)) for i in idx for z in (FOUND,)]; T = [bm.verts.new((*POLY[i], 2.5)) for i in idx]
    for k in range(2):
        for j in range(2): bm.faces.new((V[k][j], V[k][j + 1], V[k + 1][j + 1], V[k + 1][j])).material_index = RI['fond']
    for j in range(2):
        bm.faces.new((W[j], W[j + 1], V[0][j + 1], V[0][j])).material_index = RI['x']                     # bottom
        bm.faces.new((W[j + 1], W[j], T[j], T[j + 1])).material_index = RI['x']                           # back, inside the wall
    for j in (0, 2): bm.faces.new((W[j], V[0][j], V[1][j], V[2][j])).material_index = RI['fond']           # two end caps (V[2] = T on the face)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return G.new_obj('socle', bm, col)
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'mur', 'Z', POLY, FOUND, WY, 'courtine', cap='courtine')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['walk']
    socle(ADD)
    # long pan: parapet from the end piece to the outer corner, court kerb, arcades, seat of the end piece (piece03)
    merlons(ADD, CUT, -HF + 2.0, XC)
    box(ADD, 'rebord', -HF, HF, CI, LIP, WY - 0.05, 15.2, 'parapet')
    box(CUT, 'siege_bout', -HF - 0.5, -HF + 2.0, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus')
    for a, b in AB1: G.arch_cut(CUT, 'arcade', a, b, ASP, -2.1, CI - 0.2, AFOND, G.arch_points(a, b, ASP, 12), 'courtine', 'courtine')
    # return (built in its own frame, then moved): parapet from the back of the long pan's parapet to its end piece (piece02), kerb, one arcade, seat of the end piece
    moved(ADD, lambda: merlons(ADD, tmp_cut[0], XB2 - PI_ + OZ, R2 - 2.0))
    for o in list(tmp_cut[0].objects): o.data.transform(M2); CUT.objects.link(o); tmp_cut[0].objects.unlink(o)
    moved(ADD, lambda: box(ADD, 'rebord', 0.3, R2, CI, LIP, WY - 0.05, 15.2, 'parapet'))
    moved(CUT, lambda: box(CUT, 'siege_bout', R2 - 2.0, R2 + 0.5, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus'))
    for a, b in AB2: moved(CUT, lambda: G.arch_cut(CUT, 'arcade', a, b, ASP, -2.1, CI - 0.2, AFOND, G.arch_points(a, b, ASP, 12), 'courtine', 'courtine'))
    def decor(bm):
        D = []
        def add(nom, fs, M=None):
            if M is not None:
                for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
            D.append((nom, fs))
        def run(x0, x1, c0, c1, bl, M=None):
            """decor of one pan: string course and cornice outside from x0 to x1, cornice on the court side from c0 to c1, arch rings and imposts, spouts"""
            add('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False), M)
            add('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False), M)
            add('corniche_ville', open_box(bm, c0, c1, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False), M)
            for a, b in bl:
                ap = G.arch_points(a, b, ASP, 12); op = G.arch_points(a - ARW, b + ARW, ASP, 12)
                add('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), CI, CI - 0.06), M)
                for ia, ib in ((a - 0.6, a), (b, b + 0.6)): add('imposte', open_box(bm, ia, ib, CI - 0.08, CI, ASP - AIH, ASP, 'cordon', back='y1'), M)
            gx = math.ceil((x0 + 1.0 - 4.0) / 8.0) * 8.0 + 4.0
            while gx < x1 - 1.0:
                add('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'), M); gx += 8.0
        run(-HF, XC + 0.15, -HF, HF + 0.15, AB1)
        run(XB2 - 0.15, R2, 0.15, R2, AB2, M2)
        return D
    return body, decor
tmp_cut = [bpy.data.collections.new('cut_tmp')]; sc.collection.children.link(tmp_cut[0])
def bout(x0, x1, M=None):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1)
        if M is not None:
            for o in [body] + list(ADD.objects) + list(CUT.objects): o.data.transform(M); o.data.update()
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01); P2 = piece('piece02', bout(R2 - 2.0, R2, M2)); P3 = piece('piece03', bout(-HF, -HF + 2.0))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

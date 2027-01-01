# -*- coding: utf-8 -*-
"""Gate elbow near the citadel of Jerusalem (author, 23 Dec 2026: 'une seule piece avec escalier pour monter', 'indestructible', 'le coin de la meme inclinaison
que la porte'). One state. Geometry in coude_geo.py (kit wall section; since 23 Dec 14 h a right angle, the gateway being back on the grid at 135 degrees).
City side: one straight flight of 60 steps (18.6 m, 5 m wide, 38.9 degrees) from the ground to a landing at 15 m, guard wall on its open side.
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=coude python cit_coude.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C, coude_geo as Q
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
WY, FOUND, SILL, MTOP, PT = Q.WY, Q.FOUND, Q.SILL, Q.MTOP, Q.PT
CAPH, CAPO = 0.14, 0.04          # merlon caps of the kit walls (straight2.py)
ARW, AIH = 0.35, 0.25             # ring of voussoirs and imposts of the kit arcades
# blind arcade under the flight (u = distance from the foot): (u0, u1, springing); equilateral pointed arches that grow with the flight, niches 0.6 m deep
ARCS = [(4.2, 7.2, 1.2), (8.2, 12.4, 3.6), (13.4, 18.2, 7.4)] if os.environ.get('ARCS', '1') == '1' else []
TAL = [(FOUND, 1.9), (0.0, 1.9), (2.5, 0.0)]          # battered base of the kit walls
def b(p): return Vector((-p[0], -p[1]))
P = [b(p) for p in Q.POLY]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
REV = area(P) < 0
if REV: P = P[::-1]
N = len(P); NAMES = ['P0', 'PK', 'E0', 'E1', 'X1', 'P5']; NAMES = NAMES[::-1] if REV else NAMES
def idx(a, c): return next(i for i in range(N) if {NAMES[i], NAMES[(i + 1) % N]} == {a, c})
T = [(P[(i + 1) % N] - P[i]).normalized() for i in range(N)]; INN = [Vector((-t.y, t.x)) for t in T]; LEN = [(P[(i + 1) % N] - P[i]).length for i in range(N)]
MAT = [Matrix(((T[i].x, INN[i].x, 0, P[i].x), (T[i].y, INN[i].y, 0, P[i].y), (0, 0, 1, 0), (0, 0, 0, 1))) for i in range(N)]
TURN = [math.atan2(T[i - 1].x * T[i].y - T[i - 1].y * T[i].x, T[i - 1].dot(T[i])) for i in range(N)]          # at vertex i, > 0 = convex
F1, F2, FC, FV = idx('P0', 'PK'), idx('PK', 'E0'), idx('E1', 'X1'), idx('X1', 'P5')          # outer faces of branch 1 and 2, court face, city face
print('faces', {NAMES[i] + '-' + NAMES[(i + 1) % N]: round(LEN[i], 3) for i in range(N)}, 'turns', [round(math.degrees(t), 1) for t in TURN], 'reversed', REV)
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def moved(cols, M, fn):
    before = {o for c in cols for o in c.objects}; fn()
    for c in cols:
        for o in c.objects:
            if o not in before: o.data.transform(M); o.data.update()
def ext(i, end):          # lengthening of an inner strip of depth PT of face i at its start (0) or end (1) where the next outer face carries one too (concave corner)
    v = (i + 1) % N if end else i; return max(0.0, -PT * math.tan(TURN[v] / 2)) + 0.02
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
    # the footprint is concave at the bend: two convex prisms that share the section PK-X1 (one concave prism lost a triangle of its top, 23 Dec)
    iK, iX = NAMES.index('PK'), NAMES.index('X1'); A_ = []; B_ = []; i = iK
    while True:
        B_.append(tuple(P[i]))
        if i == iX: break
        i = (i + 1) % N
    while True:
        A_.append(tuple(P[i]))
        if i == iK: break
        i = (i + 1) % N
    body = prism(tmp, 'corps', 'Z', A_, FOUND, WY, 'courtine', cap='walk'); prism(ADD, 'corps2', 'Z', B_, FOUND, WY, 'courtine', cap='walk')
    # battered base along the two outer faces, mitred at the bend
    run = [F1, F2] if (F1 + 1) % N == F2 else [F2, F1]; pts = [tuple(P[run[0]]), tuple(P[run[1]]), tuple(P[(run[1] + 1) % N])]
    C.strip(ADD, pts, TAL, 'fond')
    # parapets with merlons (3 m) and crenels (1 m) on the two outer faces
    for i in (F1, F2):
        e0 = ext(i, 0) if ((i - 1) % N in (F1, F2)) else 0.0; e1 = ext(i, 1) if ((i + 1) % N in (F1, F2)) else 0.0
        def par(i=i, e0=e0, e1=e1):
            # kit parapet (straight2.merlons): low wall up to the sill, merlons with a cap (height varies by a few cm), crenels of 1 m every 4 m, a slit in the whole merlons
            a0, a1 = -e0, LEN[i] + e1; box(ADD, 'bahut', a0, a1, 0.0, PT, WY - 0.05, SILL, 'parapet'); cr = []; k = 0
            while True:
                c = 2.0 + 4.0 * k; k += 1
                if c + 0.5 > LEN[i] - 1.2: break
                if c - 0.5 >= 1.2: cr.append(c)
            xs = [a0] + [v for c in cr for v in (c - 0.5, c + 0.5)] + [a1]
            for a, c in zip(xs[0::2], xs[1::2]):
                cs, ce = (a == a0 and e0 > 0), (c == a1 and e1 > 0); corner = cs or ce          # the merlon of the bend: same height on both faces
                top = MTOP if corner else MTOP + random.Random(1212 + 1000 * i + int(a * 100)).uniform(-1, 1) * 0.06
                box(ADD, 'merlon', a, c, 0.0, PT, SILL - 0.05, top - CAPH + 0.01, 'parapet')
                box(ADD, 'chaperon', a - (CAPO if (a > a0 or cs) else 0.0), c + (CAPO if (c < a1 or ce) else 0.0), -CAPO, PT + CAPO, top - CAPH, top, 'parapet')
                xm = (a + 2.0 if ce else c - 2.0) if corner else (a + c) / 2
                if (c - a) > 2.0 and (not corner or (c - a) - (e0 if cs else e1) > 3.2): box(CUT, 'archere', xm - 0.06, xm + 0.06, -0.2, PT + 0.2, 16.15, 16.6, 'parapet')
        moved((ADD, CUT), MAT[i], par)
    # kerbs, 0.2 m high as on the kit walls (author, 23 Dec: the first one, 0.9 m, was too high): court face (whole length), city face above the flight (the landing is the way in)
    def kerb_c(): box(ADD, 'rebord', 0.0, LEN[FC], 0.0, 0.3, WY - 0.05, 15.2, 'parapet')
    moved((ADD,), MAT[FC], kerb_c)
    xa = (b((Q.S1, Q.CI)) - P[FV]).dot(T[FV]); xb = (b((Q.X0, Q.CI)) - P[FV]).dot(T[FV]); xa, xb = sorted((xa, xb))
    def kerb_v(): box(ADD, 'rebord', xa, xb, 0.0, 0.3, WY - 0.05, 15.2, 'parapet')
    moved((ADD,), MAT[FV], kerb_v)
    # flight on the city side: step k has its top at RISE k - RISE / 2 (the tech slope passes at mid-tread); u = distance from the foot, Blender X = XF - u
    XF = -Q.S0; YW = -Q.CI; YC = -(Q.CI + Q.SW); XT = -Q.S1; XLB = -Q.XL
    Pf = [(0.0, FOUND)]; R = []
    for k in range(1, Q.NST + 1):
        t = Q.RISE * k - Q.RISE / 2; Pf += [((k - 1) * Q.TR, t), (k * Q.TR, t)]; R += ['courtine', 'walk']
    Pf += [(Q.NST * Q.TR, FOUND)]; R += ['courtine', 'x']; n = len(Pf)
    P2 = [(XF - u, z) for u, z in Pf][::-1]; R2 = [R[n - 2 - i] for i in range(n - 1)] + [R[n - 1]]
    prism(ADD, 'volee', 'Y', P2, YC, YW + 0.05, R2, cap='courtine')
    prism(ADD, 'palier', 'Z', [(XLB, YC), (XT + 0.02, YC), (XT + 0.02, YW + 0.05), (XLB, YW + 0.05)], FOUND, WY, 'courtine', cap='walk')
    rail = [(XT, FOUND), (XT, WY + Q.RH), (XF, Q.RH), (XF, FOUND)]
    prism(ADD, 'garde_corps', 'Y', rail, YC - Q.RT, YC + 0.02, 'courtine', cap='courtine')
    box(ADD, 'garde_corps_palier', XLB - Q.RT, XT + 0.02, YC - Q.RT, YC + 0.02, FOUND, WY + Q.RH, 'courtine')
    box(ADD, 'garde_corps_bout', XLB - Q.RT, XLB + 0.02, YC - Q.RT, YW + 0.05, FOUND, WY + Q.RH, 'courtine')
    # caps on the guard walls (kit stair: 8 cm thick, 4 cm overhang)
    ch = 0.08; cp = [(XF, Q.RH), (XF, Q.RH + ch), (XT, WY + Q.RH + ch), (XLB - Q.RT - 0.04, WY + Q.RH + ch), (XLB - Q.RT - 0.04, WY + Q.RH), (XT, WY + Q.RH)]
    prism(ADD, 'chaperon', 'Y', cp, YC - Q.RT - 0.04, YC + 0.06, 'courtine', cap='courtine')          # role courtine: with 'parapet' the sides of this sloping cap had a collapsed texture (23 Dec)
    box(ADD, 'chaperon_palier', XLB - Q.RT - 0.04, XLB + 0.06, YC - Q.RT - 0.04, YW + 0.05, WY + Q.RH, WY + Q.RH + ch, 'parapet')
    # blind arcade under the flight: niches cut 0.6 m into the guard wall and the solid of the flight
    YG = YC - Q.RT
    for u0, u1, sp in ARCS:
        G.arch_cut(CUT, 'niche', XF - u1, XF - u0, sp, -2.1, YG - 0.2, YG + 0.6, G.arch_points(XF - u1, XF - u0, sp, 12), 'courtine', 'courtine')
    def band(bm, i, d, z0, z1, role, x0=None, x1=None, ends=False):
        # a moulding of depth d on face i, in the frame of the face; mitred at the bend when it runs the whole face
        a = 0.0 if x0 is None else x0; c = LEN[i] if x1 is None else x1; fs = open_box(bm, a, c, -d, 0.0, z0, z1, role, back='y1', ends=ends)
        for v in {v for f in fs for v in f.verts}:
            if v.co.y < -1e-6:
                if x0 is None and abs(v.co.x - a) < 1e-6 and i in (F1, F2) and (i - 1) % N in (F1, F2): v.co.x = a - d * math.tan(TURN[i] / 2)
                if x1 is None and abs(v.co.x - c) < 1e-6 and i in (F1, F2) and (i + 1) % N in (F1, F2): v.co.x = c + d * math.tan(TURN[(i + 1) % N] / 2)
            v.co = MAT[i] @ v.co
        return fs
    def decor(bm):
        D = []
        for i in (F1, F2):          # string course on the battered base, cornice under the parapet, gargoyles under the whole merlons (kit walls)
            D += [('cordon', band(bm, i, 0.12, 2.5, 2.8, 'cordon')), ('corniche', band(bm, i, 0.15, 14.75, 15.0, 'corniche'))]
            g = 4.0
            while g < LEN[i] - 2.0:
                D.append(('gargouille', band(bm, i, 0.6, 14.53, 14.73, 'corniche', g - 0.13, g + 0.13, ends=True))); g += 8.0
        D.append(('corniche_ville', band(bm, FC, 0.15, 14.75, 15.0, 'corniche', 0.0, LEN[FC], ends=True)))
        q0 = (b((Q.X0, Q.CI)) - P[FV]).dot(T[FV]); q1 = (b((Q.S0 + 58 * Q.TR, Q.CI)) - P[FV]).dot(T[FV]); q0, q1 = sorted((q0, q1))          # stops where the steps reach the cornice
        D.append(('corniche_ville', band(bm, FV, 0.15, 14.75, 15.0, 'corniche', q0, q1, ends=True)))
        for u0, u1, sp in ARCS:
            a_, b_ = XF - u1, XF - u0; ap = G.arch_points(a_, b_, sp, 12); op = G.arch_points(a_ - ARW, b_ + ARW, sp, 12)
            D.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), YG, YG - 0.06)))
            for ia, ib in ((a_ - 0.6, a_), (b_, b_ + 0.6)): D.append(('imposte', open_box(bm, ia, ib, YG - 0.08, YG, sp - AIH, sp, 'cordon', back='y1')))
        return D
    return body, decor
P1 = piece('piece01', b01)
for o in P1:          # 23 Dec: the walkway floor came out as one concave 18-gon, which Cycles draws with a black triangle; n-gons are cut into triangles here (beauty fill, UV kept), zero-area triangles dissolved
    if o is None: continue
    bm_ = bmesh.new(); bm_.from_mesh(o.data); ng = [f for f in bm_.faces if len(f.verts) > 4]; a0 = sum(f.calc_area() for f in bm_.faces)
    bmesh.ops.triangulate(bm_, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY'); a1 = sum(f.calc_area() for f in bm_.faces); nt = len(bm_.faces); bmesh.ops.dissolve_degenerate(bm_, dist=0.002, edges=bm_.edges[:])
    bmesh.ops.triangulate(bm_, faces=[f for f in bm_.faces if len(f.verts) > 3], quad_method='BEAUTY', ngon_method='BEAUTY')          # quads too: the dissolve above left a quad with three corners in line (texture stretched 20 times on 1.5 m2 of the parapet at the bend)
    for _ in range(6):          # a zero-area triangle left on a long edge (three points in line): its long edge is turned
        zs = [f for f in bm_.faces if f.calc_area() < 1e-5]
        if not zs: break
        bmesh.ops.rotate_edges(bm_, edges=list({max(f.edges, key=lambda e: e.calc_length()) for f in zs}))
    # 23 Dec (author: 'pas de bugs uv ?'): the triangles made above (turned edges, slivers of n-gons) can come out with a stretched texture.
    # Each triangle whose UV is not at 100 px/m in both directions takes the flat mapping of a good neighbour in the same plane.
    gh2_role = lambda f: f.material_index
    uvl_ = bm_.loops.layers.uv['UVMap']; AW, AHh = (2048, 4096) if 'pierre' in o.name else (2048, 1024)
    def jac_(f):
        P_ = [l.vert.co for l in f.loops]; U_ = [Vector((l[uvl_].uv.x * AW, l[uvl_].uv.y * AHh)) for l in f.loops]
        e1 = P_[1] - P_[0]; e2 = P_[2] - P_[0]; n_ = e1.cross(e2)
        if n_.length < 1e-9: return None
        x_ = e1.normalized(); y_ = n_.normalized().cross(x_); p2 = (e2.dot(x_), e2.dot(y_)); du1 = U_[1] - U_[0]; du2 = U_[2] - U_[0]
        a_ = du1.x / e1.length; b_ = (du2.x - a_ * p2[0]) / p2[1]; c_ = du1.y / e1.length; d_ = (du2.y - c_ * p2[0]) / p2[1]
        S_ = a_ * a_ + b_ * b_ + c_ * c_ + d_ * d_; D_ = a_ * d_ - b_ * c_; r_ = math.sqrt(max(0.0, S_ * S_ - 4 * D_ * D_))
        return math.sqrt((S_ + r_) / 2), math.sqrt(max(0.0, (S_ - r_) / 2))
    def good_(f): j = jac_(f); return j is not None and 80 < j[1] and j[0] < 125
    fixed = 0; left = 0
    for _ in range(4):
        badf = [f for f in bm_.faces if len(f.verts) == 3 and f.calc_area() > 1e-5 and max(v.co.z for v in f.verts) > 0.0 and not good_(f)]; left = len(badf); ch_ = 0
        for f in badf:
            g = next((h for e in f.edges for h in e.link_faces if h is not f and h.material_index == f.material_index and h.normal.dot(f.normal) > 0.9999 and len(h.verts) >= 3 and (len(h.verts) > 3 or good_(h))), None)
            if g is None: continue
            L3 = list(g.loops)[:3]; p0 = L3[0].vert.co; e1 = L3[1].vert.co - p0; e2 = L3[2].vert.co - p0; u0_ = L3[0][uvl_].uv; d1 = L3[1][uvl_].uv - u0_; d2 = L3[2][uvl_].uv - u0_
            g11 = e1.dot(e1); g12 = e1.dot(e2); g22 = e2.dot(e2); det = g11 * g22 - g12 * g12
            if det < 1e-12: continue
            for l in f.loops:
                w = l.vert.co - p0; s_ = (w.dot(e1) * g22 - w.dot(e2) * g12) / det; t_ = (w.dot(e2) * g11 - w.dot(e1) * g12) / det; l[uvl_].uv = u0_ + d1 * s_ + d2 * t_
            fixed += 1; ch_ += 1
        if not ch_: break
    left = sum(1 for f in bm_.faces if len(f.verts) == 3 and f.calc_area() > 1e-5 and max(v.co.z for v in f.verts) > 0.0 and not good_(f))
    for f in bm_.faces:
        if len(f.verts) == 3 and f.calc_area() > 1e-5 and max(v.co.z for v in f.verts) > 0.0 and not good_(f) and (jac_(f)[1] < 70 or jac_(f)[0] > 140): print('  OFFT', round(f.calc_area(), 3), [round(x, 1) for x in jac_(f)], gh2_role(f), [tuple(round(c, 2) for c in v.co) for v in f.verts])
    print('UVFIX', o.name, 'triangles remapped', fixed, 'still off above ground', left)
    a1 = sum(f.calc_area() for f in bm_.faces); z0 = sum(1 for f in bm_.faces if f.calc_area() < 1e-5)
    bm_.normal_update(); bm_.to_mesh(o.data); bm_.free(); o.data.update()
    bad = sum(1 for p in o.data.polygons for li in p.loop_indices if o.data.corner_normals[li].vector.dot(p.normal) < 0.2)
    print('DEGEN', o.name, 'faces', nt, '->', len(o.data.polygons), 'zero-area left', z0, 'corner normals against their face', bad)
    print('NGON', o.name, len(ng), 'area before', round(a0, 2), 'after', round(a1, 2))
MA = bpy.data.materials['pierre_a']          # corner chain (overlay) on the free corner of the landing block
print('chains: faces', C.chains('piece01', MA, [((-Q.XL - Q.RT, -(Q.CI + Q.SW) - Q.RT), -1, -1, 0.0)], WY + Q.RH))
json.dump(dict(poly=Q.POLY, walk=Q.WALK), open(f'{CF.W}/{CF.KIT}_geo.json', 'w'))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

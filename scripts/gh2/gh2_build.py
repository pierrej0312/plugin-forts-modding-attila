# -*- coding: utf-8 -*-
"""Tour-porte jerusalem_fort_gatehouse reconstruite avec une topologie propre (LOD 0, etat intact).
Memes cotes que build_gatehouse() de jerusalem_wall_kit.py (TH, GATE, CONFIG). Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.
Principe : volumes fermes simples -> union booleenne exacte -> soustraction des ouvertures (passage, voutes, niches,
meurtrieres) -> un seul corps etanche ; decors (archivoltes, cordons, impostes, oculi) en bandes de quads separees.
Chaque face porte un role (materiau provisoire) qui decide de sa zone d'atlas (atlas_layout_mk1212.json)."""
import bpy, bmesh, math, sys, os, json
import numpy as np
from mathutils import Vector

ROLES = ['bossage', 'courtine', 'fond', 'parapet', 'corniche', 'cordon', 'claveaux', 'voute', 'dessus', 'walk', 'noir', 'x']
RI = {r: i for i, r in enumerate(ROLES)}
TX, YF, YB, TOP, CROWN = 11.0, 6.0, -15.2, 23.0, 24.0
YC = -4.6                     # plan de symetrie avant / arriere
OVER = 0.35
OZ, CI, PI_, LIP = 0.1, -9.3, -0.6, -9.0      # face ext. du mur, face cote ville, interieur du parapet, rebord
WY = 15.0
import os as _os; GH_HALF = float(_os.environ.get('GH_HALF', '10.0'))          # 18 Dec: half length of the gatehouse module (was 20: wings 10.9..18 + ends 18..20)
SEG = 12
SOL = 0.03          # threshold of the ground doors: 3 cm above the terrain (a floor at exactly 0 lies in the plane of the ground)
DGW, DGS, DHW = 1.55, 2.4, 1.4        # ground doors of the piers: half-width, springing; half-width of the exits in the walkway tunnel

def arch_points(x0, x1, ys, segs):
    span = x1 - x0; half = max(segs // 2, 1); pts = []
    for i in range(half + 1):
        a = math.pi - (math.pi / 3) * i / half; pts.append((x1 + span * math.cos(a), ys + span * math.sin(a)))
    for i in range(half - 1, -1, -1):
        a = (math.pi / 3) * i / half; pts.append((x0 + span * math.cos(a), ys + span * math.sin(a)))
    return pts
def drop_arch(x0, x1, ys, segs, k=0.6):
    span = x1 - x0; r = k * span; c = r - span / 2.0; hy = math.sqrt(r * r - c * c); pts = []; n = max(segs // 2, 1)
    a0 = math.atan2(0.0, span / 2 + c); a1 = math.atan2(hy, c)
    for i in range(n + 1):
        a = math.pi - (a0 + (a1 - a0) * i / n); pts.append((x0 + span / 2 + c + r * math.cos(a), ys + r * math.sin(a)))
    for i in range(n - 1, -1, -1):
        a = a0 + (a1 - a0) * i / n; pts.append((x0 + span / 2 - c + r * math.cos(a), ys + r * math.sin(a)))
    return pts

MATS = None
def mats():
    global MATS
    if MATS is None: MATS = [bpy.data.materials.new('role_' + r) for r in ROLES]
    return MATS
def new_obj(name, bm, col):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats(): me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def P3(axis, p, t):
    if axis == 'Y': return (p[0], t, p[1])       # profil (X, Z)
    if axis == 'X': return (t, p[0], p[1])       # profil (Y, Z)
    return (p[0], p[1], t)                       # profil (X, Y)
def prism(col, name, axis, prof, a0, a1, roles, cap=None, mirror_y=False, mirror_x=False):
    """volume ferme : profil 2D extrude. roles : un role, ou un par arete du profil ; cap : role des deux bouts"""
    if isinstance(roles, str): roles = [roles] * len(prof)
    cap = cap or roles[0]
    def T(v):
        x, y, z = v
        if mirror_y: y = 2 * YC - y
        if mirror_x: x = -x
        return (x, y, z)
    bm = bmesh.new(); n = len(prof)
    A = [bm.verts.new(T(P3(axis, p, a0))) for p in prof]; B = [bm.verts.new(T(P3(axis, p, a1))) for p in prof]
    for i in range(n):
        f = bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])); f.material_index = RI[roles[i]]
    fa = bm.faces.new(A); fb = bm.faces.new(B[::-1]); fa.material_index = fb.material_index = RI[cap]
    return new_obj(name, bm, col)
def box(col, name, x0, x1, y0, y1, z0, z1, role, top=None, **kw):
    o = prism(col, name, 'Z', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, role, cap=role, **kw)
    if top:
        for p in o.data.polygons:
            if p.normal.z > 0.9: p.material_index = RI[top]
    return o
def pyramid(col, name, x0, x1, y0, y1, zb, zt, role, **kw):
    bm = bmesh.new(); c = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)]
    def T(v):
        x, y, z = v
        if kw.get('mirror_y'): y = 2 * YC - y
        return (x, y, z)
    vs = [bm.verts.new(T(p)) for p in c]; ap = bm.verts.new(T(((x0 + x1) / 2, (y0 + y1) / 2, zt)))
    for i in range(4): bm.faces.new((vs[i], vs[(i + 1) % 4], ap)).material_index = RI[role]
    bm.faces.new(vs[::-1]).material_index = RI[role]
    return new_obj(name, bm, col)
def arch_cut(col, name, x0, x1, ys, zb, y0, y1, arch, jamb, capr, **kw):
    prof = [(x0, zb), (x1, zb)] + arch[::-1]
    roles = ['x', jamb] + ['voute'] * (len(arch) - 1) + [jamb]
    return prism(col, name, 'Y', prof, y0, y1, roles, cap=capr, **kw)

def build(scene_col):
    ADD = bpy.data.collections.new('gh2_add'); CUT = bpy.data.collections.new('gh2_cut'); scene_col.children.link(ADD); scene_col.children.link(CUT)
    # ---------------- volumes pleins
    body = box(scene_col, 'corps', -TX, TX, YB, YF, -2.0, TOP, 'bossage')
    box(ADD, 'couronne', -TX - OVER, TX + OVER, YB - OVER, YF + OVER, TOP, CROWN, 'corniche', top='walk')
    for s in (-1, 1) if GH_HALF > TX + 1.0 else ():          # 18 Dec (author, doc 32): GH_HALF = 10 -> tower alone, no wings (module of 20 m, the tower overlaps each neighbour by 1 m)
        mx = s < 0
        wall = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, -2.0)]
        prism(ADD, 'aile', 'X', wall, 10.9, 18.0, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine', mirror_x=mx)
        low = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, -2.0)]
        prism(ADD, 'bout_bas', 'X', low, 17.9, 20.0, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine', mirror_x=mx)
        box(ADD, 'bout_haut', 18.0, 20.0, CI, -3.0, 10.9, WY, 'courtine', top='walk', mirror_x=mx)
        box(ADD, 'parapet_aile', 10.9, 18.0, PI_, OZ, WY - 0.05, 16.0, 'parapet', mirror_x=mx)
        for a, c in ((11.0, 13.5), (14.5, 17.5)):
            box(ADD, 'merlon_aile', a if a > 11.0 else 10.9, c, PI_, OZ, 15.95, 16.8, 'parapet', mirror_x=mx)
            xm = (a + c) / 2
            box(CUT, 'fente_merlon', xm - 0.06, xm + 0.06, PI_ - 0.1, OZ + 0.1, 16.15, 16.6, 'parapet', mirror_x=mx)
        box(ADD, 'rebord', 10.9, 20.0, CI, LIP, WY - 0.05, 15.2, 'parapet', mirror_x=mx)
        # talus des flancs de la tour
        prism(ADD, 'talus_flanc', 'Y', [(TX - 0.1, -2.0), (TX + 0.6, -2.0), (TX + 0.6, 0.0), (TX, 2.5), (TX - 0.1, 2.5)], YB, YF, ['x', 'fond', 'fond', 'x', 'x'], cap='fond', mirror_x=mx)
        for my in (False, True):      # talus des piles, face avant et arriere
            prism(ADD, 'talus_pile', 'X', [(YF - 0.1, -2.0), (YF + 0.6, -2.0), (YF + 0.6, 0.0), (YF, 2.5), (YF - 0.1, 2.5)], 5.4, TX, ['x', 'fond', 'fond', 'x', 'x'], cap='fond', mirror_x=mx, mirror_y=my)
    # consoles du couronnement
    for my in (False, True):
        k = 0
        while True:
            xk = -TX + 0.3 + k * 1.1
            if xk > TX - 0.3: break
            prism(ADD, 'console', 'X', [(YF - 0.05, TOP - 0.7), (YF + OVER, TOP - 0.15), (YF + OVER, TOP + 0.02), (YF - 0.05, TOP + 0.02)], xk - 0.14, xk + 0.14, 'corniche', mirror_y=my); k += 1
    for s in (False, True):
        k = 0
        while True:
            yk = YB + 0.3 + k * 1.1
            if yk > YF - 0.3: break
            prism(ADD, 'console', 'Y', [(TX - 0.05, TOP - 0.7), (TX + OVER, TOP - 0.15), (TX + OVER, TOP + 0.02), (TX - 0.05, TOP + 0.02)], yk - 0.14, yk + 0.14, 'corniche', mirror_x=s); k += 1
    # merlons du couronnement (memes rangs que le generateur d'origine)
    X0, X1, Y0, Y1 = -TX - OVER, TX + OVER, YB - OVER, YF + OVER; mh = 1.4; th = 0.6
    def row(a0, a1, n_div):
        L = a1 - a0; n = max(1, int(round(L / 2.2))); w = L / n
        return [(a0 + k * w + 0.45, a0 + (k + 1) * w - 0.45) for k in range(n)]
    for a, b in row(X0 + 1.2, X1 - 1.2, 0):
        for (y0, y1) in ((Y1 - th, Y1), (Y0, Y0 + th)):
            box(ADD, 'merlon', a, b, y0, y1, CROWN - 0.05, CROWN + mh, 'parapet')
            pyramid(ADD, 'pyr', (a + b) / 2 - 0.3, (a + b) / 2 + 0.3, y0, y1, CROWN + mh - 0.02, CROWN + mh + 0.9, 'parapet')
    for a, b in row(Y0 + 1.2, Y1 - 1.2, 0):
        for (x0, x1) in ((X0, X0 + th), (X1 - th, X1)):
            box(ADD, 'merlon', x0, x1, a, b, CROWN - 0.05, CROWN + mh, 'parapet')
            pyramid(ADD, 'pyr', x0, x1, (a + b) / 2 - 0.3, (a + b) / 2 + 0.3, CROWN + mh - 0.02, CROWN + mh + 0.9, 'parapet')
    for cx in (X0, X1 - 1.2):
        for cy in (Y0, Y1 - 1.2):
            box(ADD, 'merlon_angle', cx, cx + 1.2, cy, cy + 1.2, CROWN - 0.05, CROWN + mh + 0.4, 'parapet')
            pyramid(ADD, 'pyr', cx + 0.15, cx + 1.05, cy + 0.15, cy + 1.05, CROWN + mh + 0.38, CROWN + mh + 1.6, 'parapet')
    # breteches (corps, toit, consoles) + meurtrieres renfoncees
    SLITS = []
    for my in (False, True):
        for xc, w, z0, z1, proj, ns in ((-8.2, 2.0, 17.6, 20.4, 1.0, 1), (8.2, 2.0, 17.6, 20.4, 1.0, 1), (0.0, 3.4, 18.6, 21.2, 1.3, 3)):
            x0, x1 = xc - w / 2, xc + w / 2; yo = YF + proj
            box(ADD, 'breteche', x0, x1, YF - 0.1, yo, z0, z1, 'bossage', mirror_y=my)
            prism(ADD, 'toit_breteche', 'X', [(yo + 0.12, z1 - 0.02), (yo + 0.12, z1 + 0.2), (YF - 0.1, z1 + 0.7), (YF - 0.1, z1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche', mirror_y=my)
            n = max(2, int(round(w / 1.1)) + 1)
            for k in range(n):
                xk = x0 + 0.2 + (w - 0.4) * k / (n - 1)
                prism(ADD, 'console_b', 'X', [(YF - 0.05, z0 - 1.0), (yo - 0.05, z0 - 0.18), (yo - 0.05, z0 + 0.02), (YF - 0.05, z0 + 0.02)], xk - 0.16, xk + 0.16, 'corniche', mirror_y=my)
            for k in range(ns):
                xs = x0 + w * (k + 1) / (ns + 1)
                box(CUT, 'meurtriere_b', xs - 0.07, xs + 0.07, yo - 0.35, yo + 0.1, z0 + 0.5, z1 - 0.4, 'noir', mirror_y=my)
                SLITS.append(('breteche', xs, yo, z0 + 0.5, z1 - 0.4, my))
    # ---------------- ouvertures
    o1 = arch_points(-5.4, 5.4, 8.0, SEG); o2 = arch_points(-4.5, 4.5, 8.5, SEG); V = drop_arch(-4.5, 4.5, 8.5, SEG, 0.6)
    for my in (False, True):
        arch_cut(CUT, 'rouleau1', -5.4, 5.4, 8.0, -2.5, YF - 1.2, YF + 0.8, o1, 'bossage', 'bossage', mirror_y=my)
        arch_cut(CUT, 'rouleau2', -4.5, 4.5, 8.5, -2.5, OZ, YF - 1.15, o2, 'courtine', 'courtine', mirror_y=my)
        for xm in (-8.2, 8.2):
            if not my:      # 5 Dec (author): the city side of each pier gets a ground door (logical passage) instead of the niche
                na = arch_points(xm - 1.5, xm + 1.5, 4.8, 8)
                arch_cut(CUT, 'niche', xm - 1.5, xm + 1.5, 4.8, 2.8, YF - 0.8, YF + 0.3, na, 'bossage', 'courtine', mirror_y=my)
                for p in CUT.objects[-1].data.polygons:          # appui de la niche
                    if p.normal.z < -0.9 or p.normal.z > 0.9: p.material_index = RI['dessus']
                box(CUT, 'meurtriere_niche', xm - 0.08, xm + 0.08, YF - 1.2, YF - 0.75, 3.4, 5.3, 'noir', mirror_y=my)
                SLITS.append(('niche', xm, YF - 0.8, 3.4, 5.3, my))
            for xs in (xm - 0.9, xm + 0.9):
                box(CUT, 'lancette', xs - 0.09, xs + 0.09, YF - 0.4, YF + 0.1, 12.2, 14.6, 'noir', mirror_y=my)
                SLITS.append(('lancette', xs, YF, 12.2, 14.6, my))
    dr = box(CUT, 'porte', -4.5, 4.5, CI - 0.1, OZ + 0.1, -2.5, 8.5, 'courtine')
    for p in dr.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['dessus']
    prism(CUT, 'voute_passage', 'Y', [(-4.5, 8.45), (4.5, 8.45)] + V[::-1], CI + 0.3, OZ - 0.3, ['x', 'courtine'] + ['voute'] * (len(V) - 1) + ['courtine'], cap='courtine')
    va = drop_arch(2.0, 7.0, 18.0, SEG, 0.6)                       # (z jeu, y jeu) -> (Y = -z, Z)
    prof = [(-2.0, WY), (-7.0, WY)] + [(-z, y) for z, y in va[::-1]]
    prism(CUT, 'passage_ronde', 'X', prof, -TX - 1.0, TX + 1.0, ['walk', 'bossage'] + ['voute'] * (len(va) - 1) + ['bossage'], cap='x')
    for xm in (-8.2, 8.2):
        sg = 1 if xm > 0 else -1
        a, b = xm - DGW, xm + DGW; ap = drop_arch(a, b, DGS, 8, 0.6); Y0 = YB + 1.0
        dc = arch_cut(CUT, 'porte_sol', a, b, DGS, SOL, YB - 1.4, Y0, ap, 'bossage', 'x')
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
        P = [(Y0 - 0.05, SOL), (Y0 + 1.0, SOL)]; R = ['walk']
        for k in range(14):
            y = Y0 + 1.0 + 0.3 * k; P += [(y, 0.2 * (k + 1)), (y + 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
        P += [(Y0 + 5.2, 6.1), (Y0 - 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
        prism(CUT, 'volee_sol', 'X', P, a, b, R, cap='bossage')
        a, b = xm - DHW, xm + DHW; ap = drop_arch(a, b, 16.0, 8, 0.6)
        arch_cut(CUT, 'sortie_haut', a, b, 16.0, WY, -7.62, -6.7, ap, 'bossage', 'x')
        yb = -7.6 - 1.9
        cg_ = box(CUT, 'cage_escalier', a - 0.05, b + 0.05, yb, -7.6, WY, WY + 2.8, 'bossage')
        for p in cg_.data.polygons:
            if p.normal.z < -0.9: p.material_index = RI['walk']
            elif p.normal.z > 0.9: p.material_index = RI['noir']
        Q = [(yb + 0.05, WY), (yb - 0.3, WY)]; RQ = ['walk']
        for k in range(6):
            y = yb - 0.3 - 0.3 * k; Q += [(y, WY - 0.2 * (k + 1)), (y - 0.3, WY - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
        Q += [(yb - 2.1, WY - 1.2 + 1.9), (yb + 0.05, WY + 1.9)]; RQ += ['noir', 'noir', 'x']
        x0, x1 = sorted((xm + sg * 0.3, xm + sg * (DHW + 0.05))); prism(CUT, 'descente', 'X', Q, x0, x1, RQ, cap='bossage')
    return body, ADD, CUT, SLITS

def boolean(body, ADD, CUT):
    for nm, col, op in (('union', ADD, 'UNION'), ('diff', CUT, 'DIFFERENCE')):
        m = body.modifiers.new(nm, 'BOOLEAN'); m.operation = op; m.operand_type = 'COLLECTION'; m.collection = col; m.solver = 'EXACT'
        try: m.material_mode = 'INDEX'
        except Exception: pass
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); return me

# ---------------- decors : bandes de quads ouvertes (pas de face cachee contre le mur)
ABOUTS = []
def strip(bm, inner, outer, y_wall, y_face, role='claveaux', flip=False):
    """anneau d'arc : face avant + chant exterieur + chant interieur, le long de deux polylignes (X, Z)"""
    def T(x, z, y): return (x, y, z)
    n = len(inner); VI0 = [bm.verts.new(T(x, z, y_wall)) for x, z in inner]; VI1 = [bm.verts.new(T(x, z, y_face)) for x, z in inner]
    VO0 = [bm.verts.new(T(x, z, y_wall)) for x, z in outer]; VO1 = [bm.verts.new(T(x, z, y_face)) for x, z in outer]
    fs = []
    for i in range(n - 1):
        fs.append(bm.faces.new((VI1[i], VO1[i], VO1[i + 1], VI1[i + 1])))         # face
        fs.append(bm.faces.new((VO1[i], VO0[i], VO0[i + 1], VO1[i + 1])))         # chant exterieur
        fs.append(bm.faces.new((VI0[i], VI1[i], VI1[i + 1], VI0[i + 1])))         # chant interieur
    if abs(inner[0][0] - inner[-1][0]) + abs(inner[0][1] - inner[-1][1]) > 1e-4:          # 5 Dec: ends of an open ring closed (open underneath, seen from below)
        caps = [bm.faces.new((VI0[0], VO0[0], VO1[0], VI1[0])), bm.faces.new((VI1[n - 1], VO1[n - 1], VO0[n - 1], VI0[n - 1]))]
        for f in caps: f.material_index = RI[role]
        ABOUTS.extend(caps)          # kept out of the ring list: gh2_main unfolds a ring three faces at a time
    for f in fs: f.material_index = RI[role]
    return fs
def open_box(bm, x0, x1, y0, y1, z0, z1, role, back='y0', ends=True):
    """boite sans le dos (cote mur) : back = 'y0' ou 'y1' ou 'x0' ou 'x1'"""
    v = {(i, j, k): bm.verts.new((x, y, z)) for i, x in enumerate((x0, x1)) for j, y in enumerate((y0, y1)) for k, z in enumerate((z0, z1))}
    F = {'x0': [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], 'x1': [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
         'y0': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 'y1': [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
         'z0': [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], 'z1': [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]}
    out = []
    for k, q in F.items():
        if k == back: continue
        if not ends and k in (('x0', 'x1') if back[0] == 'y' else ('y0', 'y1')): continue
        f = bm.faces.new([v[c] for c in q]); f.material_index = RI[role]; out.append(f)
    return out
def decor(bm):
    D = []      # (nom, faces)
    def my_(y, m): return 2 * YC - y if m else y
    o1 = arch_points(-5.4, 5.4, 8.0, SEG); ro = arch_points(-5.85, 5.85, 8.0, SEG)
    for m in (False, True):
        yw, yf = my_(YF, m), my_(YF + 0.2, m)
        inn = [(-5.4, 2.5)] + o1 + [(5.4, 2.5)]; out = [(-5.85, 2.5)] + ro + [(5.85, 2.5)]
        D.append(('archivolte', strip(bm, inn, out, yw, yf)))
        for s in (-1, 1):
            a, c = sorted((s * 5.3, s * 5.95))
            D.append(('imposte', open_box(bm, a, c, *sorted((yw, my_(YF + 0.3, m))), 7.7, 8.0, 'cordon', back='y0' if not m else 'y1')))
        yl0, yl1 = sorted((my_(OZ, m), my_(OZ + 0.15, m)))
        D.append(('linteau', open_box(bm, -4.5, 4.5, yl0, yl1, 8.5, 8.95, 'claveaux', back='y0' if not m else 'y1', ends=False)))
        for xm in (-8.2, 8.2):
            na = arch_points(xm - 1.5, xm + 1.5, 4.8, 8); nr = arch_points(xm - 1.85, xm + 1.85, 4.8, 8)
            if not m: D.append(('archivolte_niche', strip(bm, [(xm - 1.5, 2.8)] + na + [(xm + 1.5, 2.8)], [(xm - 1.85, 2.8)] + nr + [(xm + 1.85, 2.8)], yw, my_(YF + 0.15, m))))
            else:
                f = 0.35; a, b = xm - DGW, xm + DGW
                inn = [(a, 2.5)] + drop_arch(a, b, DGS, 8, 0.6)[1:-1] + [(b, 2.5)]; out = [(a - f, 2.5)] + drop_arch(a - f, b + f, DGS, 8, 0.6)[1:-1] + [(b + f, 2.5)]
                D.append(('archivolte_porte', strip(bm, inn[::-1], out[::-1], yw, my_(YF + 0.15, m))))
                a, b = xm - DHW, xm + DHW; f = 0.3
                inn = [(a, WY)] + drop_arch(a, b, 16.0, 8, 0.6) + [(b, WY)]; out = [(a - f, WY)] + drop_arch(a - f, b + f, 16.0, 8, 0.6) + [(b + f, WY)]
                D.append(('archivolte_sortie', strip(bm, inn[::-1], out[::-1], -7.0, -7.0 + 0.12)))
            # oculus : anneau octogonal en bande de quads + fond renfonce noir fait par le corps ? -> disque en relief
            pts = [(xm + 0.55 * math.cos(math.pi / 8 + k * math.pi / 4), 11.6 + 0.55 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
            v0 = [bm.verts.new((x, yw, z)) for x, z in pts]; v1 = [bm.verts.new((x, my_(YF + 0.15, m), z)) for x, z in pts]
            fs = [bm.faces.new((v0[i], v1[i], v1[(i + 1) % 8], v0[(i + 1) % 8])) for i in range(8)] + [bm.faces.new(v1)]
            for f in fs: f.material_index = RI['claveaux']
            D.append(('oculus', fs))
        # cordons de la face : au sommet du talus et bandeau a 15 m
        for a, c in (((-TX, -5.85), (5.85, TX)) if not m else ((-TX, -8.2 - DGW - 0.35), (-8.2 + DGW + 0.35, -5.85), (5.85, 8.2 - DGW - 0.35), (8.2 + DGW + 0.35, TX))):
            D.append(('cordon', open_box(bm, a, c, *sorted((yw, my_(YF + 0.12, m))), 2.5, 2.8, 'cordon', back='y0' if not m else 'y1')))
        for a, c in ((-TX - 0.12, -3.545), (3.545, TX + 0.12)):
            D.append(('bandeau', open_box(bm, a, c, *sorted((yw, my_(YF + 0.12, m))), 15.0, 15.3, 'cordon', back='y0' if not m else 'y1')))
    va = drop_arch(2.0, 7.0, 18.0, SEG, 0.6); rv = drop_arch(1.55, 7.45, 18.0, SEG, 0.6)
    for s in (-1, 1):
        # rouleau des entrees du passage du chemin de ronde (plan X = +-11) : polylignes (Y, Z)
        inn = [(-2.0, WY)] + [(-z, y) for z, y in va] + [(-7.0, WY)]; out = [(-1.55, WY)] + [(-z, y) for z, y in rv] + [(-7.45, WY)]
        xw, xf = s * TX, s * (TX + 0.18); n = len(inn)
        VI0 = [bm.verts.new((xw, y, z)) for y, z in inn]; VI1 = [bm.verts.new((xf, y, z)) for y, z in inn]; VO0 = [bm.verts.new((xw, y, z)) for y, z in out]; VO1 = [bm.verts.new((xf, y, z)) for y, z in out]
        fs = []
        for i in range(n - 1):
            fs += [bm.faces.new((VI1[i], VO1[i], VO1[i + 1], VI1[i + 1])), bm.faces.new((VO1[i], VO0[i], VO0[i + 1], VO1[i + 1])), bm.faces.new((VI0[i], VI1[i], VI1[i + 1], VI0[i + 1]))]
        for f in fs: f.material_index = RI['claveaux']
        D.append(('archivolte_ronde', fs))
        for a, c in ((OZ + 0.02, YF + 0.12), (YB - 0.12, CI - 0.02)):       # bandeau a 15 m sur les flancs, hors des ailes
            x0, x1 = sorted((s * TX, s * (TX + 0.12)))
            D.append(('bandeau', open_box(bm, x0, x1, a, c, 15.0, 15.3, 'cordon', back='x0' if s > 0 else 'x1')))
        # cordon et corniche des ailes
        x0, x1 = sorted((s * TX, s * GH_HALF))
        if GH_HALF > TX: D.append(('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)))
        x0, x1 = sorted((s * TX, s * (GH_HALF - 2.0)))
        if GH_HALF - 2.0 > TX: D.append(('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)))
    if ABOUTS: D.append(('about', [f for f in ABOUTS if f.is_valid])); ABOUTS.clear()
    return D

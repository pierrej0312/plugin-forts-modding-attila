# -*- coding: utf-8 -*-
"""Helpers shared by the citadel tower builders (same shapes as cit_t3.py, which keeps its own copies): corbels, merlon rows, loops, brattices,
pointed bays, plinth strip with mitred corners, corner chains. Blender frame: X = -x game, Y = -z game, Z = y game."""
import math, os
import bpy, bmesh, math, sys
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K
from gh2_build import prism, box, open_box, RI
from mathutils import Vector
OV, MH, MT = 0.35, 1.5, 0.6
BW, BPR, BH = 2.6, 1.1, 2.4
LOOPS = []          # every darkened loop cut by slit() / breteche(): (x game, y, z game, outward normal game) -> read by the tech script
def _rec(axis, f, sg, c, zc, out=0.0):
    if axis == 'Y': LOOPS.append((-c, zc, -(f + sg * out), (0, 0, -sg)))
    else: LOOPS.append((-(f + sg * out), zc, -c, (-sg, 0, 0)))
def consoles(col, axis, f, sg, a0, a1, zt):
    k = 0
    while True:
        t = a0 + 0.35 + k * float(os.environ.get('CORBEAU_ESP', '1.65'))
        if t > a1 - 0.3: break
        corbeau(col, 'X' if axis == 'Y' else 'Y', sg, f, OV - 0.02, zt + 0.02, 0.72, t - 0.14, t + 0.14); k += 1
def corbeau(ADD, ax, sg, w0, P, top, H, a, b, r=0.1, seg=None):
    """Corbel under the crown of a tower. Author, 8 Dec 2026: the consoles under the parapets of t1, t2, t3 and t6 follow the rule of the machicolations
    (separate supports, rounded edges) and only the FRONT edges are rounded, never the side ones. The overhang is 0.35 m, too small for the three steps of
    'pilier': two steps, the nose of each one rounded (quarter circle, 'seg' facets); sides flat, back square in the wall. Before: a triangular prism
    (cit_lib_v_consoles_triangle.py)."""
    if seg is None: seg = int(os.environ.get('CORBEAU_SEG', '1'))          # author, 14 Dec 2026: shape D = two steps with chamfered noses (1 facet), one corbel every 1.65 m (before: rounded noses, 2 facets, every 1.1 m: cit_lib_v47_corbeaux_forme_A.py)
    if os.environ.get('CORBEAU_FORME', '2pas') == 'quart':      # trial of 14 Dec ("alleger"): one quarter-round corbel instead of two rounded steps
        h0 = 0.14; R = P - 0.03; Pf = [(w0 - sg * 0.05, top), (w0 + sg * P, top), (w0 + sg * P, top - h0)]
        for i in range(1, max(seg, 1) + 1):
            t = (math.pi / 2) * i / max(seg, 1); Pf.append((w0 + sg * (P - R + R * math.cos(t)), top - h0 - R * math.sin(t)))
        Pf.append((w0 - sg * 0.05, top - h0 - R)); o = prism(ADD, 'console', ax, Pf, a, b, 'corniche')
        for q in o.data.polygons: q.use_smooth = True
        return o
    d = [P, 0.5 * P]; zb = [top - 0.5 * H, top - H]; r = min(r, 0.5 * P - 0.03); Pf = [(w0 - sg * 0.05, top), (w0 + sg * d[0], top)]
    for k in range(2):
        for i in range(seg + 1):
            t = (math.pi / 2) * i / seg; Pf.append((w0 + sg * (d[k] - r + r * math.cos(t)), zb[k] + r - r * math.sin(t)))
        if k < 1: Pf.append((w0 + sg * d[1], zb[0]))
    Pf.append((w0 - sg * 0.05, zb[1])); o = prism(ADD, 'console', ax, Pf, a, b, 'corniche')
    for q in o.data.polygons: q.use_smooth = True
    return o
def rang(a0, a1):
    n = max(1, int(round((a1 - a0) / 2.4))); w = (a1 - a0) / n
    return [(a0 + k * w + 0.5, a0 + (k + 1) * w - 0.5) for k in range(n)]
def merlons(ADD, CUT, axis, a0, a1, t0, t1, z):
    for a, b in rang(a0, a1):
        m = (a + b) / 2
        if axis == 'X':
            box(ADD, 'merlon_t', a, b, t0, t1, z - 0.05, z + MH, 'parapet'); box(CUT, 'archere_t', m - 0.06, m + 0.06, t0 - 0.2, t1 + 0.2, z + 0.3, z + 1.1, 'parapet')
        else:
            box(ADD, 'merlon_t', t0, t1, a, b, z - 0.05, z + MH, 'parapet'); box(CUT, 'archere_t', t0 - 0.2, t1 + 0.2, m - 0.06, m + 0.06, z + 0.3, z + 1.1, 'parapet')
def coin(ADD, x, y, z): box(ADD, 'merlon_angle', x, x + 1.0, y, y + 1.0, z - 0.05, z + MH, 'parapet')
def slit(CUT, axis, f, sg, c, z0, z1, D=0.35):
    lo, hi = sorted((f - sg * D, f + sg * 0.1)); _rec(axis, f, sg, c, (z0 + z1) / 2)
    if axis == 'Y': box(CUT, 'meurtriere', c - 0.07, c + 0.07, lo, hi, z0, z1, 'noir')
    else: box(CUT, 'meurtriere', lo, hi, c - 0.07, c + 0.07, z0, z1, 'noir')
def pilier(ADD, ax, sg, w0, P, top, H, a, b, name='machicoulis_pilier', r=0.3, seg=3):          # r 0.18 at first: not seen on the render of the tower
    """One support of a machicolation or of a brattice. RULE OF THE AUTHOR FOR EVERY MACHICOLATION OF THE CITADEL (7 Dec, 14:37 and 14:48):
    'forme soutien machicoulis bonne mais en pilier pas sur toute la longueur' ; 'pour les piliers de soutien on peut arrondir les aretes ? Sauf celle contre
    les faces des tours' ; 'pour les toits de machicoulis pas d angles sur les dernieres faces (extremites)' ; 'Tous les machicoulis de la citadelle devront avoir ces regles'.
    -> a separate pillar (never a band along the whole box), profile in three steps, the nose of each step rounded (quarter circle, 'seg' facets); the edges
       against the wall face stay sharp (the profile ends square in the wall). Roofs: lean-to, no hip at the free ends (see cit_t4.mach, breteche below).
    ax = axis the pillar is extruded along ('X' or 'Y'), a..b its width; w0 = wall face, sg = outward direction, P = projection of the box, top = underside of
    the box, H = total drop of the three steps."""
    s_ = P / 2.1; d = [P - 0.55 * s_, P - 1.1 * s_, P - 1.6 * s_]; zb = [top - 0.02 - (k + 1) * H / 3.0 for k in range(3)]; r = min(r, 0.5 * s_ - 0.06, H / 3.0 - 0.06)
    Pf = [(w0 - sg * 0.05, top), (w0 + sg * d[0], top)]
    for k in range(3):
        for i in range(seg + 1):
            t = (math.pi / 2) * i / seg; Pf.append((w0 + sg * (d[k] - r + r * math.cos(t)), zb[k] + r - r * math.sin(t)))
        if k < 2: Pf.append((w0 + sg * d[k + 1], zb[k]))
    Pf.append((w0 - sg * 0.05, zb[2])); o = prism(ADD, name, ax, Pf, a, b, 'corniche')
    for q in o.data.polygons: q.use_smooth = True
    return o
def breteche(ADD, CUT, axis, f, sg, c, z0):
    z1 = z0 + BH; x0, x1 = c - BW / 2, c + BW / 2; o = f + sg * BPR; lo, hi = sorted((f - sg * 0.1, o)); ax = 'X' if axis == 'Y' else 'Y'
    if axis == 'Y': box(ADD, 'breteche', x0, x1, lo, hi, z0, z1, 'bossage')
    else: box(ADD, 'breteche', lo, hi, x0, x1, z0, z1, 'bossage')
    prism(ADD, 'toit_breteche', ax, [(o + sg * 0.12, z1 - 0.02), (o + sg * 0.12, z1 + 0.2), (f - sg * 0.1, z1 + 0.7), (f - sg * 0.1, z1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche')
    for k in range(3):          # three pillars with rounded steps (rule for every machicolation of the citadel; before: triangular consoles, cit_lib_v_avant_piliers.py)
        t = x0 + 0.2 + (BW - 0.4) * k / 2; pilier(ADD, ax, sg, f, BPR, z0 + 0.02, 1.0, t - 0.16, t + 0.16, name='console_b')
    for k in range(2):
        t = x0 + BW * (k + 1) / 3; lo, hi = sorted((o - sg * 0.35, o + sg * 0.1)); _rec(axis, f, sg, t, z0 + (0.5 + BH - 0.4) / 2, out=BPR)
        if axis == 'Y': box(CUT, 'meurtriere_b', t - 0.07, t + 0.07, lo, hi, z0 + 0.5, z1 - 0.4, 'noir')
        else: box(CUT, 'meurtriere_b', lo, hi, t - 0.07, t + 0.07, z0 + 0.5, z1 - 0.4, 'noir')
def baie(CUT, axis, f, sg, a, b, spring, depth, zb, back='bossage', pts=None):
    ap = pts or G.arch_points(a, b, spring, 12); lo, hi = sorted((f + sg * 0.05, f - sg * depth))
    prof = [(a, zb), (b, zb)] + ap[::-1]; roles = ['x', 'bossage'] + ['voute'] * (len(ap) - 1) + ['bossage']
    return prism(CUT, 'baie', 'Y' if axis == 'Y' else 'X', prof, lo, hi, roles, cap=back)
def strip(col, pts, levels, role, name='glacis'):
    """solid strip along an open polyline of outer faces (Blender x, y), mitred at its inner corners, square at its two ends.
    levels = [(z, offset)] from the bottom up; the outward side is on the right of the polyline direction if right=True is found from the first edge and 'out'."""
    n = len(pts); N = []
    for i in range(n - 1):
        d = (Vector(pts[i + 1]) - Vector(pts[i])).normalized(); N.append(Vector((d.y, -d.x)))
    def off(i, a):
        if i == 0: m = N[0]
        elif i == n - 1: m = N[-1]
        else: m = (N[i - 1] + N[i]) / (1.0 + N[i - 1].dot(N[i]))
        v = Vector(pts[i]) + a * m; return (v.x, v.y)
    bm = bmesh.new(); V = [[bm.verts.new((*off(i, a), z)) for i in range(n)] for z, a in levels]; B0 = [bm.verts.new((*pts[i], levels[0][0])) for i in range(n)]; B1 = [bm.verts.new((*pts[i], levels[-1][0])) for i in range(n)]
    for k in range(len(levels) - 1):
        for j in range(n - 1): bm.faces.new((V[k][j], V[k][j + 1], V[k + 1][j + 1], V[k + 1][j])).material_index = RI[role]
    for j in range(n - 1):
        bm.faces.new((B0[j], B0[j + 1], V[0][j + 1], V[0][j])).material_index = RI['x']; bm.faces.new((B0[j + 1], B0[j], B1[j], B1[j + 1])).material_index = RI['x']
        if levels[-1][1] > 1e-6: bm.faces.new((V[-1][j], V[-1][j + 1], B1[j + 1], B1[j])).material_index = RI['dessus']
    for j in (0, n - 1): bm.faces.new([B0[j]] + [V[k][j] for k in range(len(levels))] + ([B1[j]] if levels[-1][1] > 1e-6 else [])).material_index = RI[role]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return G.new_obj(name, bm, col)
def chains(coll_name, MA, corners, zmax, WCH=1.2, EPS=0.012):
    """corner chain overlay (P9): corners = [((x, y), sx, sy, zmin)] with sx, sy the outward signs of the two faces"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1')
    def bande(corner, d_along, n_out, gauche, k_var, z0, zmax=zmax):
        cx, cy = corner; z = z0
        while z < zmax - 1e-6:
            k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, zmax); var = (k + k_var) % 2
            o = Vector((cx + n_out[0] * EPS, cy + n_out[1] * EPS, 0)); a = Vector((d_along[0], d_along[1], 0)) * WCH
            q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
            f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
            if f.normal.dot(Vector((n_out[0], n_out[1], 0))) < 0: f.normal_flip()
            for l in f.loops:
                p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
                px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
                l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
            z = z1
    for (cx, cy), sx, sy, z0, *zm in corners:          # optional 5th value: top of the chain of this corner
        fg = sx * sy > 0; kv = (0 if sx > 0 else 1) + (0 if sy > 0 else 1); zt = zm[0] if zm else zmax
        bande((cx, cy), (0, -sy), (sx, 0), fg, kv, z0, zt); bande((cx, cy), (-sx, 0), (0, sy), not fg, kv, z0, zt)
    me = bpy.data.meshes.new(coll_name + '_chaine'); bm.to_mesh(me); n = len(bm.faces); bm.free(); me.materials.append(MA)
    oc = bpy.data.objects.new(coll_name + '_chaine', me); bpy.data.collections[coll_name].objects.link(oc); return n

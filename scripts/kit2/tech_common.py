# -*- coding: utf-8 -*-
"""Shared helpers of the test tech generators (written after the tech review of lot v7, 5 Dec 2026).
- stitch(d): vanilla platforms always share whole edges (0 partial link on four vanilla files). Wherever a vertex of one platform lies inside
  an edge of another platform of the same file, that vertex is inserted in the edge. Whether the game needs it is not known.
- end_boxes(x0, x1): collision of a 2 m wall end following the batter (the plain box stood 1.9 m in front of the wall face).
- arch_boxes(...): stepped boxes of the mass above an arched opening (the collision was either closed from 8.5 m or left a through hole).
- smoke(de, pts) / torch(...): vanilla-like smoke anchors with every collision face attached to the nearest one, wall torches.
- cap_vfx(d, half): the joint pieces copied from the 20 m wall kept their smoke anchor at x +-10."""
import struct, math
WY = 15.0; IDENT = [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0]
def end_boxes(x0, x1, zin=9.3):
    return [(x0, x1, -2.0, -0.1, 0.0, 0.6), (x0, x1, -1.3, -0.1, 0.6, 1.5), (x0, x1, -0.6, -0.1, 1.5, 2.5), (x0, x1, -0.1, zin, 0.0, 11.0), (x0, x1, 3.0, zin, 11.0, WY)]
def arch_boxes(half, heights, z0, z1, ytop):
    """heights: [(inner |x|, outer |x|, lowest solid y)] from the axis outward; boxes on both sides of the axis"""
    out = []
    for a, b, y in heights:
        if y >= ytop - 1e-6: continue
        out += [(-b, -a, z0, z1, y, ytop), (a, b, z0, z1, y, ytop)] if a > 1e-6 else [(-b, b, z0, z1, y, ytop)]
    return out
def drop_steps(half, spring, k=0.6, n=3):
    """drop arch (radius k x span, as drop_arch of the builders): for n bands, the height of the arch at the OUTER edge of the band is not
    solid, so each band is solid from the height at its INNER edge"""
    span = 2 * half; r = k * span; c = r - half; res = []
    for i in range(n):
        a, b = half * i / n, half * (i + 1) / n
        res.append((a, b, spring + math.sqrt(max(0.0, r * r - (a + c) ** 2))))
    return res
def pointed_steps(half, spring, n=3):
    """equilateral pointed arch (arch_points of the builders: radius = span)"""
    span = 2 * half; res = []
    for i in range(n):
        a, b = half * i / n, half * (i + 1) / n
        res.append((a, b, spring + math.sqrt(max(0.0, span * span - (a + half) ** 2))))
    return res
def faces_of(c): return [struct.unpack('<3I', f[5:17]) for f in c['faces']]
def attach(de):
    c = de['collision']; pts = [v['m'][12:15] for v in de['vfx']]; att = [[] for _ in pts]
    if pts:
        for i, f in enumerate(faces_of(c)):
            g = [sum(c['verts'][v][k] for v in f) / 3 for k in range(3)]; att[min(range(len(pts)), key=lambda j: sum((g[k] - pts[j][k]) ** 2 for k in range(3)))].append(i)
    de['vfx_att'] = att
def smoke(de, pts):
    de['vfx'] = [{'name': 'action_vfx_fire_smoke_small_loop', 'm': IDENT[:12] + [float(p[0]), float(p[1]), float(p[2]), 1.0]} for p in pts]; attach(de)
def torch(dn, x, y, z, nx, nz, u):
    """wall torch: local X = outward normal, Y = up (read on eastern_fort_tower_c). The field u (296..303 in vanilla) is not understood: numbered on."""
    return {'key': f'{dn}_file:torch_sconce', 'file': 'torch_sconce', 'm': [float(nx), 0.0, float(nz), 0.0, 0.0, 1.0, 0.0, 0.0, float(-nz), 0.0, float(nx), 0.0, float(x), float(y), float(z), 1.0], 'u': u}
def cap_vfx(d, half):
    n = 0
    for pc in d['pieces'][1:]:
        for de in pc['destructs']:
            xs = [v[0] for p in de['platforms']['polys'] for v in p['verts']]
            if not xs: continue
            side = 1 if sum(xs) > 0 else -1
            for v in de['vfx']:
                if abs(abs(v['m'][12]) - half) > 0.3 and abs(v['m'][12]) > 5: v['m'][12] = side * half; n += 1
    return n
def stitch(d, tol=0.03):
    """5 Dec (v9 tech review, B2): every destruction state is stitched, state by state (the first version only did the intact one and left T-junctions in the damaged states)"""
    return sum(_stitch_state(d, s, tol) for s in range(max(len(pc['destructs']) for pc in d['pieces'])))
def _stitch_state(d, s, tol):
    polys = [p for pc in d['pieces'] for de in pc['destructs'][s:s + 1] for p in de['platforms']['polys']]; added = 0
    allv = [tuple(v) for p in polys for v in p['verts']]
    for p in polys:
        changed = True
        while changed:
            changed = False; vs = p['verts']
            for i in range(len(vs)):
                a, b = vs[i], vs[(i + 1) % len(vs)]; ab = [b[k] - a[k] for k in range(3)]; L2 = sum(c * c for c in ab)
                if L2 < 1e-9: continue
                best = None
                for q in allv:
                    t = sum((q[k] - a[k]) * ab[k] for k in range(3)) / L2
                    if t <= 1e-3 or t >= 1 - 1e-3: continue
                    if math.dist(q, [a[k] + ab[k] * t for k in range(3)]) > tol: continue
                    if any(math.dist(q, w) < tol for w in vs): continue
                    if best is None or t < best[0]: best = (t, q)
                if best:
                    vs.insert(i + 1, [float(c) for c in best[1]]); added += 1; changed = True; break
    return added
def partial_links(d, tol=0.03, s=0):
    """number of platform pairs that touch along an edge without sharing both end vertices (the reviewer's measure)"""
    polys = [p['verts'] for pc in d['pieces'] for de in pc['destructs'][s:s + 1] for p in de['platforms']['polys']]; n = 0
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            part = False
            for a in range(len(polys[i])):
                A, B = polys[i][a], polys[i][(a + 1) % len(polys[i])]
                for b in range(len(polys[j])):
                    C, D_ = polys[j][b], polys[j][(b + 1) % len(polys[j])]
                    ab = [B[k] - A[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in ab))
                    if L < 1e-6: continue
                    u = [c / L for c in ab]
                    def off(P): t = sum((P[k] - A[k]) * u[k] for k in range(3)); return t, math.dist(P, [A[k] + u[k] * t for k in range(3)])
                    (t1, d1), (t2, d2) = off(C), off(D_)
                    if d1 > tol or d2 > tol: continue
                    lo, hi = max(0.0, min(t1, t2)), min(L, max(t1, t2))
                    if hi - lo < 0.05: continue
                    if not (abs(lo) < tol and abs(hi - L) < tol and abs(min(t1, t2)) < tol and abs(max(t1, t2) - L) < tol): part = True
            n += part
    return n
def batter(boxes):
    """replaces the plain 2 m end box (front at z -2.0 from the ground to 11 m) by boxes following the batter of the wall"""
    out = []
    for b in boxes:
        if len(b) == 6 and b[0] != 'poly' and abs(b[2] + 2.0) < 1e-6 and abs(b[3] - 9.3) < 1e-6 and abs(b[4]) < 1e-6 and abs(b[5] - 11.0) < 1e-6: out += end_boxes(b[0], b[1])[:4]
        else: out.append(b)
    return out

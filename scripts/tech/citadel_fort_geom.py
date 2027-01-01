# citadel_fort_geom.py - outils geometriques repris de citadel_logic.py (insertion de sommets, oreilles, parties convexes, coque)
import math, struct
# ------------------------------------------------------------------ geometrie 2D (plan : X est, Y nord ; jeu : x = X - OX, z = Y - OY)
def add(a, b, k=1.0): return (a[0] + k * b[0], a[1] + k * b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def unit(v): l = math.hypot(*v); return (v[0] / l, v[1] / l)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def inter(p, d, q, e):
    den = d[0] * e[1] - d[1] * e[0]; t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return add(p, d, t)
def area2(r): return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2
def ccw(r): return r if area2(r) > 0 else r[::-1]
def cw(r): return r if area2(r) < 0 else r[::-1]

# ------------------------------------------------------------------ polygones : insertion de sommets, triangulation, decoupe convexe
def on_seg(p, a, b, eps=2e-3):
    ab = sub(b, a); L = math.hypot(*ab)
    if L < 1e-9: return False
    t = dot(sub(p, a), ab) / (L * L)
    if t <= 1e-6 or t >= 1 - 1e-6: return False
    q = add(a, ab, t); return math.dist(p, q) < eps

def insert_points(ring, pts):
    out = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; out.append(a)
        mids = [p for p in pts if on_seg(p, a, b) and all(math.dist(p, q) > 1e-4 for q in ring)]
        mids.sort(key=lambda p: math.dist(a, p))
        for p in mids:
            if all(math.dist(p, q) > 1e-4 for q in out): out.append(p)
    return out

def triangulate(ring):
    """Oreilles ; ring CCW (aire > 0). Retourne des triangles (CCW)."""
    r = list(ccw(ring)); tris = []; guard = 0
    def is_convex(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 1e-10
    def inside(p, a, b, c):
        d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
        d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
        return d1 >= -1e-12 and d2 >= -1e-12 and d3 >= -1e-12
    while len(r) > 3 and guard < 10000:
        guard += 1
        for i in range(len(r)):
            a, b, c = r[i - 1], r[i], r[(i + 1) % len(r)]
            if not is_convex(a, b, c): continue
            if any(inside(p, a, b, c) for p in r if p not in (a, b, c)): continue
            tris.append([a, b, c]); r.pop(i); break
        else:
            # sommets alignes : on retire le sommet plat
            for i in range(len(r)):
                a, b, c = r[i - 1], r[i], r[(i + 1) % len(r)]
                if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-9:
                    r.pop(i); break
            else:
                raise RuntimeError('triangulation impossible')
    tris.append(r)
    return tris

def convex_parts(ring, maxv=8):
    """Hertel-Mehlhorn : triangles fusionnes tant que le resultat reste convexe. Les sommets alignes sont gardes."""
    parts = [t[:] for t in triangulate(ring)]
    def convex(poly):
        n = len(poly)
        for i in range(n):
            a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < -1e-9: return False
        return True
    changed = True
    while changed:
        changed = False
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                A_, B_ = parts[i], parts[j]
                for ia in range(len(A_)):
                    a0, a1 = A_[ia], A_[(ia + 1) % len(A_)]
                    for jb in range(len(B_)):
                        b0, b1 = B_[jb], B_[(jb + 1) % len(B_)]
                        if math.dist(a0, b1) < 1e-7 and math.dist(a1, b0) < 1e-7:
                            merged = A_[:ia + 1] + [B_[(jb + 2 + k) % len(B_)] for k in range(len(B_) - 2)] + A_[ia + 1:]
                            if len(merged) <= maxv and convex(merged):
                                parts[i] = merged; parts.pop(j); changed = True; break
                    if changed: break
                if changed: break
            if changed: break
    return [p for p in parts if abs(area2(p)) > 1e-3]      # pas de triangles plats (sommets alignes)

# ------------------------------------------------------------------ coque de collision
class Hull:
    def __init__(s): s.tris = []
    def poly(s, pts3):
        for k in range(1, len(pts3) - 1): s.tris.append([pts3[0], pts3[k], pts3[k + 1]])
    def cap(s, ring2, y, up, L3):
        for t in triangulate(ring2):                       # t est CCW en (x, z) -> normale vers le bas (voir docs 20)
            tt = t if not up else t[::-1]
            s.tris.append([L3(p, y) for p in tt])
    def prism(s, ring2, y0, y1, L3, top=True, bottom=True):
        r = ccw(ring2)
        for i in range(len(r)):
            a, b = r[i], r[(i + 1) % len(r)]
            s.poly([L3(a, y0), L3(a, y1), L3(b, y1), L3(b, y0)])
        if top: s.cap(r, y1, True, L3)
        if bottom: s.cap(r, y0, False, L3)
    def loft(s, rb, yb, rt, yt, L3):
        rb, rt = ccw(rb), ccw(rt); assert len(rb) == len(rt)
        # appariement : sommet du haut le plus proche du premier du bas, meme sens
        k0 = min(range(len(rt)), key=lambda k: math.dist(rt[k], rb[0])); rt = rt[k0:] + rt[:k0]
        for i in range(len(rb)):
            a, b = rb[i], rb[(i + 1) % len(rb)]; c, d = rt[(i + 1) % len(rt)], rt[i]
            s.poly([L3(a, yb), L3(d, yt), L3(c, yt), L3(b, yb)])
    def encode(s, name, node):
        W_ = 0.006; verts = []; idx = {}
        def vid(p):
            key = tuple(round(v / (2 * W_)) for v in p)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for i in idx.get((key[0] + dx, key[1] + dy, key[2] + dz), []):
                            if all(abs(verts[i][k] - p[k]) <= W_ for k in range(3)): return i
            verts.append([float(v) for v in p]); idx.setdefault(key, []).append(len(verts) - 1); return len(verts) - 1
        tris = []
        for t in s.tris:
            ids = [vid(p) for p in t]
            if len(set(ids)) == 3: tris.append(ids)
        edges = {}
        for f, t in enumerate(tris):
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]; edges.setdefault((min(a, b), max(a, b)), []).append(f)
        faces = []
        for f, t in enumerate(tris):
            b_ = struct.pack('<iB3I', f, 0, *t)
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                ac = next((g for g in edges[(min(a, b), max(a, b))] if g != f), -1)
                b_ += struct.pack('<5i', a, b, f, k, ac)
            b_ += struct.pack('<i', 0); assert len(b_) == 81; faces.append(b_)
        opened = sum(1 for e, fs in edges.items() if len(fs) == 1)
        return {'name': name, 'node_index': node, 'u2': 0, 'verts': verts, 'faces': faces}, opened


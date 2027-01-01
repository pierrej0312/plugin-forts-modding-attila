# -*- coding: utf-8 -*-
"""24 Dec 2026: tools to COMPOSE the broken states of an angled wall from the compiled files of a straight wall (generalises coin_etats.py, the 90 degree corners).
An ARM is the straight wall turned about the vertical axis and moved: world = R p + t, with (game x, z): world = t + x * ux + z * uz, ux = (cos, sin), uz = (-sin, cos);
the city side is +uz. An arm keeps what lies on its side of its cut planes (plane function <= 0).
New here (24 Dec, the 45 degree pieces):
- a falling block that crosses a cut plane is CLIPPED at its start pose and its cut is closed with a fan of break faces (the corners kept such a block whole by its centre,
  which left holes in the first frame: 9 to 29 rays of 3 300);
- a 'riser' of break faces on the cut plane, between the top envelopes of the two arms' standing masonry, inside the depth of the wall (the two arms are the same broken
  wall at two different places along it: their break surfaces do not meet at the same height);
- loose masonry cut by the plane outside the wall (slabs at the foot) is closed loop by loop;
- the scree is extended past the end of an arm with a constant profile (read on the mound at the x where the scree platforms end), then mitred.
Not tested in game."""
import sys, os, copy, math
import numpy as np
exec(open('/root/w/geo/kit2/fmt_stub.py').read()); import io_scene_rmv2.rmv2_format as F, io_scene_rmv2.anim_format as af
VEC = ('normals', 'tangents', 'binormals')
FIELDS = ('positions', 'normals', 'tangents', 'binormals', 'uv0', 'uv1', 'colours')
def rot_y(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); c = round(c, 12); s = round(s, 12)
    return np.array([[c, 0.0, -s], [0.0, 1.0, 0.0], [s, 0.0, c]])
def qmul(a, b):
    ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def quat_of(R):
    """rotation about y only (all arms): R = rot_y(deg) -> (0, sin(h), 0, cos(h)) with the sign checked on a vector"""
    for sg in (1.0, -1.0):
        h = sg * math.acos(max(-1.0, min(1.0, (R[0, 0] + R[2, 2]) / 2))) / 2; q = np.array([0.0, math.sin(h), 0.0, math.cos(h)])
        if np.allclose(rotq(q, np.array([1.0, 0.0, 0.0])), R @ [1.0, 0.0, 0.0], atol=1e-9): return q
    raise ValueError('not a rotation about y')
def rotq(q, v):
    qv = np.concatenate([v, [0.0]]); qc = q * np.array([-1, -1, -1, 1]); return qmul(qmul(q, qv), qc)[:3]
def rotmat(q):
    x, y, z, w = [float(v) for v in q]; n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0; x, y, z, w = x / n, y / n, z / n, w / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
class Arm:
    def __init__(self, deg, t, planes=(), name=''):
        self.deg = deg; self.R = rot_y(deg); self.t = np.array([t[0], 0.0, t[1]], np.float64); self.planes = list(planes); self.name = name; self.q = quat_of(self.R)
    def w(self, p): return np.asarray(p, np.float64) @ self.R.T + self.t          # local -> world
    def l(self, p): return (np.asarray(p, np.float64) - self.t) @ self.R          # world -> local
    def t3(self, p): return [float(v) for v in self.w(p)]
    def r3(self, v): return [float(x) for x in np.asarray(v, np.float64) @ self.R.T]
def plane2(K, n):
    """vertical plane through K = (x, z) with normal n = (nx, nz): value <= 0 is kept"""
    n = np.asarray(n, np.float64); n = n / np.linalg.norm(n); K = np.asarray(K, np.float64)
    f = lambda P: (P[..., 0] - K[0]) * n[0] + (P[..., 2] - K[1]) * n[1]
    f.K = K; f.n = n; f.n3 = np.array([n[0], 0.0, n[1]]); f.m = np.array([-n[1], n[0]]); return f
def load(p): return F.load(open(p, 'rb').read())
def arrays(m):
    return {f: np.asarray(getattr(m.mesh, f), np.float64).copy() for f in FIELDS if getattr(m.mesh, f) is not None and len(getattr(m.mesh, f)) == m.mesh.vertex_count}
def set_arrays(m, A, tris):
    me = m.mesh; nv = len(A['positions'])
    for f, a in A.items(): setattr(me, f, a.astype(np.float32))
    for f in ('bone_indices', 'bone_weights'):
        a = getattr(me, f)
        if a is not None: setattr(me, f, np.zeros((nv,) + np.asarray(a).shape[1:], np.asarray(a).dtype))
    me.indices = np.asarray(tris, np.int64).reshape(-1).astype(np.uint16); me.raw_block = None
    try: me.vertex_count = nv
    except Exception: pass
    m.declared_vertex_count = None; m.declared_section_size = None
    P = A['positions'][:, :3]; m.bbox_min = tuple(float(v) for v in P.min(0)); m.bbox_max = tuple(float(v) for v in P.max(0))
def transform(A, R, t, pos_t=True):
    B = {k: v.copy() for k, v in A.items()}
    B['positions'][:, :3] = A['positions'][:, :3] @ R.T + (t if pos_t else 0)
    for f in VEC:
        if f in B: B[f][:, :3] = A[f][:, :3] @ R.T
    return B
def tris_of(m): return np.asarray(m.mesh.indices, np.int64).reshape(-1, 3).tolist()
def tex(m): return m.material.get_texture(0)
def is_rub(m): return 'rubble' in tex(m)
def clip(A, tris, fn, want=False):
    """keep fn(p) <= 0; crossing triangles split, every field interpolated. want=True: also the segments left on the plane, as pairs of points"""
    P = A['positions'][:, :3]; d = fn(P); out = {k: list(v) for k, v in A.items()}; T = []; S = []; onp = {}
    def lerp(i, j):
        t = d[i] / (d[i] - d[j]); k = len(out['positions'])
        for f in out: out[f].append(A[f][i] + t * (A[f][j] - A[f][i]))
        return k
    for a, b, c in tris:
        V = (a, b, c); ins = [d[v] <= 1e-7 for v in V]
        if all(ins):
            T.append(V)
            if want:
                for i in range(3):
                    u, w = V[i], V[(i + 1) % 3]
                    if abs(d[u]) <= 1e-6 and abs(d[w]) <= 1e-6: onp.setdefault((min(u, w), max(u, w)), []).append((u, w))
            continue
        if not any(ins): continue
        poly = []; cv = []
        for i in range(3):
            u, w = V[i], V[(i + 1) % 3]
            if d[u] <= 1e-7: poly.append(u)
            if (d[u] <= 1e-7) != (d[w] <= 1e-7): k = lerp(u, w); poly.append(k); cv.append(k)
        for i in range(1, len(poly) - 1): T.append((poly[0], poly[i], poly[i + 1]))
        if want and len(cv) == 2: S.append(tuple(cv))
    S += [v[0] for v in onp.values() if len(v) == 1]
    B = {k: np.array(v) for k, v in out.items()}
    used = sorted({v for t in T for v in t}); remap = {v: i for i, v in enumerate(used)}
    A2 = {k: v[used] for k, v in B.items()}; T2 = [(remap[a], remap[b], remap[c]) for a, b, c in T]
    if not want: return A2, T2
    P2 = B['positions'][:, :3]; return A2, T2, [(P2[u].copy(), P2[w].copy()) for u, w in S if u in remap and w in remap and np.linalg.norm(P2[u] - P2[w]) > 1e-5]
def clipn(A, T, fns, want=False):
    """several planes in turn; the segments returned are those of the LAST plane only (the mitre is given last)"""
    S = []
    for k, fn in enumerate(fns):
        if not T: break
        if want and k == len(fns) - 1: A, T, S = clip(A, T, fn, True)
        else: A, T = clip(A, T, fn)
    return (A, T, S) if want else (A, T)
def rideau(A, T, fn, ybas=-4.0):
    """a rubble surface cut on a plane gets a curtain from its cut edge down to ybas (the two arms' mounds do not have the same height on the cut)"""
    P = A['positions'][:, :3]; d = np.abs(fn(P)); cnt = {}
    for t in T:
        for i in range(3):
            e = (t[i], t[(i + 1) % 3]); k = (min(e), max(e)); cnt.setdefault(k, []).append(e)
    E = [v[0] for k, v in cnt.items() if len(v) == 1 and d[k[0]] < 1e-4 and d[k[1]] < 1e-4]
    if not E: return A, T
    out = {k: list(v) for k, v in A.items()}; T = list(T)
    for a, b in E:
        base = len(out['positions'])
        for q in (a, b):
            for f in out:
                v = np.array(A[f][q], float)
                if f == 'positions': v[1] = ybas
                out[f].append(v)
        T += [(a, base + 1, b), (a, base, base + 1), (a, b, base + 1), (a, base + 1, base)]          # seen from both sides
    return {k: np.array(v) for k, v in out.items()}, T
# ---------------- closing faces
def fans(segs, n3, min_len=0.05):
    """segments on a cut plane -> one fan of triangles per connected loop, facing n3 (the side that was removed)"""
    if not segs: return []
    key = lambda p: tuple(np.round(np.asarray(p) / 0.003).astype(np.int64)); par = {}
    def find(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    for p, q in segs: a, b = find(key(p)), find(key(q)); par[a] = b
    comp = {}
    for p, q in segs: comp.setdefault(find(key(p)), []).append((p, q))
    out = []
    for lst in comp.values():
        L = np.array([np.linalg.norm(q - p) for p, q in lst]); tot = L.sum()
        if tot < min_len or len(lst) < 3: continue
        c = sum(l * (p + q) / 2 for l, (p, q) in zip(L, lst)) / tot
        for p, q in lst:
            if np.dot(np.cross(p - c, q - c), n3) >= 0: out.append(np.array([c, p, q]))
            else: out.append(np.array([c, q, p]))
    return out
def cap_model(tpl, tri_pts, n3, m2, two_sided=False):
    """a mesh of break faces from a template model (its vertex format, material, first colour): planar UV at 20.48 x 10.24 m, clean dirt texel"""
    At = arrays(tpl); P = np.concatenate(tri_pts) if len(tri_pts) else np.zeros((0, 3)); nv = len(P)
    A = {f: np.zeros((nv, At[f].shape[1])) for f in At}
    for f in At:
        if At[f].shape[1] > 3 and len(At[f]): A[f][:, 3:] = At[f][0, 3:]
    A['positions'][:, :3] = P; A['normals'][:, :3] = n3
    if 'tangents' in A: A['tangents'][:, :3] = (m2[0], 0.0, m2[1])
    if 'binormals' in A: A['binormals'][:, :3] = (0.0, 1.0, 0.0)
    A['uv0'][:, :2] = np.stack([(P[:, 0] * m2[0] + P[:, 2] * m2[1]) / 20.48, P[:, 1] / 10.24], 1)
    if 'uv1' in A: A['uv1'][:, :2] = 0.0005
    if 'colours' in A and len(At['colours']): A['colours'][:] = At['colours'][0]
    idx = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(nv // 3)]
    if two_sided: idx += [(a, c, b) for a, b, c in idx]
    n = copy.deepcopy(tpl); set_arrays(n, A, idx); return n
def envelope(segs, fn, smp):
    """top envelope of segments lying on plane fn, along the plane (s = (p - K) . m)"""
    env = np.full(len(smp), -np.inf)
    for p, q in segs:
        s0 = (p[0] - fn.K[0]) * fn.m[0] + (p[2] - fn.K[1]) * fn.m[1]; s1 = (q[0] - fn.K[0]) * fn.m[0] + (q[2] - fn.K[1]) * fn.m[1]
        lo, hi = min(s0, s1), max(s0, s1); idx = np.where((smp >= lo - 1e-4) & (smp <= hi + 1e-4))[0]
        if not len(idx): continue
        y = np.full(len(idx), max(p[1], q[1])) if hi - lo < 1e-6 else p[1] + (smp[idx] - s0) / (s1 - s0) * (q[1] - p[1])
        env[idx] = np.maximum(env[idx], y)
    return env
def riser(segsA, segsB, fn, depth, d0=0.0, d1=9.25, step=0.2, tol=0.03):
    """two-sided faces on the cut plane between the top envelopes of the two arms, where the plane crosses the wall (d0 <= depth <= d1). depth(P) = local z of an arm."""
    smp = np.arange(-40.0, 40.0001, step); W = np.stack([fn.K[0] + smp * fn.m[0], np.zeros(len(smp)), fn.K[1] + smp * fn.m[1]], 1); dep = depth(W)
    ok = (dep >= d0) & (dep <= d1); eA = envelope(segsA, fn, smp); eB = envelope(segsB, fn, smp)
    ok &= np.isfinite(eA) & np.isfinite(eB); lo = np.minimum(eA, eB); hi = np.maximum(eA, eB); out = []
    for k in range(len(smp) - 1):
        if not (ok[k] and ok[k + 1]) or max(hi[k] - lo[k], hi[k + 1] - lo[k + 1]) < tol: continue
        a = np.array([W[k][0], lo[k], W[k][2]]); b = np.array([W[k + 1][0], lo[k + 1], W[k + 1][2]]); c = np.array([W[k + 1][0], hi[k + 1], W[k + 1][2]]); e = np.array([W[k][0], hi[k], W[k][2]])
        out += [np.array([a, b, c]), np.array([a, c, e])]
    return out
# ---------------- static files
def is_loose(A):
    """a fallen block or a slab (a model of its own, a few metres long), as opposed to the standing wall (one model as long as the wall)"""
    P = A['positions'][:, :3]; return bool(max(P[:, 0].max() - P[:, 0].min(), P[:, 2].max() - P[:, 2].min()) < 6.0)
def is_low(A): return bool(A['positions'][:, 1].max() < 4.0)          # slabs lying at the foot (one model for all of them)
def static_arm(r, arm, clipit=True, loose=None, drop_loose=False):
    """all models of a static file (all LODs) moved to an arm and clipped by its planes. Returns per LOD: models, and the segments (p, q, loose) left on the LAST plane
    by everything but the rubble. loose: None = by the size of each model, False = the file is a part of the wall (an end piece)"""
    out = []; segs = []
    for lod in r.lods:
        L = []; S = []
        for m in lod.models:
            A0 = arrays(m); lo = (is_loose(A0) or is_low(A0)) if loose is None else loose
            if drop_loose and loose is None and is_loose(A0) and not is_rub(m): continue          # the fallen blocks come from the last frame of the fall instead (final_blocks)
            A = transform(A0, arm.R, arm.t); T = tris_of(m)
            if clipit and arm.planes:
                A, T, sg = clipn(A, T, arm.planes, True)
                if T and is_rub(m): A, T = rideau(A, T, arm.planes[-1])
                elif T: S += [(p_, q_, lo) for p_, q_ in sg]
            if not T: continue
            n = copy.deepcopy(m); set_arrays(n, A, T); L.append(n)
        out.append(L); segs.append(S)
    return out, segs
def clipped(r, planes, bone0=True):
    """a file as it is (already in the world frame, e.g. the intact pilot) clipped by planes: per-LOD model lists"""
    out = []
    for lod in r.lods:
        L = []
        for m in lod.models:
            A = arrays(m); T = tris_of(m); A, T = clipn(A, T, planes)
            if not T: continue
            n = copy.deepcopy(m); set_arrays(n, A, T)
            if bone0: n.material.matrix_index = 0
            L.append(n)
        out.append(L)
    return out
def pick(L, li): return [copy.deepcopy(m) for m in (L[li] if li < len(L) else L[-1])] if L else []
def write_static(path, ref_r, parts):
    """parts: per-LOD model lists; ref_r gives the LOD headers"""
    r = copy.deepcopy(ref_r)
    for li, lod in enumerate(r.lods): lod.models = [m for p in parts for m in pick(p, li)]
    open(path, 'wb').write(F.save(r)); return [sum(len(tris_of(m)) for m in lod.models) for lod in r.lods]
def closing(segsA, segsB, fn, depth, tpl):
    """per LOD: the riser inside the wall (from the standing masonry of the two arms) + the fans that close the loose blocks cut by the plane; models per LOD (or none)"""
    out = []
    for li in range(max(len(segsA), len(segsB))):
        sa = segsA[min(li, len(segsA) - 1)] if segsA else []; sb = segsB[min(li, len(segsB) - 1)] if segsB else []
        tr = riser([(p, q) for p, q, lo in sa if not lo], [(p, q) for p, q, lo in sb if not lo], fn, depth); L = []
        if tr: L.append(cap_model(tpl, tr, fn.n3, fn.m, two_sided=True))
        fa = fans([(p, q) for p, q, lo in sa if lo], fn.n3); fb = fans([(p, q) for p, q, lo in sb if lo], -fn.n3)
        if fa: L.append(cap_model(tpl, fa, fn.n3, fn.m))
        if fb: L.append(cap_model(tpl, fb, -fn.n3, fn.m))
        for m in L: m.material.matrix_index = 0
        out.append(L)
    return out
# ---------------- animated files
def anim_arm(model_path, anim_path, arm, keep_static=True, cap=True, drop_loose=False):
    """models (single LOD) and tracks of an animated file moved to an arm. Returns the file, the anim, the static models, the moving groups (models, T, Q),
    the displacement to the final place of each sliding rubble group, and the segments of the static masonry on the last plane.
    - a group that does not move: clipped;
    - a group that only translates: clipped where it ENDS if it is rubble (mound that rises, scree that slides), where it STARTS otherwise (base that sinks);
    - a block that turns: clipped at its start pose, the cut closed with a fan of break faces."""
    R, t = arm.R, arm.t; q = arm.q; qc = q * np.array([-1, -1, -1, 1]); pl = arm.planes
    r = load(model_path); a = af.load(open(anim_path, 'rb').read()); ra = af.resolve_all(a)
    T = np.array(ra.translations, np.float64); Q = np.array(ra.rotations, np.float64); nb = T.shape[1]
    mov = np.abs(T - T[0:1]).max(axis=(0, 2)) > 1e-4
    rub = {mm.material.matrix_index for mm in r.lods[0].models if is_rub(mm)}
    SLIDE = {b: bool(mov[b] and np.allclose(Q[:, b], Q[0:1, b], atol=1e-4)) for b in range(nb)}; REF = {b: (T[-1, b] if b in rub else T[0, b]) @ R.T + t for b in range(nb)}
    T2 = T @ R.T + t; Q2 = qmul(qmul(np.broadcast_to(q, Q.shape), Q), np.broadcast_to(qc, Q.shape))
    brk = next((m for m in r.lods[0].models if 'breaks' in tex(m)), None)
    static, bones, bsegs, ssegs, slides, ldisp = [], {}, {}, [], [], []
    for m in r.lods[0].models:
        b = m.material.matrix_index; A = arrays(m); Tr = tris_of(m)
        if not mov[b]:
            if not keep_static: continue
            lo = is_loose(A); A['positions'][:, :3] += T[0, b]; A = transform(A, R, t)
            if pl:
                A, Tr, sg = clipn(A, Tr, pl, True)
                if Tr and is_rub(m): A, Tr = rideau(A, Tr, pl[-1])
                elif Tr: ssegs += [(p_, q_, lo) for p_, q_ in sg]
            if Tr: n = copy.deepcopy(m); set_arrays(n, A, Tr); n.material.matrix_index = 0; static.append(n)
            continue
        if drop_loose and SLIDE[b] and b not in rub and is_loose(A) and not is_rub(m):          # blocks fallen in the first fall, lying in the group that sinks: replaced by the caller
            ldisp.append(T2[:, b] - T2[0, b]); continue
        A = transform(A, R, t, pos_t=False)          # vertices around the bone: turned only
        if pl and SLIDE[b]:
            A['positions'][:, :3] += REF[b]; A, Tr = clipn(A, Tr, pl)
            if Tr and is_rub(m): A, Tr = rideau(A, Tr, pl[-1])
            if Tr: A['positions'][:, :3] -= REF[b]
        elif pl:
            M0 = rotmat(Q2[0, b]); A['positions'][:, :3] = A['positions'][:, :3] @ M0.T + T2[0, b]; A, Tr, sg = clipn(A, Tr, pl, True)
            if Tr: A['positions'][:, :3] = (A['positions'][:, :3] - T2[0, b]) @ M0; bsegs.setdefault(b, []).extend(sg)
        if not Tr: continue
        bones.setdefault(b, []).append((m, A, Tr))
    ncap = 0
    for b, sg in bsegs.items():
        if not (cap and pl and b in bones): continue
        fn = pl[-1]; tr = fans(sg, fn.n3)
        if not tr: continue
        M0 = rotmat(Q2[0, b]); tpl = next((m for m, _, _ in bones[b] if 'breaks' in tex(m)), brk or bones[b][0][0])
        cm = cap_model(tpl, tr, fn.n3, fn.m); Ac = arrays(cm); Ac['positions'][:, :3] = (Ac['positions'][:, :3] - T2[0, b]) @ M0
        for f in VEC:
            if f in Ac: Ac[f][:, :3] = Ac[f][:, :3] @ M0
        bones[b].append((cm, Ac, tris_of(cm))); ncap += 1
    out = []; final = []
    for b, lst in bones.items():
        out.append((lst, T2[:, b], Q2[:, b]))
        if SLIDE[b] and b in rub: slides.append(T2[:, b] - T2[-1, b])
        if not SLIDE[b]:          # a block that turned: baked where it lies at the last frame (what the next state must show)
            M1 = rotmat(Q2[-1, b])
            for m, A_, Tr_ in lst:
                Bk = {k: v.copy() for k, v in A_.items()}; Bk['positions'][:, :3] = A_['positions'][:, :3] @ M1.T + T2[-1, b]
                for f in VEC:
                    if f in Bk: Bk[f][:, :3] = A_[f][:, :3] @ M1.T
                if Bk['positions'][:, 1].max() < -0.3: continue
                n = copy.deepcopy(m); set_arrays(n, Bk, Tr_); n.material.matrix_index = 0; final.append(n)
    anim_arm.caps = ncap; anim_arm.final = final; anim_arm.ldisp = ldisp
    return r, a, static, out, slides, ssegs
def write_anim(path_model, path_anim, name, ref_r, ref_a, statics, moving):
    r = copy.deepcopy(ref_r); models = list(statics); nf = len(moving[0][1]) if moving else len(af.resolve_all(ref_a).translations)
    Ts = [np.zeros((nf, 3))]; Qs = [np.tile([0.0, 0.0, 0.0, 1.0], (nf, 1))]
    for k, (lst, Tb, Qb) in enumerate(moving):
        for m, A, Tr in lst:
            n = copy.deepcopy(m); set_arrays(n, A, Tr); n.material.matrix_index = k + 1; models.append(n)
        Ts.append(Tb); Qs.append(Qb)
    r.lods[0].models = models
    T = np.stack(Ts, 1).astype(np.float32); Q = np.stack(Qs, 1).astype(np.float32)
    bn = 'building_' + name
    bones = [af.AnimBone(name=bn, parent=-1) for _ in range(T.shape[1])]
    a5 = af.build_simple(5, 'building', float(ref_a.frame_rate), bones, T, Q, duration=getattr(ref_a, 'duration', None))
    open(path_model, 'wb').write(F.save(r)); open(path_anim, 'wb').write(af.save(a5))
    return len(models), T.shape[1], sum(len(tris_of(m)) for m in models)
def merge_moving(moving, nrot_max):
    """fewer bones in a fall (vanilla second falls: 53 on the straight, 63 to 74 on the joiners, 100 at most, on the internal corner; two arms of the kit straight give 150):
    (1) the groups that only sink (no turn, no rubble) become ONE group, on the track that goes deepest;
    (2) the smallest turning blocks are attached to their nearest turning neighbour until nrot_max remain (they then move as one piece with it)."""
    def start(e):
        lst, T, Q = e; M0 = rotmat(Q[0]); return np.concatenate([A['positions'][:, :3] for _, A, _ in lst]) @ M0.T + T[0]
    def attach(dst, src):
        (ld, Td, Qd), (ls, Ts, Qs) = dst, src; Md = rotmat(Qd[0]); Ms = rotmat(Qs[0])
        for m, A, Tr in ls:
            B = {k: v.copy() for k, v in A.items()}; B['positions'][:, :3] = (A['positions'][:, :3] @ Ms.T + Ts[0] - Td[0]) @ Md
            for f in VEC:
                if f in B: B[f][:, :3] = (A[f][:, :3] @ Ms.T) @ Md
            ld.append((m, B, Tr))
    rot = [e for e in moving if not np.allclose(e[2], e[2][0:1], atol=1e-4)]; rest = [e for e in moving if np.allclose(e[2], e[2][0:1], atol=1e-4)]
    sink = [e for e in rest if not any(is_rub(m) for m, _, _ in e[0])]; other = [e for e in rest if any(is_rub(m) for m, _, _ in e[0])]
    if len(sink) > 1:
        tgt = min(sink, key=lambda e: e[1][-1][1] - e[1][0][1])
        for e in sink:
            if e is not tgt: attach(tgt, e)
        sink = [tgt]
    info = [[e, start(e)] for e in rot]; info = [[e, P.mean(0), float(np.linalg.norm(P.max(0) - P.min(0)))] for e, P in info]
    while len(info) > max(1, nrot_max):
        j = min(range(len(info)), key=lambda k: info[k][2]); ej, cj, sj = info.pop(j)
        i = min(range(len(info)), key=lambda k: float(np.linalg.norm(info[k][1] - cj))); attach(info[i][0], ej); info[i][2] += 0.5 * sj
    return [x[0] for x in info] + sink + other
def as_group(models): return [(m, arrays(m), tris_of(m)) for m in models]
def split_zone(models, inzone):
    """triangles whose centre is in the zone go to a second list of models"""
    keep, sink = [], []
    for m in models:
        A = arrays(m); Tr = tris_of(m); P = A['positions'][:, :3]; inz = [bool(inzone(P[list(t)].mean(0))) for t in Tr]
        for flag, dst in ((False, keep), (True, sink)):
            Tk = [t for t, z in zip(Tr, inz) if z == flag]
            if not Tk: continue
            used = sorted({v for t in Tk for v in t}); rm = {v: i for i, v in enumerate(used)}
            n = copy.deepcopy(m); set_arrays(n, {k: v[used] for k, v in A.items()}, [(rm[a_], rm[b_], rm[c_]) for a_, b_, c_ in Tk]); dst.append(n)
    return keep, sink
# ---------------- scree past the end of an arm
def height_on(P, T, x, z):
    """highest point of a triangle mesh over (x, z), or None"""
    best = None
    for a, b, c in T:
        pa, pb, pc = P[a], P[b], P[c]
        if x < min(pa[0], pb[0], pc[0]) - 1e-9 or x > max(pa[0], pb[0], pc[0]) + 1e-9 or z < min(pa[2], pb[2], pc[2]) - 1e-9 or z > max(pa[2], pb[2], pc[2]) + 1e-9: continue
        det = (pb[2] - pc[2]) * (pa[0] - pc[0]) + (pc[0] - pb[0]) * (pa[2] - pc[2])
        if abs(det) < 1e-12: continue
        l1 = ((pb[2] - pc[2]) * (x - pc[0]) + (pc[0] - pb[0]) * (z - pc[2])) / det; l2 = ((pc[2] - pa[2]) * (x - pc[0]) + (pa[0] - pc[0]) * (z - pc[2])) / det; l3 = 1 - l1 - l2
        if min(l1, l2, l3) >= -1e-6:
            y = l1 * pa[1] + l2 * pb[1] + l3 * pc[1]; best = y if best is None else max(best, y)
    return best
def relief(x, z):
    """relief of a scree: three waves (about +-0.3 m) + a jitter per grid point (+-0.2 m), like the facets of the kit mound"""
    h = math.sin(x * 12.9898 + z * 78.233) * 43758.5453; h = h - math.floor(h)
    return 0.16 * math.sin(0.83 * x + 0.31 * z + 1.3) * math.cos(0.57 * z - 0.22 * x + 0.4) + 0.10 * math.sin(1.71 * x - 0.93 * z + 2.1) + 0.06 * math.cos(2.9 * z + 1.37 * x) + 0.4 * (h - 0.5)
def scree_extension(rub, arm, xref, sg, far=45.0, step=0.5, dx=1.5):
    """the mound of the straight (model rub, straight frame) continued past x = xref towards sg * far with the profile it has at xref (plus a relief that fades in over
    the first 2 m); moved to the arm, mitred, with curtains on the mitre. Returns a model or None."""
    A0 = arrays(rub); P = A0['positions'][:, :3]; T = tris_of(rub); z0, z1 = P[:, 2].min(), P[:, 2].max()
    zs = np.arange(math.ceil(z0 / step) * step, z1 + 1e-6, step); prof = [(z, height_on(P, T, xref, z)) for z in zs]; prof = [(z, y) for z, y in prof if y is not None]
    if len(prof) < 2: return None
    xs = [xref + sg * dx * k for k in range(int(far / dx) + 1)]; nx = len(xs); pos, uv, idx = [], [], []
    for z, y in prof:
        for x in xs: u = min(1.0, abs(x - xref) / 2.0); pos.append((x, y + u * relief(x, z), z)); uv.append((x / 20.48, z / 20.48))
    for i in range(len(prof) - 1):
        for j in range(nx - 1): a, b, c, e = i * nx + j, i * nx + j + 1, (i + 1) * nx + j, (i + 1) * nx + j + 1; idx += [(a, b, e), (a, e, c)]
    pos = np.array(pos); i0 = np.array(idx)
    if np.cross(pos[i0[:, 1]] - pos[i0[:, 0]], pos[i0[:, 2]] - pos[i0[:, 0]])[:, 1].sum() < 0: idx = [(a, c, b) for a, b, c in idx]          # faces up
    A = {f: np.zeros((len(pos), A0[f].shape[1])) for f in A0}
    for f in A0:
        if A0[f].shape[1] > 3: A[f][:, 3:] = A0[f][0, 3:]
    A['positions'][:, :3] = pos; A['uv0'][:, :2] = uv
    if 'uv1' in A: A['uv1'][:, :2] = 0.0005
    if 'colours' in A: A['colours'][:] = A0['colours'][0]
    A = transform(A, arm.R, arm.t); A, idx = clipn(A, idx, arm.planes)
    if not idx: return None
    A, idx = rideau(A, idx, arm.planes[-1])
    n = copy.deepcopy(rub); set_arrays(n, A, idx); n.material.matrix_index = 0; renormal(n); return n
def renormal(m):
    """vertex normals, tangents and binormals of a rubble surface recomputed from its triangles (after its heights were changed)"""
    A = arrays(m); T = np.asarray(tris_of(m)); P = A['positions'][:, :3]; nrm = np.zeros((len(P), 3)); fn_ = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    up = fn_[:, 1] > 1e-9          # the curtains (vertical, two-sided) do not count
    for k in range(3): np.add.at(nrm, T[up, k], fn_[up])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True); ok = ln[:, 0] > 1e-9; nrm[ok] /= ln[ok]; nrm[~ok] = A['normals'][~ok, :3] if 'normals' in A else (0.0, 1.0, 0.0)
    A['normals'][:, :3] = nrm
    if 'tangents' in A: tg = np.cross(nrm, [0, 0, 1.0]); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); A['tangents'][:, :3] = tg
    if 'binormals' in A: A['binormals'][:, :3] = np.cross(nrm, A['tangents'][:, :3])
    set_arrays(m, A, tris_of(m))
# ---------------- rubble surfaces of the two arms brought to the same height on the cut
class H:
    """a rubble surface: a static model, or an entry (model, arrays, triangles) of a moving group given with the place where it ends"""
    def __init__(self, m=None, entry=None, off=None): self.m = m; self.entry = entry; self.off = np.zeros(3) if off is None else np.asarray(off, float)
    def get(self):
        if self.m is not None: return arrays(self.m)['positions'][:, :3], tris_of(self.m)
        return self.entry[1]['positions'][:, :3] + self.off, self.entry[2]
    def put(self, P, fn=None):
        if self.m is not None:
            A = arrays(self.m); A['positions'][:, :3] = P; set_arrays(self.m, A, tris_of(self.m)); renormal(self.m)
            if fn is not None: A = arrays(self.m); soften(A, P, fn); set_arrays(self.m, A, tris_of(self.m))
        else:
            self.entry[1]['positions'][:, :3] = P - self.off
            if fn is not None: soften(self.entry[1], P, fn)
def soften(A, P, fn, W=1.2):
    """normals turned towards the vertical within W of the cut plane (vertical on it): the two arms' surfaces are separate meshes, their normals did not agree on the cut
    and a crease showed along it (render of 24 Dec)"""
    d = np.abs(fn(P)); k = d < W
    if not k.any() or 'normals' not in A: return
    w = ((1.0 - d[k] / W) ** 2)[:, None]; n = A['normals'][k, :3] * (1 - w) + np.array([0.0, 1.0, 0.0]) * w; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); A['normals'][k, :3] = n
    if 'tangents' in A: tg = np.cross(n, [0, 0, 1.0]); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); A['tangents'][k, :3] = tg
    if 'binormals' in A and 'tangents' in A: A['binormals'][k, :3] = np.cross(n, A['tangents'][k, :3])
SMP = np.arange(-70.0, 70.0001, 0.25)
def blend_recipe(hA, hB, fn):
    """top envelopes of the two sides' rubble on the cut plane, and the height both are brought to (their mean where both exist)"""
    def env(hs):
        sg = []
        for h in hs:
            P, T = h.get(); d = np.abs(fn(P))
            for t in T:
                for i in range(3):
                    u, w = t[i], t[(i + 1) % 3]
                    if d[u] < 1e-4 and d[w] < 1e-4: sg.append((P[u], P[w]))
        return envelope(sg, fn, SMP)
    eA, eB = env(hA), env(hB); both = np.isfinite(eA) & np.isfinite(eB)
    return dict(A=eA, B=eB, tgt=np.where(both, (eA + eB) / 2, np.nan), step=float(np.nanmax(np.abs(np.where(both, eA - eB, np.nan)))) if both.any() else 0.0, n=int(both.sum()))
def blend_apply(hs, side, rec, fn, W=3.0):
    """every vertex within W of the plane is moved in height by (target - own envelope) at its place along the plane, fading with the distance to the plane"""
    own = np.where(np.isfinite(rec[side]), rec[side], np.nan); dlt = rec['tgt'] - own; ok = np.isfinite(dlt); n = 0
    if not ok.any(): return 0
    for h in hs:
        P, T = h.get(); P = P.copy(); d = np.abs(fn(P)); near = d < W
        if not near.any(): continue
        s = (P[near, 0] - fn.K[0]) * fn.m[0] + (P[near, 2] - fn.K[1]) * fn.m[1]
        dy = np.interp(s, SMP[ok], dlt[ok], left=0.0, right=0.0); cov = np.interp(s, SMP, ok.astype(float)) > 0.5          # only where both sides exist
        w = (1.0 - d[near] / W) ** 2; P[near, 1] += np.where(cov, dy * w, 0.0); h.put(P, fn); n += int(near.sum())
    return n

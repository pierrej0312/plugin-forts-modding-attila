# -*- coding: utf-8 -*-
"""20 Dec 2026: damaged and destroyed states of the terre-plein salient corner, COMPOSED from the compiled files of the terre-plein straight
(same section, same falls), like its tech (tech_corner_terreplein.py): arm 1 = the straight moved by -10 m in x, arm 2 = the straight turned a
quarter (x, z) -> (-20 + z, 10 - x); both cut on the diagonal F = z - x - 20 (arm 1 keeps F <= 0, arm 2 F >= 0).
- static models: triangles clipped on the diagonal (all vertex fields interpolated);
- animated models (.anim v5, skeleton 'building', one bone per falling block, vertices around the bone's start position): arm 2 turned
  (vertices and normals by R, translations R T + t, rotations q Q q^-1); a moving block is kept by the arm whose side holds its start centre;
  the static bone of each arm is clipped and becomes bone 0; arm 2's bones follow arm 1's;
- the straight's end piece that falls in the corner (arm 1: piece02, arm 2: piece03) goes into piece01: its intact model is static in the
  first fall, its own fall joins the second fall, its broken state joins the destroyed state;
- destroyed state: the outer quadrant x < -20, z < 0 (beyond both arms) gets a mitred fill of scree (height = profile at max(u, v), ridge on the diagonal), whose profile is read on the straight's
  scree at x = 0 (same rubble material, UV 20.48 m planar like destr2, clean dirt texel);
- the end pieces at the free ends: piece03 = arm 1 of the straight's piece03, piece02 = arm 2 of its piece02 (moved only).
The damaged / destroyed models keep the straight's dirt mask (their UV1 is the straight's). Not tested in game.
usage: python3 coin_tp_etats.py <straight compiles dir> <out dir>"""
import sys, os, copy, math, glob, shutil
import numpy as np
exec(open('/root/w/geo/kit2/fmt_stub.py').read()); import io_scene_rmv2.rmv2_format as F, io_scene_rmv2.anim_format as af
SRC, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
S = 'crusader_jerusalem_fort_straight_terreplein_'; C = 'crusader_jerusalem_fort_external_corner_terreplein_'
R1 = np.eye(3, dtype=np.float64); t1 = np.array([-10.0, 0.0, 0.0])
R2 = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], np.float64); t2 = np.array([-20.0, 0.0, 10.0])
ARMS = {1: (R1, t1, +1.0), 2: (R2, t2, -1.0)}
def side(p, s): return s * (p[..., 2] - p[..., 0] - 20.0)          # <= 0: keep
VEC = ('normals', 'tangents', 'binormals')
FIELDS = ('positions', 'normals', 'tangents', 'binormals', 'uv0', 'uv1', 'colours')
def load(n): return F.load(open(f'{SRC}/{S}{n}.rigid_model_v2', 'rb').read())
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
def clip(A, tris, fn):
    """keep fn(p) <= 0; crossing triangles split, every field interpolated"""
    P = A['positions'][:, :3]; d = fn(P); out = {k: list(v) for k, v in A.items()}; T = []
    def lerp(i, j):
        t = d[i] / (d[i] - d[j]); k = len(out['positions'])
        for f in out: out[f].append(A[f][i] + t * (A[f][j] - A[f][i]))
        return k
    for a, b, c in tris:
        ins = [d[v] <= 1e-7 for v in (a, b, c)]
        if all(ins): T.append((a, b, c)); continue
        if not any(ins): continue
        poly = []; V = (a, b, c)
        for i in range(3):
            u, w = V[i], V[(i + 1) % 3]
            if d[u] <= 1e-7: poly.append(u)
            if (d[u] <= 1e-7) != (d[w] <= 1e-7): poly.append(lerp(u, w))
        for i in range(1, len(poly) - 1): T.append((poly[0], poly[i], poly[i + 1]))
    B = {k: np.array(v) for k, v in out.items()}
    used = sorted({v for t in T for v in t}); remap = {v: i for i, v in enumerate(used)}
    return {k: v[used] for k, v in B.items()}, [(remap[a], remap[b], remap[c]) for a, b, c in T]
def tris_of(m): return np.asarray(m.mesh.indices, np.int64).reshape(-1, 3).tolist()
def static_arm(r, arm, clipit=True):
    """all models of a static file (all LODs) moved to an arm and clipped"""
    R, t, s = ARMS[arm]; out = []
    for lod in r.lods:
        L = []
        for m in lod.models:
            A = transform(arrays(m), R, t); T = tris_of(m)
            if clipit: A, T = clip(A, T, lambda P: side(P, s))
            if not T: continue
            n = copy.deepcopy(m); set_arrays(n, A, T); L.append(n)
        out.append(L)
    return out
def merge_static(name, parts, extra=None):
    """parts: lists of per-LOD model lists; the first file gives the LOD headers"""
    base = parts[0][0]
    r = parts[0][1]; r = copy.deepcopy(r)
    for li, lod in enumerate(r.lods):
        lod.models = [m for p in parts for m in (p[2][li] if li < len(p[2]) else p[2][-1])]
        if extra: lod.models += extra(li)
    open(f'{OUT}/{C}{name}.rigid_model_v2', 'wb').write(F.save(r)); return sum(len(l.models) for l in r.lods)
# ---------------- animated files
def qmul(a, b):
    ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def quat_of(R):
    w = math.sqrt(max(0.0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])
def rotq(q, v):
    qv = np.concatenate([v, [0.0]]); qc = q * np.array([-1, -1, -1, 1]); return qmul(qmul(q, qv), qc)[:3]
assert np.allclose(rotq(quat_of(R2), np.array([1.0, 0, 0])), R2 @ [1.0, 0, 0], atol=1e-9)
def anim_arm(stem, arm, keep_static=True):
    """models (single LOD) and tracks of an animated file moved to an arm; returns static models, moving (model list, T, Q) per bone"""
    R, t, s = ARMS[arm]; q = quat_of(R); qc = q * np.array([-1, -1, -1, 1])
    r = load(stem + '_anim'); a = af.load(open(f'{SRC}/{S}{stem}_anim.anim', 'rb').read()); ra = af.resolve_all(a)
    T = np.array(ra.translations, np.float64); Q = np.array(ra.rotations, np.float64); nb = T.shape[1]
    mov = np.abs(T - T[0:1]).max(axis=(0, 2)) > 1e-4
    rub = {mm.material.matrix_index for mm in r.lods[0].models if 'rubble' in mm.material.get_texture(0)}
    SLIDE = {b: bool(mov[b] and b in rub and np.allclose(Q[:, b], Q[0:1, b], atol=1e-4) and np.abs(T[:, b, 1] - T[0, b, 1]).max() < 1e-3) for b in range(nb)}
    T2 = T @ R.T + t; Q2 = qmul(qmul(np.broadcast_to(q, Q.shape), Q), np.broadcast_to(qc, Q.shape))
    static, bones = [], {}
    for m in r.lods[0].models:
        b = m.material.matrix_index; A = arrays(m); Tr = tris_of(m)
        if not mov[b]:
            if not keep_static: continue
            A['positions'][:, :3] += T[0, b]; A = transform(A, R, t); A, Tr = clip(A, Tr, lambda P: side(P, s))
            if Tr: n = copy.deepcopy(m); set_arrays(n, A, Tr); n.material.matrix_index = 0; static.append(n)
            continue
        A = transform(A, R, t, pos_t=False)          # vertices around the bone: turned only
        if SLIDE[b]:          # 20 Dec: the scree slides 8 m out without turning and is wider than the wall: cut on the diagonal at its FINAL place
            A['positions'][:, :3] += T2[-1, b]; A, Tr = clip(A, Tr, lambda P: side(P, s)); A['positions'][:, :3] -= T2[-1, b]
            if not Tr: continue
        bones.setdefault(b, []).append((m, A, Tr))
    out = []
    for b, lst in bones.items():
        start = np.concatenate([A['positions'][:, :3] for _, A, _ in lst]).mean(0) + T2[0, b]
        if not SLIDE[b] and side(start[None, :], s)[0] > 0: continue          # this block belongs to the other arm
        out.append((lst, T2[:, b], Q2[:, b]))
        if SLIDE[b]: SLIDES.append((arm, T2[:, b] - T2[-1, b]))
    return r, a, static, out
def write_anim(name, ref_r, ref_a, statics, moving):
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
    open(f'{OUT}/{C}{name}.rigid_model_v2', 'wb').write(F.save(r)); open(f'{OUT}/{C}{name}.anim', 'wb').write(af.save(a5))
    return len(models), T.shape[1]
rep = {}
SLIDES = []          # (arm, displacement to the final place per frame) of the sliding screes
# piece01, first fall (intact -> damaged): straight piece01 fall on each arm + the end piece of the corner, intact and static
r1, a1, st1, mv1 = anim_arm('piece01_destruct01', 1); _, _, st2, mv2 = anim_arm('piece01_destruct01', 2)
ends1 = [m for L in static_arm(load('piece02_destruct01'), 1)[:1] for m in L] + [m for L in static_arm(load('piece03_destruct01'), 2)[:1] for m in L]
for m in ends1: m.material.matrix_index = 0
rep['p01_d01_anim'] = write_anim('piece01_destruct01_anim', r1, a1, st1 + st2 + ends1, mv1 + mv2)
# piece01, damaged state: straight piece01 damaged + the corner's end piece intact
d02 = load('piece01_destruct02')
rep['p01_d02'] = merge_static('piece01_destruct02', [(None, d02, static_arm(d02, 1)), (None, d02, static_arm(d02, 2)),
                                                    (None, d02, static_arm(load('piece02_destruct01'), 1)), (None, d02, static_arm(load('piece03_destruct01'), 2))])
# piece01, second fall (damaged -> destroyed): straight piece01 second fall + the end piece's own fall, on each arm
SLIDES.clear(); ra_, aa, sa1, ma1 = anim_arm('piece01_destruct02', 1); _, _, sa2, ma2 = anim_arm('piece01_destruct02', 2)
_, _, se1, me1 = anim_arm('piece02_destruct01', 1, keep_static=False); _, _, se2, me2 = anim_arm('piece03_destruct01', 2, keep_static=False)          # 20 Dec: its standing stub is not kept (no column at the corner to hide it)
FILL_ANIM = []
rep['p01_d02_anim'] = None
# piece01, destroyed state: straight destroyed + the end piece broken, + quarter cone of scree in the outer quadrant
d03 = load('piece01_destruct03')
rub = next(m for m in d03.lods[0].models if 'rubble' in m.material.get_texture(0))
RA = arrays(rub); RT = tris_of(rub); P = RA['positions']
def profil(dd):
    """height of the straight's scree at x = 0, z = -dd (highest rubble triangle over the point)"""
    best = None
    for a, b, c in RT:
        pa, pb, pc = P[a], P[b], P[c]; x, z = 0.0, -dd
        det = (pb[2] - pc[2]) * (pa[0] - pc[0]) + (pc[0] - pb[0]) * (pa[2] - pc[2])
        if abs(det) < 1e-12: continue
        l1 = ((pb[2] - pc[2]) * (x - pc[0]) + (pc[0] - pb[0]) * (z - pc[2])) / det; l2 = ((pc[2] - pa[2]) * (x - pc[0]) + (pa[0] - pc[0]) * (z - pc[2])) / det; l3 = 1 - l1 - l2
        if min(l1, l2, l3) >= -1e-6:
            y = l1 * pa[1] + l2 * pb[1] + l3 * pc[1]; best = y if best is None else max(best, y)
    return best
DS = [0.0] + [0.5 * k for k in range(1, 81)]; PR = [(d, profil(d)) for d in DS]; PR = [(d, y) for d, y in PR if y is not None]
DMAX = PR[-1][0]; print('profil eboulis', [(d, round(y, 2)) for d, y in PR[::8]], 'jusqu a', DMAX)
def cone(li):
    """mitred fill of the outer quadrant x < -20, z < 0: height = straight profile at max(u, v), u = -20 - x, v = -z (ridge on the diagonal u = v)"""
    step = 1 if li < 3 else 3; G = PR[::step] if PR[::step][-1] == PR[-1] else PR[::step] + [PR[-1]]
    ds = [d for d, _ in G]; hy = dict(G); n_ = len(ds)
    pos, uv, idx = [], [], []
    for i in range(n_):
        for j in range(n_):
            u, v = ds[i], ds[j]; x, z = -20.0 - u, -v; y = hy[ds[max(i, j)]]; pos.append((x, y, z)); uv.append((x / 20.48, z / 20.48))
    for i in range(n_ - 1):
        for j in range(n_ - 1):
            a, b, c, e = i * n_ + j, (i + 1) * n_ + j, i * n_ + j + 1, (i + 1) * n_ + j + 1
            idx += [(a, b, e), (a, e, c)]          # split along u = v: the ridge is an edge
    n = copy.deepcopy(rub); A = {f: np.zeros((len(pos), arrays(rub)[f].shape[1])) for f in arrays(rub)}
    A['positions'][:, :3] = pos; A['uv0'][:, :2] = uv; A['uv1'][:, :2] = 0.0005
    if 'colours' in A: A['colours'][:] = np.asarray(rub.mesh.colours)[0]
    Pp = np.array(pos)
    nrm = np.zeros((len(pos), 3))
    for a, b, c in idx: nn = np.cross(Pp[b] - Pp[a], Pp[c] - Pp[a]); nrm[[a, b, c]] += nn
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    if nrm[:, 1].mean() < 0: nrm = -nrm; idx = [(a, c, b) for a, b, c in idx]
    A['normals'][:, :3] = nrm
    if 'tangents' in A: tg = np.cross(nrm, [0, 0, 1.0]); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); A['tangents'][:, :3] = tg
    if 'binormals' in A: A['binormals'][:, :3] = np.cross(nrm, A['tangents'][:, :3])
    set_arrays(n, A, idx); return [n]
rep['p01_d03'] = merge_static('piece01_destruct03', [(None, d03, static_arm(d03, 1)), (None, d03, static_arm(d03, 2))], extra=cone)          # 20 Dec: without the end piece's broken stub (it stood out of the scree)
# second fall, written after the fill exists: the fill slides with both screes, (dx of arm 2, dz of arm 1) per frame
print('eboulis glissants de la seconde chute', [a_ for a_, _ in SLIDES]); d1 = next(dd for a_, dd in SLIDES if a_ == 1); d2 = next(dd for a_, dd in SLIDES if a_ == 2)
TF = np.stack([d2[:, 0], np.zeros(len(d1)), d1[:, 2]], 1); fm = cone(3)[0]
fill = (fm, arrays(fm), tris_of(fm))
print('glissement eboulis : depart', TF[0].round(2), 'fin', TF[-1].round(2))
rep['p01_d02_anim'] = write_anim('piece01_destruct02_anim', ra_, aa, sa1 + sa2 + se1 + se2, ma1 + ma2 + me1 + me2 + [([fill], TF, np.tile([0.0, 0.0, 0.0, 1.0], (len(TF), 1)))])
# end pieces at the free ends: moved only
for cn, sn, arm in (('piece03', 'piece03', 1), ('piece02', 'piece02', 2)):
    for st in ('destruct01', 'destruct02'):
        r = load(f'{sn}_{st}'); merge_static(f'{cn}_{st}', [(None, r, static_arm(r, arm, clipit=False))])
    _, a_, s_, m_ = anim_arm(f'{sn}_destruct01', arm)          # the end pieces lie wholly on their arm's side: the clip keeps them whole
    r_ = load(f'{sn}_destruct01_anim'); rep[cn + '_anim'] = write_anim(f'{cn}_destruct01_anim', r_, a_, s_, m_)
# metas: copied (their dust volumes stay at the straight's place: to redo)
for f in glob.glob(f'{SRC}/{S}*.meta'):
    shutil.copy(f, f'{OUT}/{C}' + os.path.basename(f)[len(S):])
print('ETATS', rep)

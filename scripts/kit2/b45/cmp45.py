# -*- coding: utf-8 -*-
"""24 Dec 2026: does a fall start from the state before it, and end on the state after it? Any frame of an animated file against static files, without Blender
(the rays of anim_depart.py are tied to the frame of a straight wall; the 45 degree pieces need the world frame).
Five parallel projections (from above, and along +x, -x, +z, -z), 0.5 m grid: first surface met and its texture family. A cell differs when the depth of the first
surface changes by more than 0.25 m, or its family changes (stone / floor / break / rubble), or one side has a surface and the other none.
usage: python3 cmp45.py <frame: 0 | -1 | n> <anim model> -- <static>[@deg,tx,tz] ...      (@: the file is turned and moved first, e.g. a column building)
       python3 cmp45.py static <static> ... -- <static> ...                                  (two sets of static files)"""
import sys, os
import numpy as np
np.seterr(invalid='ignore')
sys.path.insert(0, '/root/w/geo/kit2/b45'); import biais_lib as L
FAM = (('stone', ('stonewall', 'stones', 'corners')), ('floor', ('walkway', 'floor')), ('break', ('damage', 'breaks')), ('rubble', ('rubble',)), ('wood', ('wood', 'bois', 'doors')))
def fam(m):
    t = L.tex(m); return next((i for i, (_, ks) in enumerate(FAM) if any(k in t for k in ks)), 9)
def soup_static(specs):
    P, T, K = [], [], []; n = 0
    for sp in specs:
        f, _, tr = sp.partition('@'); r = L.load(f); R = np.eye(3); t = np.zeros(3)
        if tr: d, tx, tz = [float(v) for v in tr.split(',')]; R = L.rot_y(d); t = np.array([tx, 0.0, tz])
        for m in r.lods[0].models:
            p = np.asarray(m.mesh.positions, np.float64)[:, :3] @ R.T + t; tri = np.asarray(m.mesh.indices, np.int64).reshape(-1, 3)
            P.append(p); T.append(tri + n); K.append(np.full(len(tri), fam(m))); n += len(p)
    return np.concatenate(P), np.concatenate(T), np.concatenate(K)
def soup_anim(model, frame):
    r = L.load(model); a = L.af.load(open(model[:-15] + '.anim', 'rb').read()); ra = L.af.resolve_all(a); Tt = np.array(ra.translations, np.float64); Q = np.array(ra.rotations, np.float64)
    P, T, K = [], [], []; n = 0
    for m in r.lods[0].models:
        b = m.material.matrix_index; p = np.asarray(m.mesh.positions, np.float64)[:, :3] @ L.rotmat(Q[frame, b]).T + Tt[frame, b]; tri = np.asarray(m.mesh.indices, np.int64).reshape(-1, 3)
        P.append(p); T.append(tri + n); K.append(np.full(len(tri), fam(m))); n += len(p)
    return np.concatenate(P), np.concatenate(T), np.concatenate(K), len(Tt)
def zbuf(P, T, K, axis, sign, lo, n, step):
    """first surface along sign * axis on a grid of the two other axes; returns depth (sign * coordinate, smaller = nearer) and family"""
    ua, va = [k for k in range(3) if k != axis]; D = np.full(n, np.inf); F = np.full(n, -1)
    A_, B_, C_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    for a, b, c, k in zip(A_, B_, C_, K):
        u0 = max(0, int(np.ceil((min(a[ua], b[ua], c[ua]) - lo[0]) / step))); u1 = min(n[0] - 1, int(np.floor((max(a[ua], b[ua], c[ua]) - lo[0]) / step)))
        v0 = max(0, int(np.ceil((min(a[va], b[va], c[va]) - lo[1]) / step))); v1 = min(n[1] - 1, int(np.floor((max(a[va], b[va], c[va]) - lo[1]) / step)))
        if u1 < u0 or v1 < v0: continue
        det = (b[va] - c[va]) * (a[ua] - c[ua]) + (c[ua] - b[ua]) * (a[va] - c[va])
        if abs(det) < 1e-12: continue
        U, V = np.meshgrid(lo[0] + step * np.arange(u0, u1 + 1), lo[1] + step * np.arange(v0, v1 + 1), indexing='ij')
        l1 = ((b[va] - c[va]) * (U - c[ua]) + (c[ua] - b[ua]) * (V - c[va])) / det; l2 = ((c[va] - a[va]) * (U - c[ua]) + (a[ua] - c[ua]) * (V - c[va])) / det; l3 = 1 - l1 - l2
        ok = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        if not ok.any(): continue
        d = sign * (l1 * a[axis] + l2 * b[axis] + l3 * c[axis]); sub = D[u0:u1 + 1, v0:v1 + 1]; fs = F[u0:u1 + 1, v0:v1 + 1]; w = ok & (d < sub - 1e-9)
        sub[w] = d[w]; fs[w] = k
    return D, F
def compare(S1, S2, step=0.5, tol=0.25, ymin=0.3):
    lo3 = np.minimum(S1[0].min(0), S2[0].min(0)); hi3 = np.maximum(S1[0].max(0), S2[0].max(0)); lo3[1] = ymin          # under the ground nothing is seen
    out = {}
    for nm, axis, sign in (('above', 1, -1), ('+x', 0, 1), ('-x', 0, -1), ('+z', 2, 1), ('-z', 2, -1)):
        ua, va = [k for k in range(3) if k != axis]; lo = (lo3[ua] + step / 2, lo3[va] + step / 2); n = (max(1, int((hi3[ua] - lo3[ua]) / step)), max(1, int((hi3[va] - lo3[va]) / step)))
        D1, F1 = zbuf(*S1[:3], axis, sign, lo, n, step); D2, F2 = zbuf(*S2[:3], axis, sign, lo, n, step)
        if axis == 1:          # from above: what lies under the ground level does not count
            D1[D1 > -ymin] = np.inf; D2[D2 > -ymin] = np.inf
        h1, h2 = np.isfinite(D1), np.isfinite(D2); both = h1 & h2; rays = int((h1 | h2).sum())
        dd = both & (np.abs(np.where(both, D1 - D2, 0.0)) > tol); tx = both & ~dd & (F1 != F2); one = h1 ^ h2
        out[nm] = dict(rays=rays, depth=int(dd.sum()), largest=float(np.abs(np.where(dd, D1 - D2, 0.0)).max()) if dd.any() else 0.0, texture=int(tx.sum()), one_side=int(one.sum()))
    return out
if __name__ == '__main__':
    a = sys.argv[1:]; i = a.index('--'); left, right = a[:i], a[i + 1:]
    if left[0] == 'static': S1 = soup_static(left[1:]); lab = 'static'
    else:
        fr = int(left[0]); S1 = soup_anim(left[1], fr); lab = f'frame {fr} of {S1[3]}'
    S2 = soup_static(right); R = compare(S1, S2); tot = {k: sum(v[k] for v in R.values()) for k in ('rays', 'depth', 'texture', 'one_side')}
    print('CMP', os.path.basename(left[1])[-46:], lab, '| cells', tot['rays'], '| depth differs', tot['depth'], '| family differs', tot['texture'], '| one side only', tot['one_side'],
          '| %.2f %% differ' % (100.0 * (tot['depth'] + tot['texture'] + tot['one_side']) / max(1, tot['rays'])), '| largest depth gap %.2f' % max(v['largest'] for v in R.values()))
    if os.environ.get('DETAIL'): print('   ', {k: (v['rays'], v['depth'], v['texture'], v['one_side']) for k, v in R.items()})

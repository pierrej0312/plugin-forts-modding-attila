# LOD audit of compiled files: every LOD >= 1 against LOD 0, per texture set. usage: python audit_lod.py -- <out.json> <file> ...
import sys, os, json, re
sys.path.insert(0, '/root/w'); A = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import kit_destruction as KD, bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
OUT = A[0]; R = {}
def tris(o):
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; uvs = [l.data for l in me.uv_layers]; T = []
    for t in me.loop_triangles:
        P = [M @ me.vertices[v].co for v in t.vertices]; U = [[Vector((u[l].uv[0], u[l].uv[1], 0)) for l in t.loops] for u in uvs]
        a3 = ((P[1] - P[0]).cross(P[2] - P[0])).length / 2; n = (P[1] - P[0]).cross(P[2] - P[0]); T.append((P, U, a3, n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))))
    return T
def metrics(T, k=0):
    dens = []; ani = []; ar = []
    for P, U, a3, n in T:
        if a3 < 1e-6 or len(U) <= k: continue
        u = U[k]; e1, e2 = P[1] - P[0], P[2] - P[0]; d1, d2 = u[1] - u[0], u[2] - u[0]; au = abs(d1.x * d2.y - d1.y * d2.x) / 2
        dens.append(au / a3); ar.append(a3)
        # anisotropy: singular values of the 3D -> UV map
        x = e1.normalized(); y = (e2 - x * e2.dot(x)); ly = y.length
        if ly < 1e-9 or au < 1e-12: ani.append(99.0); continue
        y /= ly; A_ = np.array([[e1.length, e2.dot(x)], [0, ly]]); B_ = np.array([[d1.x, d2.x], [d1.y, d2.y]]); J = B_ @ np.linalg.inv(A_); s = np.linalg.svd(J, compute_uv=False); ani.append(float(s[0] / max(s[1], 1e-12)))
    return np.array(dens), np.array(ani), np.array(ar)
for f in A[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); KD.import_intact(f)
    L = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = re.search(r'_lod(\d)(?:\.\d+)?$', o.name); lod = int(m.group(1)) if m else 0
        tex = tuple(sorted(os.path.basename(t.path) for t in o.rmv2.textures if t.path)); L.setdefault(lod, {}).setdefault(tex, []).extend(tris(o))
    rep = {'lods': sorted(L), 'tris': {l: sum(len(v) for v in L[l].values()) for l in L}, 'pb': []}
    ref = {}
    for tex, T in L[0].items():
        bm = bmesh.new(); 
        for P, U, a3, n in T: bm.faces.new([bm.verts.new(p) for p in P])
        bm.faces.ensure_lookup_table(); ref[tex] = (BVHTree.FromBMesh(bm), T, [metrics(T, k) for k in range(len(T[0][1]))])
    for l in sorted(L):
        if l == 0: continue
        for tex in L[0]:
            if tex not in L[l]: rep['pb'].append(f'LOD{l}: texture set missing {tex[0][:40]}'); continue
        for tex, T in L[l].items():
            if tex not in ref: rep['pb'].append(f'LOD{l}: texture set absent from LOD0 {tex[:1]}'); continue
            bvh, T0, M0 = ref[tex]; tot = sum(t[2] for t in T) or 1e-9; far = 0; flip = 0; uvbad = [0.0] * len(M0)
            for P, U, a3, n in T:
                c = (P[0] + P[1] + P[2]) / 3; loc, nn, idx, dist = bvh.find_nearest(c)
                if loc is None or dist > 0.3: far += a3; continue
                P0, U0, _, n0 = T0[idx]
                if n.dot(n0) < 0 and not any(T0[i_][3].dot(n) > 0 for _, _, i_, _ in bvh.find_nearest_range(c, 0.05)): flip += a3
                for k in range(min(len(U), len(U0))):
                    uc = (U[k][0] + U[k][1] + U[k][2]) / 3; u0 = barycentric_transform(loc, P0[0], P0[1], P0[2], U0[k][0], U0[k][1], U0[k][2])
                    if (uc - u0).length > 0.02: uvbad[k] += a3
            for k in range(len(M0)):
                d0, a0, ar0 = M0[k]; d, a, ar = metrics(T, k)
                if len(d0) == 0 or len(d) == 0: continue
                med = np.median(d0[d0 > 0]) if (d0 > 0).any() else 0
                pd = float(ar[(d < 0.5 * med) | (d > 2 * med)].sum() / tot * 100) if med > 0 else 0.0; p0 = float(ar0[(d0 < 0.5 * med) | (d0 > 2 * med)].sum() / (ar0.sum() or 1) * 100) if med > 0 else 0.0
                pa = float(ar[a > 2].sum() / tot * 100); pa0 = float(ar0[a0 > 2].sum() / (ar0.sum() or 1) * 100); pu = uvbad[k] / tot * 100; nul = float(ar[d < 1e-9].sum() / tot * 100)
                lim = 1.0 if l <= 2 else 3.0
                nul0 = float(ar0[d0 < 1e-9].sum() / (ar0.sum() or 1) * 100)
                if pd - p0 > lim or pu > lim or nul - nul0 > 0.1: rep['pb'].append(f'LOD{l} uv{k} {tex[0][:34]}: density out {pd:.1f}% (LOD0 {p0:.1f}) stretch {pa:.1f}% (LOD0 {pa0:.1f}) uv differs from LOD0 {pu:.1f}% null {nul:.2f}%')
            bm2 = bmesh.new()
            for P, U, a3, n in T:
                if a3 > 1e-9: bm2.faces.new([bm2.verts.new(p) for p in P])
            bv2 = BVHTree.FromBMesh(bm2); t0 = sum(t[2] for t in T0) or 1e-9; hole = 0.0
            for P, U, a3, n in T0:
                c = (P[0] + P[1] + P[2]) / 3; loc, nn, idx, dist = bv2.find_nearest(c)
                if loc is None or dist > 0.3: hole += a3
            rep.setdefault('trous', {})[f'{l}:{tex[0][:20]}'] = round(hole / t0 * 100, 2)
            if hole / t0 * 100 > 1.0: rep['pb'].append(f'LOD{l} {tex[0][:34]}: {hole / t0 * 100:.1f}% of the LOD0 surface has no LOD surface within 0.3 m (hole)')
            if far / tot * 100 > 1.0: rep['pb'].append(f'LOD{l} {tex[0][:34]}: {far / tot * 100:.1f}% of the surface more than 0.3 m from LOD0')
            if flip / tot * 100 > 0.1: rep['pb'].append(f'LOD{l} {tex[0][:34]}: {flip / tot * 100:.2f}% faces turned against LOD0')
    R[os.path.basename(f)] = rep; print('AUDIT', os.path.basename(f), rep['tris'], 'problems', len(rep['pb'])); [print('    ', p) for p in rep['pb']]; sys.stdout.flush()
json.dump(R, open(OUT, 'w'), indent=1); os._exit(0)

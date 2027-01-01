# -*- coding: utf-8 -*-
"""Distance between corner-chain overlay plates and the stone behind them, in compiled models (.rigid_model_v2).

Rule of the author (24 Dec 2026): chain plates stand a little OFF the wall, never embedded in it.
A plate that is coplanar with the stone, or behind it, flickers or disappears.

For every LOD of each file, the script looks at each chain triangle from 6 cm in front of it and measures
where the first other surface of the same piece lies: behind the plate (good), in its plane, or in front of it.
A chain mesh is recognised as the stone-atlas mesh that also carries the `test_white` texture.

Positions are stored as plain half floats: the grid is 0.98 mm between 1 and 2 m from the model origin,
1.95 mm (2-4 m), 3.9 mm (4-8 m), 7.8 mm (8-16 m), 15.6 mm (16-32 m). An offset smaller than the grid at the
place of the plate can come out as zero.

Usage: RMV2_ADDON=<folder holding io_scene_rmv2> python3 chain_offset.py <file.rigid_model_v2> [...]
Exit code 1 if any plate area is coplanar with the stone or behind it. Reads only."""
import sys, os
import numpy as np
A = os.environ.get('RMV2_ADDON', '')
sys.path.insert(0, os.path.join(A, 'io_scene_rmv2')); sys.path.insert(0, A)
import rmv2_format as rf

def hits(orig, dirs, T, maxd):
    out = np.full(len(orig), np.inf)
    if len(T) == 0: return out
    v0 = T[:, 0]; e1 = T[:, 1] - v0; e2 = T[:, 2] - v0
    for s in range(0, len(orig), 48):
        o = orig[s:s + 48, None, :]; d = dirs[s:s + 48, None, :]
        p = np.cross(d, e2[None]); det = (e1[None] * p).sum(-1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        t = o - v0[None]; u = (t * p).sum(-1) * inv; q = np.cross(t, e1[None]); v = (d * q).sum(-1) * inv; w = (e2[None] * q).sum(-1) * inv
        good = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (w > 1e-6) & (w <= maxd)
        out[s:s + 48] = np.where(good, w, np.inf).min(axis=1)
    return out

def measure(path, start=0.06, reach=0.30):
    m = rf.load(open(path, 'rb').read()); rows = []
    for li, lod in enumerate(m.lods):
        other = []; C = []; N = []
        for mm in lod.models:
            tx = [str(t) for t in mm.material.textures]
            P = mm.mesh.positions.astype(np.float64); I = mm.mesh.indices.reshape(-1, 3)
            if any('test_white' in t for t in tx) and any('stones_atlas_diffuse' in t for t in tx):
                C.append(P[I]); N.append(mm.mesh.normals.astype(np.float64)[I].mean(axis=1))
            else: other.append(P[I])
        if not C: continue
        C = np.concatenate(C); N = np.concatenate(N); S = np.concatenate(other) if other else np.zeros((0, 3, 3))
        g = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]); ar = np.linalg.norm(g, axis=1) / 2; k = ar > 1e-7
        C = C[k]; N = N[k]; g = g[k] / (2 * ar[k, None]); ar = ar[k]
        out = np.where(((g * N).sum(1) >= 0)[:, None], g, -g)          # outward side = side of the stored vertex normals
        c = C.mean(axis=1); tot = ar.sum()
        off = hits(c + start * out, -out, S, start + reach) - start      # > 0: stone behind the plate
        fin = np.isfinite(off); sh = lambda mk: 100 * float(ar[mk].sum()) / tot
        rows.append(dict(lod=li, area=float(tot), nothing=sh(~fin), in_front=sh(fin & (off < -0.0005)), coplanar=sh(fin & (np.abs(off) <= 0.0005)),
                         under6=sh(fin & (off > 0.0005) & (off < 0.006)), min_mm=1000 * float(off[fin].min()) if fin.any() else None,
                         med_mm=1000 * float(np.median(off[fin])) if fin.any() else None))
    return rows

if __name__ == '__main__':
    bad = False
    for p in sys.argv[1:]:
        rows = measure(p)
        if not rows: print(os.path.basename(p), ': no chain mesh'); continue
        for r in rows:
            flag = r['in_front'] > 0.05 or r['coplanar'] > 0.05
            bad |= flag
            print('%s LOD%d: chain area %.1f m2 | stone in front of the plate %.1f %% | coplanar %.1f %% | 0.5 to 6 mm behind %.1f %% | median %.1f mm, min %.1f mm%s' % (
                os.path.basename(p), r['lod'], r['area'], r['in_front'], r['coplanar'], r['under6'], r['med_mm'] or 0, r['min_mm'] or 0, '   <-- EMBEDDED' if flag else ''))
    sys.exit(1 if bad else 0)

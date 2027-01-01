# -*- coding: utf-8 -*-
"""Write a TEST copy of a compiled model (.rigid_model_v2) in which the corner-chain plates stand off the stone
by at least two steps of the position grid (15.6 mm within 16 m of the model origin, 31.2 mm between 16 and 32 m),
at every LOD. Only the positions of the chain meshes change; every other mesh is written back byte for byte.
Each planar group of plates is moved as a whole along its normal, by a whole number of grid steps.

Usage: RMV2_ADDON=<folder holding io_scene_rmv2> python3 chain_push.py <out_dir> <file.rigid_model_v2> [...]
Never writes over its input."""
import sys, os, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_offset as co
rf = co.rf
START = 0.05; REACH = 0.30; MIN_GAP = 0.0156; CAP = 0.08   # START: geometry more than 5 cm in front of a plate (corbels, string courses) is an overhang, not the wall
BARY = np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.9,.05,.05],[.05,.9,.05],[.05,.05,.9]])

def is_chain(mm):
    tx = [str(t) for t in mm.material.textures]
    return any('test_white' in t for t in tx) and any('stones_atlas_diffuse' in t for t in tx)

def step_at(maxabs):
    return 2.0 ** (math.floor(math.log2(max(maxabs, 1e-6))) - 10)

def groups_of(P, Nv, I):
    T = P[I]; g = np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0]); ar = np.linalg.norm(g, axis=1)/2
    ok = ar > 1e-7; n = np.zeros_like(g); n[ok] = g[ok]/(2*ar[ok,None])
    nv = Nv[I].mean(axis=1); out = np.where(((n*nv).sum(1) >= 0)[:,None], n, -n)
    G = collections.defaultdict(list)
    for t in np.nonzero(ok)[0]:
        key = (tuple(np.round(out[t], 2)), round(float((out[t]*T[t].mean(axis=0)).sum()), 3))
        G[key].append(t)
    return T, out, ar, G

def gaps(T, out, G, S, start_of=None):
    res = {}
    for key, ts in G.items():
        ts = np.array(ts); pts = (BARY[None,:,:,None] * T[ts][:,None,:,:]).sum(axis=2).reshape(-1, 3)
        o = np.repeat(out[ts], len(BARY), axis=0)
        st = START if start_of is None else start_of.get(key, START)
        off = co.hits(pts + st*o, -o, S, st + REACH) - st
        fin = np.isfinite(off)
        res[key] = (float(off[fin].min()) if fin.any() else None, float(np.median(off[fin])) if fin.any() else None)
    return res

def process(path, out_dir):
    b = open(path, 'rb').read(); m = rf.load(b); log = []
    corner = [0]
    assert rf.save(rf.load(b)) == b, 'the writer does not give the file back identical'
    for li, lod in enumerate(m.lods):
        S = [mm.mesh.positions.astype(np.float64)[mm.mesh.indices.reshape(-1,3)] for mm in lod.models if not is_chain(mm)]
        S = np.concatenate(S) if S else np.zeros((0,3,3))
        for mm in lod.models:
            if not is_chain(mm): continue
            I = mm.mesh.indices.reshape(-1,3); Nv = mm.mesh.normals.astype(np.float64)
            total = {}                                   # original group -> move applied so far
            orig = {}                                    # current group key -> original group key
            for it in range(3):
                P = mm.mesh.positions.astype(np.float64); T, out, ar, G = groups_of(P, Nv, I)
                if it == 0: orig = {k: k for k in G}
                else:
                    cur = {}
                    for k in G:
                        for k0, d in total.items():
                            if k[0] == k0[0] and abs(k[1] - (k0[1] + d)) < 0.004: cur[k] = k0
                    orig = cur
                # look from START in front of the ORIGINAL plane, never farther: what stands more than START in front of
                # the wall at this LOD (string course, corbels) is an overhang, and the plate does not chase it
                start_of = {k: START - total.get(orig.get(k), 0.0) for k in G}      # may be negative: the ray then starts behind the plate, at the end of the window
                gp = gaps(T, out, G, S, start_of)
                disp = np.zeros_like(P); moved = 0
                for key, ts in G.items():
                    k0 = orig.get(key)
                    if k0 is None: continue
                    gmin, gmed = gp[key]; vid = np.unique(I[np.array(ts)].ravel()); n = np.array(key[0], float)
                    ax = int(np.argmax(np.abs(n))); s = step_at(float(np.abs(P[vid][:, ax]).max()))
                    target = max(2*s, MIN_GAP); area = float(ar[np.array(ts)].sum())
                    if it == 0: log.append(['LOD%d' % li, key, area, gmin, gmed, s, target, 0.0, None]); total[key] = 0.0
                    if gmin is None: continue
                    if gmin < target - 1e-4 and total[k0] < CAP:
                        d = math.ceil((target - gmin) / s - 1e-6) * s
                        disp[vid] += d * n; moved += 1; total[k0] += d
                        dist = P @ n - key[1]; other = np.ones(len(P), bool); other[vid] = False
                        near = other & (np.abs(dist) < 0.04) & (np.abs(Nv @ n) < 0.5)      # corner vertices of the neighbouring face follow
                        disp[near] += d * n; corner[0] += int(near.sum())
                        for r in log:
                            if r[0] == 'LOD%d' % li and r[1] == k0: r[7] = total[k0]
                if not moved: break
                mm.mesh.positions = (P + disp).astype(np.float16).astype(np.float32); mm.mesh.raw_block = None
            P = mm.mesh.positions.astype(np.float64); T, out, ar, G = groups_of(P, Nv, I)
            fin_start = {}
            for k in G:
                for k0, d in total.items():
                    if k[0] == k0[0] and abs(k[1] - (k0[1] + d)) < 0.004: fin_start[k] = START - d; orig[k] = k0
            gp = gaps(T, out, G, S, fin_start)
            for r in log:
                if r[0] != 'LOD%d' % li: continue
                for k in G:
                    if orig.get(k) == r[1]: r[8] = gp[k][0]
    out = rf.save(m)
    os.makedirs(out_dir, exist_ok=True); q = os.path.join(out_dir, os.path.basename(path))
    assert os.path.abspath(q) != os.path.abspath(path), 'output would overwrite the input'
    open(q, 'wb').write(out)
    # what changed: every non-chain mesh identical, chain meshes: only positions
    m0 = rf.load(b); m1 = rf.load(out); same_other = True; same_attr = True; nch = 0; maxmove = 0.0
    for l0, l1 in zip(m0.lods, m1.lods):
        for a, c in zip(l0.models, l1.models):
            if is_chain(a):
                nch += 1
                same_attr &= bool(np.array_equal(a.mesh.indices, c.mesh.indices) and np.array_equal(a.mesh.uv0, c.mesh.uv0) and np.array_equal(a.mesh.uv1, c.mesh.uv1) and np.array_equal(a.mesh.normals, c.mesh.normals) and np.array_equal(a.mesh.colours, c.mesh.colours))
                maxmove = max(maxmove, float(np.linalg.norm(a.mesh.positions.astype(np.float64) - c.mesh.positions.astype(np.float64), axis=1).max()))
            else:
                same_other &= (a.mesh.raw_block == c.mesh.raw_block)
    return q, len(b), len(out), log, same_other, same_attr, nch, maxmove, corner[0]

if __name__ == '__main__':
    out_dir = sys.argv[1]
    for p in sys.argv[2:]:
        q, n0, n1, log, so, sa, nch, mv, nc = process(p, os.path.join(out_dir, os.path.basename(os.path.dirname(p))))
        print('==', os.path.basename(p), '| %d -> %d bytes | other meshes identical: %s | chain meshes %d, their UV, normals, colours and faces identical: %s | largest move of a vertex %.1f mm | corner vertices of neighbouring plates carried along: %d' % (n0, n1, so, nch, sa, 1000*mv, nc))
        for lodn in sorted({r[0] for r in log}):
            rows = [r for r in log if r[0] == lodn]
            mvd = [r for r in rows if r[7] > 0]; none = [r for r in rows if r[3] is None]
            worst = min((r[8] for r in rows if r[8] is not None), default=None)
            print('   %s: %d plate groups, %d moved (area %.1f of %.1f m2), moves %s mm | smallest gap after %s mm | groups without stone behind: %d (%.1f m2)%s' % (
                lodn, len(rows), len(mvd), sum(r[2] for r in mvd), sum(r[2] for r in rows), sorted({round(1000*r[7],1) for r in mvd}), ('%.1f' % (1000*worst)) if worst is not None else '-', len(none), sum(r[2] for r in none),
                '   <-- move over %d mm' % int(CAP*1000) if any(r[7] > CAP for r in rows) else ''))

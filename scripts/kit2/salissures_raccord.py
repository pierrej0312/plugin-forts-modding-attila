# level-matches the dirt masks of neighbouring citadel buildings at every junction (masks only, models and UVs untouched).
# Near a junction (D m), each texel of building a is shifted by share * (1 - d/D) * (low-frequency dirt of b at the junction - low-frequency dirt of a at the junction),
# measured on visible coplanar faces at the same height. share = 0.5 each; a building in FIXED keeps its mask and its neighbour takes the whole step
# (p1 and p2 are one model: the walls, towers and blocks adapt to them, author 14 Dec).
import numpy as np, glob, os, sys, json
from scipy.spatial import cKDTree
from PIL import Image
W = '/root/w/geo/kit2'; SRC = os.environ.get('MASKDIR', W); OUT = '/tmp/sal0/new'; D = float(os.environ.get('DIST', 4.0)); K = 48
FIXED = set(os.environ.get('FIXED', 'p1,p2').split(','))
PT = {}; 
for f in sorted(glob.glob('/tmp/sal0/pts_*.npz')):
    k = os.path.basename(f)[4:-4]
    if '@' in k: continue
    z = np.load(f); m = z['vis']; PT[k] = (z['pos'][m].astype(np.float64), z['nor'][m].astype(np.float64), z['val'][m].astype(np.float64))
TR = {k: cKDTree(np.c_[v[0], v[1] * 5]) for k, v in PT.items()}
ks = sorted(PT); rep = {}
for a in ks:
    if a in FIXED:
        Image.open(f'{SRC}/jerusalem_citadel_fort_{a}_dirtmask.png').save(f'{OUT}/jerusalem_citadel_fort_{a}_dirtmask.png'); continue
    t = np.load(f'/tmp/sal0/tex_{a}.npz'); cov = t['cover']; ys, xs = np.where(cov); P = t['pos'][ys, xs].astype(np.float64); N = t['nor'][ys, xs].astype(np.float64)
    im = np.asarray(Image.open(f'{SRC}/jerusalem_citadel_fort_{a}_dirtmask.png').convert('L'), np.float64).copy(); corr = np.zeros(len(P)); Pa, Na, Va = PT[a]
    for b in ks:
        if b == a: continue
        Pb, Nb, Vb = PT[b]
        if (Pa.min(0)[:2] > Pb.max(0)[:2] + D).any() or (Pb.min(0)[:2] > Pa.max(0)[:2] + D).any(): continue
        d, ib = TR[b].query(np.c_[P, N * 5], k=K, distance_upper_bound=D)
        ok = np.isfinite(d[:, 0]); idx = np.where(ok)[0]
        if len(idx) == 0: continue
        j0 = ib[idx, 0]; good = ((N[idx] * Nb[j0]).sum(1) > 0.95) & (np.abs(((P[idx] - Pb[j0]) * Nb[j0]).sum(1)) < 0.25); idx = idx[good]
        if len(idx) < 20: continue
        dd = d[idx]; ii = ib[idx]; use = np.isfinite(dd) & (dd <= dd[:, :1] + 0.8); ii = np.where(use, ii, 0)
        nb = use.sum(1); LFb = (Vb[ii] * use).sum(1) / nb
        pj = Pb[ib[idx, 0]]
        d2, ia = TR[a].query(np.c_[pj, N[idx] * 5], k=K, distance_upper_bound=1.2); use2 = np.isfinite(d2); ia = np.where(use2, ia, 0); na = use2.sum(1)
        LFa = (Va[ia] * use2).sum(1) / np.maximum(na, 1)
        g = (na >= 6) & (nb >= 6); idx = idx[g]
        share = 1.0 if b in FIXED else 0.5
        wgt = share * np.clip(1 - d[idx, 0] / D, 0, 1)
        corr[idx] += wgt * (LFb[g] - LFa[g]); rep[f'{a}<{b}'] = (int(len(idx)), round(float(np.abs(LFb[g] - LFa[g]).mean()), 1))
    old = im[ys, xs]; slit = np.abs(old - 102) < 1.5; new = np.where(slit, old, np.clip(old + corr, 10, 255)); im[ys, xs] = new
    val = im; filled = cov.copy()
    for _ in range(10):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v2 = np.roll(val, (dy, dx), (0, 1)); f2 = np.roll(filled, (dy, dx), (0, 1)); take = (~cov) & (~filled) & f2; val[take] = v2[take]; filled |= f2
    Image.fromarray(np.round(val).astype(np.uint8)).save(f'{OUT}/jerusalem_citadel_fort_{a}_dirtmask.png')
    print(a, 'texels modifies', int((np.abs(corr) > 1).sum()), 'sur', len(P), '| correction moyenne', round(float(np.abs(corr[np.abs(corr) > 1]).mean()) if (np.abs(corr) > 1).any() else 0, 1), '| max', round(float(np.abs(corr).max()), 1), flush=True)
json.dump(rep, open('/tmp/sal0/raccord.json', 'w'))

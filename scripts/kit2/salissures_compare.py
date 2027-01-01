# dirt continuity at every junction: mean mask value of the two strips (R m wide) on either side of the junction, per coplanar visible face and per 2 m of height
import numpy as np, glob, os, sys, json, collections
from scipy.spatial import cKDTree
SUF = os.environ.get('SUF', ''); R = float(os.environ.get('R', 1.0)); D = {}
for f in sorted(glob.glob(f'/tmp/sal0/pts_*{SUF}.npz')):
    k = os.path.basename(f)[4:-4]; k = k[:-len(SUF)] if SUF else k
    if '@' in k: continue
    z = np.load(f); m = z['vis']; D[k] = (z['pos'][m], z['nor'][m], z['val'][m])
out = []; ks = sorted(D)
def sect(N): return np.where(N[:, 2] > 0.7, 8, np.where(N[:, 2] < -0.7, 9, np.round(np.degrees(np.arctan2(N[:, 1], N[:, 0])) / 45).astype(int) % 8))
for i, a in enumerate(ks):
    Pa, Na, Va = D[a]; Ta = cKDTree(np.c_[Pa, Na * 5])
    for b in ks[i + 1:]:
        Pb, Nb, Vb = D[b]
        if (Pa.min(0)[:2] > Pb.max(0)[:2] + 2).any() or (Pb.min(0)[:2] > Pa.max(0)[:2] + 2).any(): continue
        Tb = cKDTree(np.c_[Pb, Nb * 5])
        def near(P1, N1, T2, P2, N2):
            d, i2 = T2.query(np.c_[P1, N1 * 5], distance_upper_bound=R); idx = np.where(np.isfinite(d))[0]; ok = np.zeros(len(P1), bool)
            ok[idx] = ((N1[idx] * N2[i2[idx]]).sum(1) > 0.95) & (np.abs(((P1[idx] - P2[i2[idx]]) * N2[i2[idx]]).sum(1)) < 0.2); return ok
        ok = near(Pa, Na, Tb, Pb, Nb); okb = near(Pb, Nb, Ta, Pa, Na)
        if ok.sum() < 30 or okb.sum() < 30: continue
        sa = sect(Na[ok]); sb = sect(Nb[okb])
        for s in range(10):
            A = ok.nonzero()[0][sa == s]; B = okb.nonzero()[0][sb == s]
            if len(A) < 30 or len(B) < 30: continue
            ctr = (Pa[A].mean(0) + Pb[B].mean(0)) / 2
            for z0 in range(0, 30, 2):
                za = A[(Pa[A][:, 2] >= z0) & (Pa[A][:, 2] < z0 + 2)]; zb = B[(Pb[B][:, 2] >= z0) & (Pb[B][:, 2] < z0 + 2)]
                if len(za) < 15 or len(zb) < 15: continue
                out.append(dict(a=a, b=b, sect=s, x=round(float(-ctr[0]), 1), z=round(float(-ctr[1]), 1), h=z0, va=round(float(Va[za].mean()), 1), vb=round(float(Vb[zb].mean()), 1), n=int(min(len(za), len(zb)))))
json.dump(out, open(f'/tmp/sal0/compare{SUF}.json', 'w'))
d = np.array([abs(o['va'] - o['vb']) for o in out]); print('bandes comparees', len(out), '| largeur', R, '| ecart moyen', round(d.mean(), 1), '| > 15 :', int((d > 15).sum()), '| > 25 :', int((d > 25).sum()), '| > 40 :', int((d > 40).sum()), '| > 60 :', int((d > 60).sum()))
J = collections.defaultdict(list)
for o in out: J[(o['a'], o['b'], o['sect'], o['x'], o['z'])].append(o)
print('faces en commun', len(J))
NM = {8: 'dessus', 9: 'dessous'}
for (a, b, s, x, z), L in sorted(J.items(), key=lambda t: -max(abs(o['va'] - o['vb']) for o in t[1])):
    mx = max(abs(o['va'] - o['vb']) for o in L); mean = np.mean([abs(o['va'] - o['vb']) for o in L])
    print(f"{a:11s} {b:11s} {NM.get(s, 'n %3d' % (s*45)):7s} ({x:6.1f};{z:7.1f}) max {mx:5.1f} moy {mean:5.1f} | " + ' '.join(f"{o['h']}:{o['va']:.0f}/{o['vb']:.0f}" for o in L))

# 19 dec (auteur) : relie les chemins de ronde de la citadelle pour la regle du jeu (WCE bridges.rs) :
# deux plateformes de batiments differents sont reliees si une arete a les deux memes coins (0,01414 m, 0,1 m en hauteur).
# 1) massif : 4 coins alignes sur le bout de p2 (straight_arches du kit, non modifie) ; 2) coins ajoutes sur les aretes
# alignees qui se chevauchent (p1-t2, m10b-t1, bastion-m6b). Travaille sur les tech compiles ; les modeles ne changent pas.
import sys, math, json, os
sys.path.insert(0, '/root/w'); import cs2rw
WM = '/root/w/wm/working_models'
src = open('/root/w/geo/kit2/cit_ensemble.py').read().split('\n'); blk = []
for l in src[14:]:
    if l.startswith('_V ='): break
    blk.append(l)
ns = {'os': os, 'json': json, 'PT': json.load(open('/root/w/cit/destr/final/table_de_pose.json')), 'P': 'jerusalem_citadel_fort_'}
exec('\n'.join(blk), ns); POSE = ns['POSE']
key = lambda k: 'crusader_jerusalem_fort_straight_arches' if k == 'p2' else 'crusader_jerusalem_fort_citadelle_' + k
path = lambda k: f'{WM}/{key(k)}/compiles/{key(k)}_tech.cs2.parsed'
def to_w(k, v):
    o, a = POSE[k][1], math.radians(POSE[k][2]); c, s = math.cos(a), math.sin(a)
    return [o[0] + c * v[0] - s * v[2], v[1], o[1] + s * v[0] + c * v[2]]
def to_l(k, w):
    o, a = POSE[k][1], math.radians(POSE[k][2]); c, s = math.cos(a), math.sin(a); x, z = w[0] - o[0], w[2] - o[1]
    return [c * x + s * z, w[1], -s * x + c * z]
D = {k: cs2rw.read(open(path(k), 'rb').read()) for k in ['p1', 't2', 't1', 'm10b', 'massif', 'm6b', 'bastion', 'p2']}
def polys(k):
    for pc in D[k]['pieces']:
        for ds in pc['destructs']:
            for q in ds['platforms']['polys']: yield ds['index'], q
log = []
# 1) massif sur p2 : coins de p2 au bout (z local du plan -20)
P2 = {}
for idx, q in polys('p2'):
    if idx: continue
    for v in q['verts']:
        w = to_w('p2', v)
        if abs(w[2] + 20.0) < 0.05: P2[round(w[0], 2)] = w
cible = {(19.59, -20.02): 19.59, (19.29, -20.01): 19.59, (13.3, -19.73): 13.59, (10.8, -19.61): 11.09}
for idx, q in polys('massif'):
    new = []
    for v in q['verts']:
        w = to_w('massif', v); kk = (round(w[0], 2), round(w[2], 2))
        if kk in cible:
            t = P2[cible[kk]]; log.append(('massif', idx, kk, (round(t[0], 3), round(t[2], 3)))); w = [t[0], w[1], t[2]]
        new.append(to_l('massif', w))
    out = []
    for v in new:
        if out and abs(out[-1][0] - v[0]) < 1e-4 and abs(out[-1][2] - v[2]) < 1e-4: continue
        out.append(v)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-4 and abs(out[0][2] - out[-1][2]) < 1e-4: out.pop()
    q['verts'] = out
# 2) coins ajoutes sur les aretes alignees
def insert(ka, kb):
    pts_b = [to_w(kb, v) for idx, q in polys(kb) if idx == 0 for v in q['verts']]
    n = 0
    for idx, q in polys(ka):
        W = [to_w(ka, v) for v in q['verts']]; res = []
        for i in range(len(W)):
            a, b = W[i], W[(i + 1) % len(W)]; res.append(a)
            dx, dz = b[0] - a[0], b[2] - a[2]; L = math.hypot(dx, dz)
            if L < 1e-6: continue
            ins = []
            for p in pts_b:
                t = ((p[0] - a[0]) * dx + (p[2] - a[2]) * dz) / L ** 2
                cross = abs((p[0] - a[0]) * dz - (p[2] - a[2]) * dx) / L
                if 0.002 < t * L < L - 0.002 and cross < 0.03:
                    y = a[1] + t * (b[1] - a[1])
                    if abs(p[1] - y) <= 0.1: ins.append((t, [a[0] + t * dx, y, a[2] + t * dz]))
            for t, p in sorted(ins, key=lambda x: x[0]):
                if all(math.hypot(p[0] - r[0], p[2] - r[2]) > 0.002 for r in res[-1:]): res.append(p); n += 1
        q['verts'] = [to_l(ka, w) for w in res]
    log.append((ka, kb, 'coins ajoutes', n))
for a, b in [('p1', 't2'), ('t2', 'p1'), ('m10b', 't1'), ('t1', 'm10b'), ('m6b', 'bastion'), ('bastion', 'm6b')]: insert(a, b)
for l in log: print(*l)
OUT = os.environ.get('OUT', '/tmp/jonc_out'); os.makedirs(OUT, exist_ok=True)
for k in ['p1', 't2', 't1', 'm10b', 'massif', 'm6b', 'bastion']:
    b = cs2rw.write(D[k]); cs2rw.read(b); open(f'{OUT}/{key(k)}_tech.cs2.parsed', 'wb').write(b)
print('ecrit dans', OUT)

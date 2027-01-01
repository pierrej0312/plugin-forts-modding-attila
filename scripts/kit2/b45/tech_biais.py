# -*- coding: utf-8 -*-
"""24 Dec 2026: tech file of a 45 degree piece, all states, COMPOSED from the tech of the kit straight wall like its models (biais_etats.py, plan in biais_cfg.py);
generalises tech_coin.py (the 90 degree corners).
- platforms: each arm's, cut on the mitre (or seam). At a bend they are first continued past the arm's end: every platform edge lying on the end x of the platforms gets a
  quad with the same heights, run far and mitred (flat walkway on the pilot wedge; scree with the profile it has there, like the scree extension of the model).
  The straight's end piece at the bend goes into piece01 (intact and damaged states);
- EF lines: each arm's, cut on the mitre; the three long rear lines are run to the mitre; each line is attached to the platform under its middle;
- hard01 / no-go: the footprint of the two pans (the straight's band, z -2 .. ZC) with mitred corners; ground_ad: the axis at ZG; only at the states where the straight has them;
- collision: the two arms' hulls + a prism for each pilot wedge that is not a sliver (intact and damaged states);
- destroyed state: the kit columns at the two FREE ends only (as vanilla), the scree platforms mitred;
- end pieces at the free ends: the straight's, moved.
Also writes <out>.listes.json: the EF and docking lists of the models_building row (docking lines: those of the vanilla row of the same piece).
usage: python3 tech_biais.py <name> <straight tech> <out tech>"""
import sys, os, copy, math, json
import numpy as np
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/kit2/b45')
import cs2rw, tech_common as TC, biais_cfg as CFG
name, SRC, OUT = sys.argv[1:4]
G = CFG.setup(name); bend = G['kind'] != 'seam'; key = 'crusader_jerusalem_fort_' + name
ZC = float(os.environ.get('ZC', '10.5')); ZG = float(os.environ.get('ZG', '5.0')); ZO = -2.0; FAR = 60.0
S = cs2rw.read(open(SRC, 'rb').read()); P = {pc['name']: pc for pc in S['pieces']}
K = G['K']; N = G['n']
def Ff(p): return (p[0] - K[0]) * N[0] + (p[2] - K[1]) * N[1]
class Arm:
    def __init__(s, g, sg): s.g = g; s.sg = sg; s.ux, s.uz, s.t, s.fe = g['ux'], g['uz'], g['t'], g['fe']
    def T(s, p): return [float(s.t[0] + p[0] * s.ux[0] + p[2] * s.uz[0]), float(p[1]), float(s.t[1] + p[0] * s.ux[1] + p[2] * s.uz[1])]
    def R(s, v): return [float(v[0] * s.ux[0] + v[2] * s.uz[0]), float(v[1]), float(v[0] * s.ux[1] + v[2] * s.uz[1])]
    def side(s, p): return s.sg * Ff(p)          # <= 0: this arm's side
A = Arm(G['A'], +1); B = Arm(G['B'], -1); ARMS = (A, B)
def endpc(fe): return 'piece03' if fe > 0 else 'piece02'
def lvl(pc, k): return sorted(P[pc]['destructs'], key=lambda x: x['index'])[k]
def clip(poly, X):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; fa, fb = X.side(a), X.side(b)
        if fa <= 1e-9: out.append(a)
        if (fa < -1e-9 and fb > 1e-9) or (fa > 1e-9 and fb < -1e-9):
            t = fa / (fa - fb); out.append([a[k] + t * (b[k] - a[k]) for k in range(3)])
    q = []
    for p in out:
        if not q or max(abs(p[k] - q[-1][k]) for k in range(3)) > 1e-6: q.append(p)
    if len(q) > 1 and max(abs(q[0][k] - q[-1][k]) for k in range(3)) <= 1e-6: q.pop()
    return q
def area(q): return abs(sum(q[i][0] * q[(i + 1) % len(q)][2] - q[(i + 1) % len(q)][0] * q[i][2] for i in range(len(q)))) / 2
def normal(q):
    n = np.zeros(3); c = np.mean(np.array(q), 0)
    for i in range(len(q)): n += np.cross(np.array(q[i]) - c, np.array(q[(i + 1) % len(q)]) - c)
    n /= (np.linalg.norm(n) or 1.0); return [float(v) for v in (n if n[1] >= 0 else -n)]
def seg_clip(a, b, X):
    fa, fb = X.side(a), X.side(b)
    if fa > 0 and fb > 0: return None
    if fa <= 0 and fb <= 0: return a, b
    t = fa / (fa - fb); m = [a[k] + t * (b[k] - a[k]) for k in range(3)]
    return (a, m) if fa <= 0 else (m, b)
def continued(polys, X):
    """local platforms of an arm + a quad past every edge lying on the bend-end x of these platforms (see the header)"""
    out = [dict(q, verts=[list(v) for v in q['verts']]) for q in polys]
    if not bend or not polys: return out
    be = -X.fe; xs = [v[0] for q in polys for v in q['verts']]; xe = max(xs) if be > 0 else min(xs)
    for q in polys:
        V = q['verts']
        for i in range(len(V)):
            a, b = V[i], V[(i + 1) % len(V)]
            if abs(a[0] - xe) < 1e-3 and abs(b[0] - xe) < 1e-3 and abs(a[2] - b[2]) > 1e-4:
                out.append({'normal': None, 'verts': [list(a), list(b), [be * FAR, b[1], b[2]], [be * FAR, a[1], a[2]]], 'flags': list(q['flags'])})
    return out
def plats(local_polys, X, cut=True):
    out = []
    for q in local_polys:
        v = [X.T(p) for p in q['verts']]
        if cut: v = clip(v, X)
        if len(v) >= 3 and area(v) > 1e-4: out.append({'normal': X.R(q['normal']) if q.get('normal') else normal(v), 'verts': v, 'flags': list(q['flags'])})
    return out
def efs(ds_list, X, cut=True):
    out = []; be = -X.fe
    for ds in ds_list:
        for e in ds['eflines']:
            a, b = list(e['start']), list(e['end'])
            if bend and cut and math.dist(a, b) > 5.0:          # the long rear lines (x -9.84 .. 9.84) run on to the mitre
                if abs(a[0] - be * 9.84) < 0.02: a[0] = be * FAR
                if abs(b[0] - be * 9.84) < 0.02: b[0] = be * FAR
            a, b = X.T(a), X.T(b)
            if cut:
                r = seg_clip(a, b, X)
                if r is None: continue
                a, b = r
            if math.dist(a, b) < 0.25: continue
            out.append({'name': e['name'], 'action': e['action'], 'start': a, 'end': b, 'dir': X.R(e['dir']), 'parent': e['parent']})
    return out
def tris(ds, X): return [[X.T(p) for p in t] for t in TC.tris_of(ds['collision'])]
def vfx(ds, X, cut=True):
    out = []
    for v in ds['vfx']:
        p = X.T(v['m'][12:15])
        if cut and X.side(p) > 0: continue
        out.append({'name': v['name'], 'm': v['m'][:12] + p + [1.0]})
    return out
def tjunctions(polys):
    """vertices of a polygon lying inside an edge of another one (on the mitre) are inserted in that edge"""
    pts = [p for q in polys for p in q['verts']]; n = 0
    for q in polys:
        V = q['verts']; res = []
        for i in range(len(V)):
            a, b = V[i], V[(i + 1) % len(V)]; res.append(a); dx, dz = b[0] - a[0], b[2] - a[2]; Ln = math.hypot(dx, dz)
            if Ln < 1e-6: continue
            ins = []
            for p in pts:
                t = ((p[0] - a[0]) * dx + (p[2] - a[2]) * dz) / Ln ** 2
                if 0.002 < t * Ln < Ln - 0.002 and abs((p[0] - a[0]) * dz - (p[2] - a[2]) * dx) / Ln < 0.002 and abs(p[1] - (a[1] + t * (b[1] - a[1]))) < 0.05:
                    if all(math.hypot(p[0] - r[0], p[2] - r[2]) > 0.002 for t_, r in ins): ins.append((t, [a[0] + t * dx, a[1] + t * (b[1] - a[1]), a[2] + t * dz]))
            for t, p in sorted(ins, key=lambda x: x[0]): res.append(p); n += 1
        q['verts'] = res
    return n
def bbox(points): return [min(p[k] for p in points) for k in range(3)] + [max(p[k] for p in points) for k in range(3)]
# footprint lines: offset of the face polyline at depth d (city side positive)
EA, EB = G['A']['E'], G['B']['E']; uzA, uzB = G['A']['uz'], G['B']['uz']
def off(d):
    a = EA + d * uzA; b = EB + d * uzB
    if not bend: return [a, b]
    k = K + d * (uzA + uzB) / (1.0 + float(uzA @ uzB)); return [a, k, b]
def P3(p): return [float(p[0]), 0.0, float(p[1])]
L_IN = [P3(p) for p in off(ZC)]; L_OUT = [P3(p) for p in off(ZO)][::-1]; GAD = [P3(p) for p in off(ZG)]
def wedge_tris(X):
    """collision prism of the pilot wedge of an arm: beyond its end plane, on its side of the mitre, inside the wall (depth -0.1 .. 9.3), from -2 to 15 m"""
    be = -X.fe; q = [[be * 10.0, 0.0, -0.1], [be * FAR, 0.0, -0.1], [be * FAR, 0.0, 9.3], [be * 10.0, 0.0, 9.3]]; v = clip([X.T(p) for p in q], X)
    if len(v) < 3 or area(v) < 0.5: return [], 0.0
    c = [sum(p[0] for p in v) / len(v), 0.0, sum(p[2] for p in v) / len(v)]; out = []; g = [c[0], 6.5, c[2]]
    def add(a, b, c_):
        u = [b[k] - a[k] for k in range(3)]; w = [c_[k] - a[k] for k in range(3)]; n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        out.append([a, b, c_] if sum(n[k] * (a[k] - g[k]) for k in range(3)) > 0 else [a, c_, b])
    for i in range(len(v)):
        a, b = v[i], v[(i + 1) % len(v)]; a0, b0, a1, b1 = [a[0], -2.0, a[2]], [b[0], -2.0, b[2]], [a[0], 15.0, a[2]], [b[0], 15.0, b[2]]
        add(a0, b0, b1); add(a0, b1, a1); add([c[0], 15.0, c[2]], a1, b1); add([c[0], -2.0, c[2]], a0, b0)
    return out, area(v)
D = copy.deepcopy(S); REP = {}
def piece01(k):
    s01 = lvl('piece01', k); d1 = copy.deepcopy(s01); dn = s01['name']; pl = []; E = []; col = []; fx = []; fr = []
    for X in ARMS:
        ends = [lvl(endpc(-X.fe), 0)] if (bend and k < 2) else []          # the straight's end piece at the bend: intact until the destroyed state
        loc = [q for ds in [s01] + ends for q in ds['platforms']['polys']]
        pl += plats(continued(loc, X), X); E += efs([s01] + ends, X); col += tris(s01, X); fx += vfx(s01, X)
        if bend and k < 2: wt, wa = wedge_tris(X); col += wt; REP.setdefault('wedge_area', {})[('A' if X is A else 'B')] = round(wa, 2)
        for f in s01['file_refs']:          # bridging columns: at the free end of each arm only
            m = f['m']
            if abs(m[12] - X.fe * 10.0) < 0.5:
                rows = [X.R(m[0:3]), X.R(m[4:7]), X.R(m[8:11])]; fr.append(dict(f, m=rows[0] + [m[3]] + rows[1] + [m[7]] + rows[2] + [m[11]] + X.T(m[12:15]) + [m[15]]))
    nt = tjunctions(pl); d1['platforms']['polys'] = pl
    def _in(x, z, vs):
        c = False
        for i_ in range(len(vs)):
            p_, q_ = vs[i_], vs[(i_ + 1) % len(vs)]
            if (p_[2] > z) != (q_[2] > z) and x < (q_[0] - p_[0]) * (z - p_[2]) / (q_[2] - p_[2]) + p_[0]: c = not c
        return c
    nop = 0
    for i, e in enumerate(E):
        e['name'] = f'EFline_{dn}_line{i + 1:02d}'; mx_, mz_, my_ = (e['start'][0] + e['end'][0]) / 2, (e['start'][2] + e['end'][2]) / 2, (e['start'][1] + e['end'][1]) / 2
        c_ = [j for j, q in enumerate(pl) if _in(mx_, mz_, q['verts']) and abs(sum(v[1] for v in q['verts']) / len(q['verts']) - my_) < 3.0]
        e['parent'] = c_[0] if c_ else 0; nop += 0 if c_ else 1
    d1['eflines'] = E
    hard = next((l for l in s01['lines'] if l['name'].endswith('hard01')), None); gad = next((l for l in s01['lines'] if l['name'].endswith('ground_ad')), None)
    ring = L_IN + L_OUT
    if hard:          # same winding as the straight's line seen through an arm
        sa = lambda r: sum(r[i][0] * r[(i + 1) % len(r)][2] - r[(i + 1) % len(r)][0] * r[i][2] for i in range(len(r)))
        if sa(ring) * sa([A.T(v) for v in hard['verts']]) < 0: ring = ring[::-1]
    d1['lines'] = ([dict(hard, verts=ring)] if hard else []) + ([dict(gad, verts=GAD)] if gad else [])
    d1['nogo'] = [[([p[0], p[2]], s01['nogo'][0][0][1]) for p in ring]] if s01['nogo'] else []
    d1['collision'] = TC.recode(s01['collision'], col)
    d1['vfx'] = fx; TC.attach(d1); d1['vfx2'] = []; d1['vfx2_att'] = []; d1['file_refs'] = fr
    d1['bbox'] = bbox([v for q in pl for v in q['verts']] + d1['collision']['verts'])
    REP[f'state{k}'] = dict(platforms=len(pl), t_corners=nt, ef=len(E), ef_without_platform=nop, hard=bool(hard), ground_ad=bool(gad),
                            columns=[(f['key'].split(':')[-1][-5:], [round(x, 2) for x in f['m'][12:15]]) for f in fr])
    return d1
def endp(src, X):
    d = copy.deepcopy(src); d['platforms']['polys'] = plats(src['platforms']['polys'], X, cut=False); d['eflines'] = efs([src], X, cut=False)
    d['collision'] = TC.recode(src['collision'], tris(src, X)); d['vfx'] = vfx(src, X, cut=False); TC.attach(d)
    pts = d['collision']['verts'] + [v for q in d['platforms']['polys'] for v in q['verts']]; d['bbox'] = bbox(pts) if pts else src['bbox']; return d
L01 = [piece01(k) for k in range(len(P['piece01']['destructs']))]
own = {endpc(X.fe): X for X in ARMS}; assert len(own) == 2, own
for pc in D['pieces']:
    if pc['name'] == 'piece01': pc['destructs'] = L01
    else: pc['destructs'] = [endp(lvl(pc['name'], k), own[pc['name']]) for k in range(len(P[pc['name']]['destructs']))]
D['bbox'] = bbox([ds['bbox'][:3] for pc in D['pieces'] for ds in pc['destructs']] + [ds['bbox'][3:] for pc in D['pieces'] for ds in pc['destructs']])
fm = D['flag']['m'][:]; fp = [float(K[0] + 2.0 * (uzA[0] + uzB[0]) / 2), fm[13], float(K[1] + 2.0 * (uzA[1] + uzB[1]) / 2)] if bend else [float(K[0]), fm[13], float(K[1])]; fm[12:15] = fp; D['flag']['m'] = fm
b = cs2rw.write(D); cs2rw.read(b); open(OUT, 'wb').write(b)
# lists of the models_building row
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c / 0.381 for c in e['dir']] for p in D['pieces'] for de in p['destructs'] for e in de['eflines']]
# docking lines: the vanilla row of the same piece (biais_cfg.VAN_DOCK, measured): the whole pan of a one-pan piece, ONE 0.25 m segment near the middle of each pan
# of a two-pan piece. (First version of this file: one full line per pan, stopped 8 m before a re-entrant bend; that was a working rule of mine, not vanilla.)
dock = [[f'DockingLine_piece01_destruct01_line{i + 1:02d}'] + [float(v) for v in d] for i, d in enumerate(CFG.VAN_DOCK[name])]
json.dump(dict(ef={key: ef}, dock={key: dock}), open(OUT + '.listes.json', 'w'))
REP.update(pieces=[(pc['name'], len(pc['destructs'])) for pc in D['pieces']], bbox=[round(x, 2) for x in D['bbox']], ef_db=len(ef), dock=[[round(v, 3) if isinstance(v, float) else v for v in d] for d in dock],
           hard=[[round(p[0], 2), round(p[2], 2)] for p in L_IN + L_OUT], ground_ad=[[round(p[0], 2), round(p[2], 2)] for p in GAD])
print('TECH', name, json.dumps(REP))

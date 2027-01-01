# -*- coding: utf-8 -*-
"""20 Dec 2026: tech of the terre-plein salient corner (jerusalem_fort_external_corner_terreplein), all states (20 Dec, 02 h: damaged and destroyed added; see coin_tp_etats.py for the models).
Built from the tech of the terre-plein straight (same section): arm 1 = the straight moved by -10 m in x (its piece03 end at (0;0)), arm 2 = the
straight turned a quarter: (x, z) -> (-20 + z, 10 - x) (its piece02 end at (-20;20)). Both are cut on the diagonal z = x + 20 of the corner
(arm 1 keeps z <= x + 20, arm 2 keeps z >= x + 20), so their platform edges meet on it corner for corner; the straight's end piece that falls in
the corner (arm 1: piece02, arm 2: piece03) goes into piece01. hard01 / nogo / ground_ad: L-shaped (straight: band z -2.0..1.2, ground_ad z 0.5).
Collision: the two arms' hulls together (tech_common.recode); fire emitters of each arm on its side, re-attached (tech_common.attach).
usage: python3 tech_corner_terreplein.py <straight tech> <out tech>"""
import sys, copy, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
SRC, OUT = sys.argv[1:3]
S = cs2rw.read(open(SRC, 'rb').read()); P = {pc['name']: pc for pc in S['pieces']}
import os
KIND = os.environ.get('COIN_KIND', 'ext')          # 24 Dec: 'int' = re-entrant corner (see coin_etats.py): arm 1 = the straight at x -20 .. 0, face line z = 20; arm 2 = the straight turned, face line x = 0
T1 = (lambda p: [p[0] - 10.0, p[1], p[2]]) if KIND == 'ext' else (lambda p: [p[0] - 10.0, p[1], p[2] + 20.0])
T2 = (lambda p: [-20.0 + p[2], p[1], 10.0 - p[0]]) if KIND == 'ext' else (lambda p: [p[2], p[1], 10.0 - p[0]])
S1, S2 = (+1, -1) if KIND == 'ext' else (-1, +1)
CE1, CE2 = ('piece02', 'piece03') if KIND == 'ext' else ('piece03', 'piece02')
R1 = lambda v: list(v)
R2 = lambda v: [v[2], v[1], -v[0]]
F = lambda p: p[2] - p[0] - 20.0          # <= 0: arm 1 side, >= 0: arm 2 side
def clip(poly, s):
    """polygon (3D) clipped to s * F <= 0 (y interpolated)"""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; fa, fb = s * F(a), s * F(b)
        if fa <= 1e-9: out.append(a)
        if (fa < -1e-9 and fb > 1e-9) or (fa > 1e-9 and fb < -1e-9):
            t = fa / (fa - fb); out.append([a[k] + t * (b[k] - a[k]) for k in range(3)])
    q = []
    for p in out:
        if not q or max(abs(p[k] - q[-1][k]) for k in range(3)) > 1e-6: q.append(p)
    if len(q) > 1 and max(abs(q[0][k] - q[-1][k]) for k in range(3)) <= 1e-6: q.pop()
    return q
def area(q): return abs(sum(q[i][0] * q[(i + 1) % len(q)][2] - q[(i + 1) % len(q)][0] * q[i][2] for i in range(len(q)))) / 2
def seg_clip(a, b, s):
    fa, fb = s * F(a), s * F(b)
    if fa > 0 and fb > 0: return None
    if fa <= 0 and fb <= 0: return a, b
    t = fa / (fa - fb); m = [a[k] + t * (b[k] - a[k]) for k in range(3)]
    return (a, m) if fa <= 0 else (m, b)
def plats(ds_list, T, R, s):
    out = []
    for ds in ds_list:
        for q in ds['platforms']['polys']:
            v = clip([T(p) for p in q['verts']], s if s else -1) if s else [T(p) for p in q['verts']]
            if len(v) >= 3 and area(v) > 1e-4: out.append({'normal': R(q['normal']), 'verts': v, 'flags': list(q['flags'])})
    return out
def efs(ds_list, T, R, s):
    out = []
    for ds in ds_list:
        for e in ds['eflines']:
            a, b = T(e['start']), T(e['end'])
            if s:
                r = seg_clip(a, b, s)
                if r is None: continue
                a, b = r
            if math.dist(a, b) < 0.25: continue
            out.append({'name': '', 'action': e['action'], 'start': a, 'end': b, 'dir': R(e['dir']), 'parent': e['parent']})
    return out
def tris(ds, T): return [[T(p) for p in t] for t in TC.tris_of(ds['collision'])]
def vfx(ds, T, s):
    out = []
    for v in ds['vfx']:
        p = T(v['m'][12:15])
        if s and s * F(p) > 0: continue
        out.append({'name': v['name'], 'm': v['m'][:12] + p + [1.0]})
    return out
def tjunctions(polys):
    """vertices of a polygon lying inside an edge of another one (on the diagonal) are inserted in that edge"""
    pts = [p for q in polys for p in q['verts']]; n = 0
    for q in polys:
        V = q['verts']; res = []
        for i in range(len(V)):
            a, b = V[i], V[(i + 1) % len(V)]; res.append(a); dx, dz = b[0] - a[0], b[2] - a[2]; L = math.hypot(dx, dz)
            if L < 1e-6: continue
            ins = []
            for p in pts:
                t = ((p[0] - a[0]) * dx + (p[2] - a[2]) * dz) / L ** 2
                if 0.002 < t * L < L - 0.002 and abs((p[0] - a[0]) * dz - (p[2] - a[2]) * dx) / L < 0.002 and abs(p[1] - (a[1] + t * (b[1] - a[1]))) < 0.05:
                    if all(math.hypot(p[0] - r[0], p[2] - r[2]) > 0.002 for t_, r in ins): ins.append((t, [a[0] + t * dx, a[1] + t * (b[1] - a[1]), a[2] + t * dz]))
            for t, p in sorted(ins, key=lambda x: x[0]): res.append(p); n += 1
        q['verts'] = res
    return n
def bbox(points): return [min(p[k] for p in points) for k in range(3)] + [max(p[k] for p in points) for k in range(3)]
D = copy.deepcopy(S)
def lvl(pc, k): return sorted(P[pc]['destructs'], key=lambda x: x['index'])[k]
import os
ZC = float(os.environ.get('COIN_ZC', '1.2')); ZG = float(os.environ.get('COIN_ZG', '0.5'))          # 24 Dec: city side of the hard band and axis line of the straight (terre-plein 1.2 and 0.5; kit straight 10.5 and 5.0)
L_IN = [[0.0, 0.0, ZC], [-20.0 + ZC, 0.0, ZC], [-20.0 + ZC, 0.0, 20.0]]; L_OUT = [[-22.0, 0.0, 20.0], [-22.0, 0.0, -2.0], [0.0, 0.0, -2.0]]; GAD = [[-20.0 + ZG, 0.0, 20.0], [-20.0 + ZG, 0.0, ZG], [0.0, 0.0, ZG]]
if KIND == 'int':
    L_IN = [[-2.0, 0.0, 0.0], [ZC, 0.0, 0.0], [ZC, 0.0, 20.0 + ZC]]; L_OUT = [[-20.0, 0.0, 20.0 + ZC], [-20.0, 0.0, 18.0], [-2.0, 0.0, 18.0]]; GAD = [[-20.0, 0.0, 20.0 + ZG], [ZG, 0.0, 20.0 + ZG], [ZG, 0.0, 0.0]]
BLOCP = [[0.5, 15.0, 20.0], [9.0, 15.0, 20.0], [9.0, 15.0, 29.0], [0.0, 15.0, 29.0], [0.0, 15.0, 20.5], [0.5, 15.0, 20.5]]          # walkway of the corner block (10 cm under the parapets, as on the walls)
def bloc_tris():
    P = [[0.0, -2.0, 20.0], [9.3, -2.0, 20.0], [9.3, -2.0, 29.3], [0.0, -2.0, 29.3], [0.0, 15.0, 20.0], [9.3, 15.0, 20.0], [9.3, 15.0, 29.3], [0.0, 15.0, 29.3]]
    Q = [[0.0, 15.0, 20.0], [0.6, 15.0, 20.0], [0.6, 15.0, 20.6], [0.0, 15.0, 20.6], [0.0, 16.8, 20.0], [0.6, 16.8, 20.0], [0.6, 16.8, 20.6], [0.0, 16.8, 20.6]]
    return TC.box_tris(P) + TC.box_tris(Q)
def ext(ds_list, xend, xto):
    """platforms of a state extended past the arm's corner end (local x = xend -> xto): the scree planes go on into the outer quadrant, the clip mitres them"""
    out = []
    for ds in ds_list:
        d = copy.deepcopy(ds); xs_ = [v[0] for q in d['platforms']['polys'] for v in q['verts']]
        xe_ = min(xs_) if xend < 0 else max(xs_)          # the real end of the planes (9.4 m from the middle on the straight, not 10)
        for q in d['platforms']['polys']:
            for v in q['verts']:
                if abs(v[0] - xe_) < 1e-3: v[0] = xto
        out.append(d)
    return out
def piece01(k):
    """state k of piece01 (0 intact, 1 damaged, 2 destroyed)"""
    s01 = lvl('piece01', k); d1 = copy.deepcopy(s01); dn = s01['name']
    e1 = [lvl(CE1, 0)] if k < 2 else []; e2 = [lvl(CE2, 0)] if k < 2 else []          # the end piece in the corner: intact until the destroyed state
    a1, a2 = ([s01] + e1, [s01] + e2) if (k < 2 or KIND == 'int') else (ext([s01], -10.0, -40.0), ext([s01], 10.0, 40.0))
    pl = plats(a1, T1, R1, S1) + plats(a2, T2, R2, S2)
    if KIND == 'int': pl.append({'normal': [0.0, 1.0, 0.0], 'verts': [list(p) for p in BLOCP], 'flags': list(lvl('piece01', 0)['platforms']['polys'][0]['flags'])})
    nt = tjunctions(pl); d1['platforms']['polys'] = pl
    E = efs([s01] + e1, T1, R1, S1) + efs([s01] + e2, T2, R2, S2)
    def _in(x, z, vs):
        c = False
        for i_ in range(len(vs)):
            p_, q_ = vs[i_], vs[(i_ + 1) % len(vs)]
            if (p_[2] > z) != (q_[2] > z) and x < (q_[0] - p_[0]) * (z - p_[2]) / (q_[2] - p_[2]) + p_[0]: c = not c
        return c
    nop = 0
    for i, e in enumerate(E):          # 24 Dec: each line attached to the platform polygon that holds its middle (21 Dec fix of the terre-plein corner, done here)
        e['name'] = f'EFline_{dn}_line{i + 1:02d}'; mx_, mz_, my_ = (e['start'][0] + e['end'][0]) / 2, (e['start'][2] + e['end'][2]) / 2, (e['start'][1] + e['end'][1]) / 2
        c_ = [j for j, q in enumerate(pl) if _in(mx_, mz_, q['verts']) and abs(sum(v[1] for v in q['verts']) / len(q['verts']) - my_) < 3.0]
        e['parent'] = c_[0] if c_ else 0; nop += 0 if c_ else 1
    print('   EF without a platform under their middle:', nop)
    d1['eflines'] = E
    hard = next((l for l in s01['lines'] if l['name'].endswith('hard01')), None); gad = next((l for l in s01['lines'] if l['name'].endswith('ground_ad')), None)
    d1['lines'] = ([dict(hard, verts=L_IN + L_OUT)] if hard else []) + ([dict(gad, verts=GAD)] if gad else [])
    d1['nogo'] = [[([p[0], p[2]], s01['nogo'][0][0][1]) for p in L_IN + L_OUT]] if s01['nogo'] else []
    d1['collision'] = TC.recode(s01['collision'], tris(s01, T1) + tris(s01, T2) + (bloc_tris() if KIND == 'int' else []))
    d1['vfx'] = vfx(s01, T1, S1) + vfx(s01, T2, S2); TC.attach(d1); d1['vfx2'] = []; d1['vfx2_att'] = []
    fr = []
    for f in s01['file_refs']:          # bridging columns: only at the free ends, (0;0) on arm 1 and (-20;20) on arm 2
        _free = lambda p: (abs(p[0]) < 0.5 and abs(p[2]) < 0.5) or (abs(p[0] + 20.0) < 0.5 and abs(p[2] - 20.0) < 0.5)          # the two free ends, for both kinds of corner
        for T, R, ok in ((T1, R1, _free), (T2, R2, _free)):
            m = f['m']; pos = T(m[12:15])
            if ok(pos):
                rows = [R(m[0:3]), R(m[4:7]), R(m[8:11])]; fr.append(dict(f, m=rows[0] + [m[3]] + rows[1] + [m[7]] + rows[2] + [m[11]] + pos + [m[15]]))
    d1['file_refs'] = fr
    d1['bbox'] = bbox([v for q in pl for v in q['verts']] + d1['collision']['verts'])
    print('etat', k, 'plateformes', len(pl), 'coins en T', nt, 'EF', len(E), 'colonnes', [(f['key'].split(':')[-1][-12:], [round(x, 2) for x in f['m'][12:15]]) for f in fr])
    return d1, pl, E
def endp(src, T, R):
    d = copy.deepcopy(src); d['platforms']['polys'] = plats([src], T, R, 0); d['eflines'] = [dict(e, name=src['eflines'][i]['name']) for i, e in enumerate(efs([src], T, R, 0))]
    d['collision'] = TC.recode(src['collision'], tris(src, T)); d['vfx'] = vfx(src, T, 0); TC.attach(d)
    pts = d['collision']['verts'] + [v for q in d['platforms']['polys'] for v in q['verts']]; d['bbox'] = bbox(pts) if pts else src['bbox']; return d
L01 = [piece01(k) for k in range(len(P['piece01']['destructs']))]
for pc in D['pieces']:
    if pc['name'] == 'piece01': pc['destructs'] = [x[0] for x in L01]
    elif pc['name'] == ('piece03' if KIND == 'ext' else 'piece02'): pc['destructs'] = [endp(lvl(pc['name'], k), T1, R1) for k in range(len(P[pc['name']]['destructs']))]          # free end of arm 1
    else: pc['destructs'] = [endp(lvl(pc['name'], k), T2, R2) for k in range(len(P[pc['name']]['destructs']))]          # free end of arm 2
D['bbox'] = bbox([ds['bbox'][:3] for pc in D['pieces'] for ds in pc['destructs']] + [ds['bbox'][3:] for pc in D['pieces'] for ds in pc['destructs']])
fm = D['flag']['m'][:]; fm[12:15] = T1(fm[12:15]); D['flag']['m'] = fm
b = cs2rw.write(D); cs2rw.read(b); open(OUT, 'wb').write(b)
pl, E = L01[0][1], L01[0][2]
print('TECH coin', 'plateformes', len(pl), 'EF', len(E), 'etats', [len(pc['destructs']) for pc in D['pieces']], 'bbox', [round(x, 2) for x in D['bbox']])

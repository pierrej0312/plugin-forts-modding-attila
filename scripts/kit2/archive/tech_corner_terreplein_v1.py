# -*- coding: utf-8 -*-
"""20 Dec 2026: tech of the terre-plein salient corner (jerusalem_fort_external_corner_terreplein), INTACT state only (destruction later).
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
T1 = lambda p: [p[0] - 10.0, p[1], p[2]]
T2 = lambda p: [-20.0 + p[2], p[1], 10.0 - p[0]]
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
s01, s02, s03 = P['piece01']['destructs'][0], P['piece02']['destructs'][0], P['piece03']['destructs'][0]
# ---- piece01
d1 = copy.deepcopy(s01); dn = 'piece01_destruct01'
pl = plats([s01, s02], T1, R1, +1) + plats([s01, s03], T2, R2, -1); nt = tjunctions(pl); d1['platforms']['polys'] = pl
E = efs([s01, s02], T1, R1, +1) + efs([s01, s03], T2, R2, -1)
for i, e in enumerate(E): e['name'] = f'EFline_{dn}_line{i + 1:02d}'; e['parent'] = 0
d1['eflines'] = E
L_IN = [[0.0, 0.0, 1.2], [-18.8, 0.0, 1.2], [-18.8, 0.0, 20.0]]; L_OUT = [[-22.0, 0.0, 20.0], [-22.0, 0.0, -2.0], [0.0, 0.0, -2.0]]
hard = next(l for l in s01['lines'] if l['name'].endswith('hard01')); gad = next(l for l in s01['lines'] if l['name'].endswith('ground_ad'))
d1['lines'] = [dict(hard, verts=L_IN + L_OUT), dict(gad, verts=[[-19.5, 0.0, 20.0], [-19.5, 0.0, 0.5], [0.0, 0.0, 0.5]])]
t0 = s01['nogo'][0][0][1]; d1['nogo'] = [[([p[0], p[2]], t0) for p in L_IN + L_OUT]]
d1['collision'] = TC.recode(s01['collision'], tris(s01, T1) + tris(s01, T2))
d1['vfx'] = vfx(s01, T1, +1) + vfx(s01, T2, -1); TC.attach(d1); d1['vfx2'] = []; d1['vfx2_att'] = []
d1['bbox'] = bbox([v for q in pl for v in q['verts']] + d1['collision']['verts'])
# ---- end pieces: piece03 on arm 1 at (0;0), piece02 on arm 2 at (-20;20)
def endp(src, T, R):
    d = copy.deepcopy(src); d['platforms']['polys'] = plats([src], T, R, 0); d['eflines'] = [dict(e, name=src['eflines'][i]['name']) for i, e in enumerate(efs([src], T, R, 0))]
    d['collision'] = TC.recode(src['collision'], tris(src, T)); d['vfx'] = vfx(src, T, 0); TC.attach(d); d['bbox'] = bbox(d['collision']['verts'] + [v for q in d['platforms']['polys'] for v in q['verts']]); return d
d3 = endp(s03, T1, R1); d2 = endp(s02, T2, R2)
for pc in D['pieces']:
    pc['destructs'] = [d1] if pc['name'] == 'piece01' else [d3] if pc['name'] == 'piece03' else [d2]
D['bbox'] = bbox([D['bbox'][:3], D['bbox'][3:]] + [p for pc in D['pieces'] for p in (pc['destructs'][0]['bbox'][:3], pc['destructs'][0]['bbox'][3:])])
D['bbox'] = bbox([pc['destructs'][0]['bbox'][:3] for pc in D['pieces']] + [pc['destructs'][0]['bbox'][3:] for pc in D['pieces']])
fm = D['flag']['m'][:]; fm[12:15] = T1(fm[12:15]); D['flag']['m'] = fm
b = cs2rw.write(D); cs2rw.read(b); open(OUT, 'wb').write(b)
print('TECH coin', 'plateformes', len(pl), 'coins en T ajoutes', nt, 'EF', len(E), 'collision tri', len(d1['collision']['faces']), 'vfx', len(d1['vfx']), 'bbox', [round(x, 2) for x in D['bbox']])

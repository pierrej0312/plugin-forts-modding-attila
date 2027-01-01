# -*- coding: utf-8 -*-
"""26 Dec 2026, v2. Tech file of the wide-stair TEST piece (kit_essai_esc.py): stair ALONG the wall on the 20 m module (choice of the author): one flight of 15 m at 45 degrees,
7.5 m wide (z 10.5 .. 18.0), in FIVE polygons; landing of 4.7 m at 15 m joined to the walkway; foot edge at x = -10 between two consecutive corners of the hard outline.
One piece, one state, no pipe. Base: the tech of citadel stair e1. Fire lists rebuilt on our collision mesh. usage: python3 tech_essai_esc.py <output folder>"""
import sys, os, copy, math, json, struct, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
import kit2_cfg as CF
K = CF.KEY; O = sys.argv[1]; WY, FOUND, CI, SW, RT, RUN, RH, MTOP = 15.0, -2.0, 9.3, 3.75, 0.3, 20.0, 1.0, 16.8
d = cs2rw.read(open('/root/w/geo/kit2/base_tech_e1.cs2.parsed', 'rb').read()); p1 = d['pieces'][0]; p1['destructs'] = p1['destructs'][:1]; de = p1['destructs'][0]
tpl = copy.deepcopy(de['platforms']['polys'][0]); tpl['flags'] = [0, 0, 0]
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(P):
    P = list(P)
    if area([(p[0], p[2]) for p in P]) * SGN < 0: P = P[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(c) for c in p] for p in P]; a, b, c = q['verts'][:3]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.sqrt(sum(t * t for t in n)); n = [t / L for t in n]
    if n[1] < 0: n = [-t for t in n]
    q['normal'] = n; return q
# v2: stair along the wall (game frame: foot at x = -10, top of the flight at x = 5, landing x 5 .. 9.7; lane z 10.5 .. 18.0)
XF, XT, XE, Z0 = -10.0, 5.0, 9.7, 10.5; Z1 = Z0 + CF.CFG.get('esc_w', 7.5)
PW = poly([(-10, WY, 0.5), (10, WY, 0.5), (10, WY, 3.0), (10, WY, 9.0), (XE, WY, 9.0), (XT, WY, 9.0), (-10, WY, 9.0), (-10, WY, 3.0)])
PS = poly([(XT, WY, 9.0), (XE, WY, 9.0), (XE, WY, Z1), (XT, WY, Z1), (XT, WY, Z0)])
NF = 5; FL = []
for i in range(NF):
    x0 = XT + (XF - XT) * i / NF; x1 = XT + (XF - XT) * (i + 1) / NF; y0 = WY * (1 - i / NF); y1 = WY * (1 - (i + 1) / NF); FL.append(poly([(x0, y0, Z0), (x0, y0, Z1), (x1, y1, Z1), (x1, y1, Z0)]))
de['platforms']['polys'] = [PW, PS] + FL; de['pipes'] = []; de['arrow_emitters'] = []
ZF = Z1 + RT; SW = 3.75
OUT = [(-10.0, -2.0), (10.0, -2.0), (10.0, ZF), (-10.0, ZF), (-10.0, Z1), (-10.0, Z0)]
hl = next(l for l in de['lines'] if l['type'] == 5); old = [(v[0], v[2]) for v in hl['verts']]
if area(OUT) * area(old) < 0: OUT = OUT[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in OUT]; de['lines'] = [hl]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in OUT]]
def pr(q, y0, y1): y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * 4; return [[x, y0, z] for x, z in q] + [[x, y1[i], z] for i, (x, z) in enumerate(q)]
def R(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
SOL = [pr(R(-10, 10, -0.1, CI), FOUND, WY), pr(R(-10, 10, -0.1, 0.6), WY, MTOP), pr(R(XF, XT, CI, Z1), FOUND, [0.0, WY, WY, 0.0]), pr(R(XT, 10, CI, Z1), FOUND, WY),
       pr(R(XF, XT, Z1, ZF), FOUND, [RH, WY + RH, WY + RH, RH]), pr(R(XT, 10, Z1, ZF), FOUND, WY + RH), pr(R(XE, 10, CI, Z1), WY, WY + RH)]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
EF = []
def add(action, s_, e_, dirv): EF.append(dict(action=action, start=[s_[0], WY, s_[1]], end=[e_[0], WY, e_[1]], dir=[dirv[0] * 0.381, 0.0, dirv[1] * 0.381], parent=0))
ACT = {0.5: 19, 1.5: 18, 2.5: 21, 3.5: 20}; m = 0.5
while m <= 19.5 + 1e-6:
    a = ACT[round((m - 2.0) % 4.0, 1)]
    for z, act in ((1.5, a), (2.5, 3), (3.5, 3)): add(act, (-10 + m + 0.2525, z), (-10 + m - 0.2525, z), (0.0, -1.0))
    m += 1.0
for z in (6.5, 7.5): add(3, (-9.84, z), (9.84, z), (0.0, 1.0))
add(0, (-9.84, 8.5), (XT - 0.4, 8.5), (0.0, 1.0))
for k, e in enumerate(EF): e['name'] = 'EFline_piece01_destruct01_line%02d' % (k + 1)
de['eflines'] = EF
TC.smoke(de, [(-6.0, WY + 1.8, 0.2), (6.0, WY + 1.8, 0.2), (-2.0, 9.0, ZF)])
# fire lists on OUR collision mesh: each face to the nearest emitter
col = de['collision']; V = col['verts']
for key in ('vfx', 'vfx2'):
    ems = de.get(key) or []
    if not ems: de[key + '_att'] = []; continue
    Ls = [[] for _ in ems]
    for i, fc in enumerate(col['faces']):
        a, b, cc = struct.unpack_from('<3I', fc, 5); cx = [(V[a][j] + V[b][j] + V[cc][j]) / 3 for j in range(3)]
        Ls[min(range(len(ems)), key=lambda e: sum((ems[e]['m'][12 + j] - cx[j]) ** 2 for j in range(3)))].append(i)
    de[key + '_att'] = Ls
BB = [-10.0, FOUND, -2.0, 10.0, MTOP + 0.1, ZF]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c_ / 0.381 for c_ in e['dir']] for e in r1['eflines']]
dock = [['DockingLine_piece01_destruct01_line01', 10.0, 0.0, -10.0, 0.0, 0.0, -1.0]]
json.dump(dict(ef={K: ef}, dock={K: dock}), open(os.path.dirname(O.rstrip('/')) + '/listes_db_' + CF.KIT + '.json', 'w'))
P = r1['platforms']['polys']; OL = [(v[0], v[2]) for v in r1['lines'][0]['verts']]; n = len(OL)
def on_outline(e0, e1): return any((math.hypot(OL[j][0] - a[0], OL[j][1] - a[1]) <= 0.0141 and math.hypot(OL[(j + 1) % n][0] - b_[0], OL[(j + 1) % n][1] - b_[1]) <= 0.0141) for j in range(n) for a, b_ in ((e0, e1), (e1, e0)))
def edges(q): v = q['verts']; return [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
def shared(q1, q2): return sum(1 for a, b_ in edges(q1) for c_, e_ in edges(q2) if max(abs(a[i] - e_[i]) for i in range(3)) < 0.0141 and max(abs(b_[i] - c_[i]) for i in range(3)) < 0.0141)
okn = sum(all(abs(sum(q['normal'][i] * (v[i] - q['verts'][0][i]) for i in range(3))) < 1e-3 for v in q['verts']) for q in P)
foot = [(a, b_) for a, b_ in edges(P[-1]) if abs(a[1]) < 1e-6 and abs(b_[1]) < 1e-6]
sh = [shared(P[i], P[i + 1]) for i in range(len(P) - 1)]
nf = len(r1['collision']['faces']); badv = sum(1 for key in ('vfx_att', 'vfx2_att') for l in (r1.get(key) or []) for x in l if x >= nf)
print('TECH', K, 'platforms', len(P), 'planar', okn, '| shared edges along the chain walkway-strip-flights', sh, '| foot edge on two consecutive outline corners', [on_outline((a[0], a[2]), (b_[0], b_[2])) for a, b_ in foot])
print('  landing link with the walkway m', XE - XT, '| foot edge z', Z0, Z1)
print('  flight slope deg', [round(math.degrees(math.acos(q['normal'][1])), 1) for q in P[2:]], '| width', Z1 - Z0, '| ef', len(r1['eflines']), dict(collections.Counter(e['action'] for e in r1['eflines'])), '| collision faces', nf, '| fire emitters', len(r1.get('vfx') or []), 'list sizes', [len(l) for l in r1.get('vfx_att') or []], 'outside', badv, '| pipes', len(r1['pipes']))
assert okn == len(P) and all(x == 1 for x in sh) and len(foot) == 1 and on_outline((foot[0][0][0], foot[0][0][2]), (foot[0][1][0], foot[0][1][2])) and badv == 0 and len(r1.get('vfx_att') or []) == len(r1.get('vfx') or [])

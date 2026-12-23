# -*- coding: utf-8 -*-
"""Tech file of the gate elbow (cit_coude.py, geometry in coude_geo.py). One state, indestructible. Base: the tech of citadel stair e1 (one piece, one state).
- platforms, all normal [0,0,0]: walkway of branch 1 and of branch 2 at 15 m (kit ends: z 0.5, 3.0, 9.0 at x = -10 and at the gateway end), the landing at 15 m,
  the flight (0 -> 15 m). Rule checked on e1 / e2 on 23 Dec: shared edges have the same two corners; the foot edge of the flight lies between two consecutive
  corners of the hard outline (ground link, ground within 1 m for a wall category).
- hard outline and no-go ring: foot of the battered base, gate end, court face, guard walls, foot of the flight;
- EF lines: the kit wall recipe (crenel slots 19/18/21/20 at 1.5 m, overflow rows at 2.5 and 3.5 m, long overflow lines at 6.5 and 7.5 m, low wall line at 8.5 m), on both branches;
- collision: the two body prisms, parapets, flight wedge, landing, guard walls.
usage: python3 tech_cit_coude.py <output folder>      writes also <parent of the output folder>/listes_db_coude.json (EF and docking lists for the models_building row)"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, coude_geo as Q
K = 'jerusalem_fort_gate_elbow'; O = sys.argv[1]; WY, FOUND = Q.WY, Q.FOUND
d = cs2rw.read(open('/root/w/geo/kit2/base_tech_e1.cs2.parsed', 'rb').read()); p1 = d['pieces'][0]; p1['destructs'] = p1['destructs'][:1]; de = p1['destructs'][0]
tpl = copy.deepcopy(de['platforms']['polys'][0]); tpl['flags'] = [0, 0, 0]
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts3):          # pts3: (x, y, z) game
    P = list(pts3)
    if area([(p[0], p[2]) for p in P]) * SGN < 0: P = P[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(c) for c in p] for p in P]
    a, b, c = q['verts'][0], q['verts'][1], q['verts'][2]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]; n = None
    for k in range(2, len(P)):
        c = q['verts'][k]; v = [c[i] - a[i] for i in range(3)]; n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.sqrt(sum(t * t for t in n))
        if L > 1e-6: break
    n = [t / L for t in n]
    if n[1] < 0: n = [-t for t in n]
    q['normal'] = n; return q
X0, S0, S1, CI, SW, RT, RH, XL = Q.X0, Q.S0, Q.S1, Q.CI, Q.SW, Q.RT, Q.RH, Q.XL
b05, b90 = Q.bend(0.5), Q.bend(9.0); ZS = CI + SW
def at(p, y=WY): return (p[0], y, p[1])
PA = poly([at((X0, 0.5)), at(b05), at(b90), at((S1, 9.0)), at((X0, 9.0)), at((X0, 3.0))])
PB = poly([at(b05), at(Q.E(0.5)), at(Q.E(3.0)), at(Q.E(9.0)), at(b90)])
PL = poly([at((S1, 9.0)), at((S1, CI)), at((S1, ZS)), at((b90[0], ZS)), at((b90[0], 9.0))])
PF = poly([(S0, 0.0, CI), (S0, 0.0, ZS), (S1, WY, ZS), (S1, WY, CI)])
de['platforms']['polys'] = [PA, PB, PL, PF]
de['pipes'] = []; de['arrow_emitters'] = []
# hard outline and no-go ring
_b0, _b1 = Q.gate(-9.35, -3.1), Q.gate(-9.35, -2.0)          # the buttress of the gateway front (3.1 m deep, 0.65 m from its end) bites into the foot of our battered base:
# with the gateway at a right angle the outline goes round it, on the gateway's own outline corners (0.8 m2 of overlapping hard outlines otherwise)
_foot = [(X0, -2.0), (_b0[0], -2.0), _b0, _b1, Q.E(-2.0)] if abs(Q.AX[0]) < 1e-6 and _b0[1] > -2.0 else [(X0, -2.0), Q.bend(-2.0), Q.E(-2.0)]
OUT = _foot + [ Q.E(CI), Q.bend(CI), (XL + RT, CI), (XL + RT, ZS + RT), (S0, ZS + RT), (S0, ZS), (S0, CI), (X0, CI)]
OUT = [p for i, p in enumerate(OUT) if math.hypot(p[0] - OUT[i - 1][0], p[1] - OUT[i - 1][1]) > 1e-4]          # with a right angle the end wall of the landing is flush with the court face: one corner, not two
hl = next(l for l in de['lines'] if l['type'] == 5); old = [(v[0], v[2]) for v in hl['verts']]
if area(OUT) * area(old) < 0: OUT = OUT[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in OUT]; de['lines'] = [hl]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in OUT]]
# collision
def pr(q, y0, y1): y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * 4; return [[x, y0, z] for x, z in q] + [[x, y1[i], z] for i, (x, z) in enumerate(q)]
PK, E0, E1, X1 = Q.bend(Q.OZ), Q.E(Q.OZ), Q.E(CI), Q.bend(CI)
def par(a, b_, th):          # strip of depth th inside the face a -> b_
    ux, uz = b_[0] - a[0], b_[1] - a[1]; L = math.hypot(ux, uz); nx, nz = -uz / L, ux / L
    if (nx * (X1[0] - a[0]) + nz * (X1[1] - a[1])) < 0 and (nx * (0.0 - a[0]) + nz * (4.0 - a[1])) < 0: nx, nz = -nx, -nz
    return [a, b_, (b_[0] + nx * th, b_[1] + nz * th), (a[0] + nx * th, a[1] + nz * th)]
SOL = [pr([(X0, Q.OZ), PK, X1, (X0, CI)], FOUND, WY), pr([PK, E0, E1, X1], FOUND, WY),
       pr([(X0, Q.OZ), PK, (PK[0] - 0.55, Q.OZ + Q.PT), (X0, Q.OZ + Q.PT)], WY, Q.MTOP), pr([PK, E0, Q.E(Q.OZ + Q.PT), Q.bend(Q.OZ + Q.PT)], WY, Q.MTOP),
       pr([(S0, CI), (S1, CI), (S1, ZS), (S0, ZS)], FOUND, [0.0, WY, WY, 0.0]), pr([(S1, CI), (XL, CI), (XL, ZS), (S1, ZS)], FOUND, WY),
       pr([(S0, ZS), (S1, ZS), (S1, ZS + RT), (S0, ZS + RT)], FOUND, [RH, WY + RH, WY + RH, RH]), pr([(S1, ZS), (XL + RT, ZS), (XL + RT, ZS + RT), (S1, ZS + RT)], FOUND, WY + RH),
       pr([(XL, CI), (XL + RT, CI), (XL + RT, ZS), (XL, ZS)], FOUND, WY + RH)]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
# EF lines (kit wall recipe). Branch 1 in the piece frame; branch 2 in the gateway frame (it is the gateway prolonged), then moved.
def inside(x, z, vs):
    c = False
    for i in range(len(vs)):
        a, b_ = vs[i], vs[(i + 1) % len(vs)]
        if (a[2] > z) != (b_[2] > z) and x < (b_[0] - a[0]) * (z - a[2]) / (b_[2] - a[2]) + a[0]: c = not c
    return c
EF = []
def add(action, s, e, dirv):
    mid = ((s[0] + e[0]) / 2, (s[1] + e[1]) / 2); par_ = next((i for i, q in enumerate(de['platforms']['polys'][:2]) if inside(mid[0], mid[1], q['verts']) and inside(s[0], s[1], q['verts']) and inside(e[0], e[1], q['verts'])), None)
    if par_ is None: return
    EF.append(dict(action=action, start=[s[0], WY, s[1]], end=[e[0], WY, e[1]], dir=[dirv[0] * 0.381, 0.0, dirv[1] * 0.381], parent=par_))
ACT = {0.5: 19, 1.5: 18, 2.5: 21, 3.5: 20}
def slots(first_crenel, m0, m1, to_piece, d_out, lmax):
    m = m0
    while m <= m1 + 1e-6:
        a = ACT[round((m - first_crenel) % 4.0, 1)]
        for z, act in ((1.5, a), (2.5, 3), (3.5, 3)):
            add(act, to_piece(m + 0.2525, z), to_piece(m - 0.2525, z), d_out)
        m += 1.0
    for z, act in ((6.5, 3), (7.5, 3), (8.5, 0)):
        a_, b_ = lmax(z); add(act, to_piece(a_, z), to_piece(b_, z), (-d_out[0], -d_out[1]))
# branch 1: m = distance from x = -10 along the wall; crenels of the builder at 2, 6, 10
def bx(z): return Q.bend(z)[0]
L1 = PK[0] - X0
slots(2.0, 0.5, min(15.5, L1 - 0.3), lambda m, z: (X0 + m, z), (0.0, -1.0), lambda z: (0.16, bx(z) - X0 - 0.4))          # no slot past the end of the parapet of branch 1
# branch 2: gateway frame, xg = -10 - (L2 - m), m = distance from the bend on the outer face; crenels at 2, 6
L2 = math.hypot(E0[0] - PK[0], E0[1] - PK[1])
def g2(m, z): return Q.gate(-10.0 - (L2 - m), z)
def tb(z): p = Q.E(z); q = Q.bend(z); return math.hypot(q[0] - p[0], q[1] - p[1])          # length of branch 2 on the gateway line z
dg = (Q.gate(0.0, -1.0)[0] - Q.gate(0.0, 0.0)[0], Q.gate(0.0, -1.0)[1] - Q.gate(0.0, 0.0)[1])
if L2 > 3.0: slots(2.0, 1.5, 7.5, g2, dg, lambda z: (L2 - tb(z) + 0.4, L2 - 0.16))          # a stub of branch 2 (0.5 m with the gateway at 135) carries no line
for k, e in enumerate(EF): e['name'] = 'EFline_piece01_destruct01_line%02d' % (k + 1)
de['eflines'] = EF
TC.smoke(de, [(-6.0, WY + 1.8, 0.2), (1.0, WY + 1.8, 0.2), (PK[0] + 3.0, WY + 1.8, 3.0), (-2.0, 8.0, ZS + RT), (6.0, 14.0, ZS + RT), (XL, 10.0, 12.0)])
xs = [p[0] for p in OUT]; zs = [p[1] for p in OUT]; BB = [min(xs), FOUND, min(zs), max(xs), Q.MTOP + 0.1, max(zs)]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
# lists for the models_building row
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c / 0.381 for c in e['dir']] for e in r1['eflines']]
dock = [['DockingLine_piece01_destruct01_line01', (_b0[0] - 2.0 if len(_foot) == 5 else PK[0] - 4.0), 0.0, X0, 0.0, 0.0, -1.0]]          # stops 2 m before the buttress of the gateway
json.dump(dict(ef={K: ef}, dock={K: dock}), open(os.path.dirname(O.rstrip('/')) + '/listes_db_coude.json', 'w'))
# ---- checks on the file read back
P = r1['platforms']['polys']; OL = [(v[0], v[2]) for v in r1['lines'][0]['verts']]; n = len(OL)
def on_outline(e0, e1): return any((math.hypot(OL[j][0] - a[0], OL[j][1] - a[1]) <= 0.0141 and math.hypot(OL[(j + 1) % n][0] - b_[0], OL[(j + 1) % n][1] - b_[1]) <= 0.0141) for j in range(n) for a, b_ in ((e0, e1), (e1, e0)))
def edges(q): v = q['verts']; return [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
def shared(q1, q2): return sum(1 for a, b_ in edges(q1) for c_, e_ in edges(q2) if max(abs(a[i] - e_[i]) for i in range(3)) < 0.0141 and max(abs(b_[i] - c_[i]) for i in range(3)) < 0.0141)
okn = sum(all(abs(sum(q['normal'][i] * (v[i] - q['verts'][0][i]) for i in range(3))) < 1e-3 for v in q['verts']) for q in P)
foot = [(a, b_) for a, b_ in edges(P[3]) if abs(a[1]) < 1e-6 and abs(b_[1]) < 1e-6]
print('TECH', K, 'platforms', len(P), 'planar', okn, '| shared edges A-B', shared(P[0], P[1]), 'A-landing', shared(P[0], P[2]), 'landing-flight', shared(P[2], P[3]), '| foot edge on two consecutive outline corners:', [on_outline((a[0], a[2]), (b_[0], b_[2])) for a, b_ in foot])
print('  normals', [[round(t, 3) for t in q['normal']] for q in P], 'flight slope deg', round(math.degrees(math.acos(P[3]['normal'][1])), 1))
import collections
print('  ef', len(r1['eflines']), dict(collections.Counter((e['action'], e['parent']) for e in r1['eflines'])), '| collision verts', len(r1['collision']['verts']), 'faces', len(r1['collision']['faces']), '| outline corners', n, '| nogo', len(r1['nogo'][0]))
print('  ends: x=-10', [[round(t, 3) for t in v] for v in P[0]['verts'] if abs(v[0] - X0) < 1e-6], '| gate end', [[round(t, 3) for t in v] for v in P[1]['verts']][1:4])
assert okn == len(P) and shared(P[0], P[1]) == 1 and shared(P[0], P[2]) == 1 and shared(P[2], P[3]) == 1 and all(on_outline((a[0], a[2]), (b_[0], b_[2])) for a, b_ in foot) and len(foot) == 1

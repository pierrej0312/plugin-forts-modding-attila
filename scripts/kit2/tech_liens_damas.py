# -*- coding: utf-8 -*-
"""28 Dec 2026: tech files of the two links of the Damascus gate (kit2_cfg damas_ne / damas_sw, models by kit_biais.py with 'lien'). One piece, one state, indestructible.
Base: the tech of citadel stair e1 (one piece, one state), like the gate elbow (tech_cit_coude.py).
Pan frame = the kit wall frame: z = 0 on the face line, outside = -z, axis at z = 5, walkway z 0.5 .. 9 at 15 m, hard band z -2 .. 10.5.
- platforms [0,0,0]: one polygon per pan; kit end (z 0.5, 3, 9) at the free end; at the gate end the corners of the gate's own end edge (z 0.5, 2, 3, 7) plus 9;
- hard outline / no-go: the band over the whole piece (v2; v1 stopped 0.6 m before the gate end and left walkway corners outside the outline);
- ground_ad: the axis; collision: body and parapet prisms per pan; EF lines: the kit wall recipe; docking: the vanilla segment of the unchanged grid pan (NE only).
usage: KIT=damas_ne|damas_sw python3 tech_liens_damas.py <output folder>   (writes also <output folder>/<key>.listes.json)"""
import sys, os, copy, math, json, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit2_cfg as CF
K = CF.KEY; O = sys.argv[1]; WY, FOUND, MTOP, OZF, CIF, PT = 15.0, -2.0, 16.8, -0.1, 9.3, 0.7
G = json.load(open(f'{CF.W}/{CF.KIT}_geo.json')); AX = [tuple(p) for p in G['axe']]; GE = G['gate_end']; NP = len(AX) - 1
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add2(a, b, k=1.0): return (a[0] + k * b[0], a[1] + k * b[1])
def unit(a): L = math.hypot(*a); return (a[0] / L, a[1] / L)
def cross(a, b): return a[0] * b[1] - a[1] * b[0]
def inter(p, d, q, e): t = cross(sub(q, p), e) / cross(d, e); return add2(p, d, t)
class Pan:
    def __init__(s, a, b):
        u = unit(sub(b, a)); o = (-u[1], u[0])                      # outside on the left of the travel direction (kit_biais)
        s.zv = (-o[0], -o[1]); s.xv = (s.zv[1], -s.zv[0])           # kit wall frame: outside = -z, (x, z) direct like the game frame
        s.a, s.b = (a, b) if (b[0] - a[0]) * s.xv[0] + (b[1] - a[1]) * s.xv[1] > 0 else (b, a)          # a = low x end
        s.f0 = add2(s.a, s.zv, -5.0); s.L = math.hypot(*sub(s.b, s.a))
    def P(s, m, z): return add2(add2(s.f0, s.xv, m), s.zv, z)
PANS = [Pan(AX[i], AX[i + 1]) for i in range(NP)]
GATE = AX[0] if GE == 0 else AX[-1]; FREE = AX[-1] if GE == 0 else AX[0]; PG = PANS[0] if GE == 0 else PANS[-1]; PF = PANS[-1] if GE == 0 else PANS[0]
def end_m(pan, pt_): return 0.0 if math.hypot(*sub(pan.a, pt_)) < 1e-6 else pan.L
MG, MF = end_m(PG, GATE), end_m(PF, FREE); SG = 1.0 if MG == 0.0 else -1.0          # SG: direction of +x from the gate end into the piece
def gate(z, back=0.0): return PG.P(MG + SG * back, z)
def free(z): return PF.P(MF, z)
def bend(z):
    A, B = PANS; return inter(A.P(0.0, z), A.xv, B.P(0.0, z), B.xv)
d = cs2rw.read(open('/root/w/geo/kit2/base_tech_e1.cs2.parsed', 'rb').read()); p1 = d['pieces'][0]; p1['destructs'] = p1['destructs'][:1]; de = p1['destructs'][0]
tpl = copy.deepcopy(de['platforms']['polys'][0]); tpl['flags'] = [0, 0, 0]
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    P = list(pts)
    if area(P) * SGN < 0: P = P[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(p[0]), WY, float(p[1])] for p in P]; q['normal'] = [0.0, 1.0, 0.0]; return q
GZ = (0.5, 2.0, 3.0, 7.0, 9.0)
if NP == 1: POLYS = [poly([free(0.5)] + [gate(z) for z in GZ] + [free(9.0), free(3.0)])]
else: POLYS = [poly([bend(0.5)] + [gate(z) for z in GZ] + [bend(9.0)]), poly([free(0.5), bend(0.5), bend(9.0), free(9.0), free(3.0)])]          # 0: gate pan, 1: free pan
de['platforms']['polys'] = POLYS; de['pipes'] = []; de['arrow_emitters'] = []
BACK = 0.0          # v2 (28 Dec, after the in-game test: units could not step on the pieces): the outline goes to the end of the piece, so no walkway corner is outside its own
# hard outline (no kit wall has one outside). It then overlaps the gate's outline by 0.6 m, like the kit gatehouse and its straights (1.6 m), which work in game.
OUT = [free(-2.0)] + ([bend(-2.0)] if NP == 2 else []) + [gate(-2.0, BACK), gate(10.5, BACK)] + ([bend(10.5)] if NP == 2 else []) + [free(10.5)]
hl = next(l for l in de['lines'] if l['type'] == 5); old = [(v[0], v[2]) for v in hl['verts']]
if area(OUT) * area(old) < 0: OUT = OUT[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in OUT]
GAD = [free(5.0)] + ([bend(5.0)] if NP == 2 else []) + [gate(5.0, BACK)]
de['lines'] = [hl, {'name': 'piece01_destruct01_ground_ad', 'verts': [[float(x), 0.0, float(z)] for x, z in GAD], 'type': 26}]
de['nogo'] = [[([float(x), float(z)], 2) for x, z in OUT]]
def pr(q, y0, y1): return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q]
def quad(z0, z1, a, b): return [a(z0), b(z0), b(z1), a(z1)]
SOL = []
for (a, b) in ([(free, gate)] if NP == 1 else [(free, bend), (bend, gate)]):
    SOL += [pr(quad(OZF, CIF, a, b), FOUND, WY), pr(quad(OZF, OZF + PT, a, b), WY, MTOP)]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
def inside(x, z, vs):
    c_ = False
    for i in range(len(vs)):
        a, b_ = vs[i], vs[(i + 1) % len(vs)]
        if (a[2] > z) != (b_[2] > z) and x < (b_[0] - a[0]) * (z - a[2]) / (b_[2] - a[2]) + a[0]: c_ = not c_
    return c_
EF = []
def add(action, s_, e_, dirv):
    par_ = next((i for i, q in enumerate(POLYS) if all(inside(p[0], p[1], q['verts']) for p in (s_, e_, ((s_[0] + e_[0]) / 2, (s_[1] + e_[1]) / 2)))), None)
    if par_ is None: return
    EF.append(dict(action=action, start=[s_[0], WY, s_[1]], end=[e_[0], WY, e_[1]], dir=[dirv[0] * 0.381, 0.0, dirv[1] * 0.381], parent=par_))
ACT = {0.5: 19, 1.5: 18, 2.5: 21, 3.5: 20}
def mrange(pan, z):          # extent of the pan on its line z, inside the piece (gate end, free end or mitre)
    ends = []
    for q in ([free(z), gate(z)] if NP == 1 else ([bend(z), gate(z)] if pan is PG else [free(z), bend(z)])): ends.append((q[0] - pan.f0[0]) * pan.xv[0] + (q[1] - pan.f0[1]) * pan.xv[1])
    return min(ends), max(ends)
def slots(pan, fc):
    dout = (-pan.zv[0], -pan.zv[1]); lo, hi = max(mrange(pan, z)[0] for z in (1.5, 2.5, 3.5)), min(mrange(pan, z)[1] for z in (1.5, 2.5, 3.5))
    m = fc + 0.5 + math.ceil(lo + 0.35 - fc - 0.5)
    while m <= hi - 0.35 + 1e-6:
        a = ACT[round((m - fc) % 4.0, 1)]
        for z, act in ((1.5, a), (2.5, 3), (3.5, 3)): add(act, pan.P(m + 0.2525, z), pan.P(m - 0.2525, z), dout)
        m += 1.0
    for z, act in ((6.5, 3), (7.5, 3), (8.5, 0)):
        a_, b_ = mrange(pan, z)
        if b_ - a_ > 1.2: add(act, pan.P(a_ + 0.3, z), pan.P(b_ - 0.3, z), pan.zv)
# crenel centres of the builder (kit_biais.cuts_of with LIEN), as a phase on the face line of each pan
E0 = (gate if GE == 0 else free); E1 = (free if GE == 0 else gate); COR = [E0(0.0)] + ([bend(0.0)] if NP == 2 else []) + [E1(0.0)]; CS = []
for i, pan in enumerate(PANS):          # same rule as kit_biais.cuts_of (LIEN): centres at 4k from the start of the pan (travel order of the axis) or at its length - 4k
    Li = math.hypot(*sub(COR[i + 1], COR[i])); t = unit(sub(COR[i + 1], COR[i])); c0 = 4.0 if ((i == 0 and GE != 0) or (NP == 1 and GE == 1)) else Li - 4.0
    q = add2(COR[i], t, c0); CS.append((q[0] - pan.f0[0]) * pan.xv[0] + (q[1] - pan.f0[1]) * pan.xv[1])
for i, pan in enumerate(PANS): slots(pan, CS[i])
for k, e in enumerate(EF): e['name'] = 'EFline_piece01_destruct01_line%02d' % (k + 1)
de['eflines'] = EF
mid = PF.P(PF.L / 2, 0.2); TC.smoke(de, [(mid[0], WY + 1.8, mid[1])])
xs = [p[0] for p in OUT] + [gate(z)[0] for z in (-2.0, 10.5)]; zs = [p[1] for p in OUT] + [gate(z)[1] for z in (-2.0, 10.5)]; BB = [min(xs), FOUND, min(zs), max(xs), MTOP + 0.1, max(zs)]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c_ / 0.381 for c_ in e['dir']] for e in r1['eflines']]
dock = [['DockingLine_piece01_destruct01_line01'] + CF.CFG['lien']['dock']] if CF.CFG['lien'].get('dock') else []
json.dump(dict(ef={K: ef}, dock={K: dock}), open(f'{O}/{K}.listes.json', 'w'))
P = r1['platforms']['polys']
def edges(q): v = q['verts']; return [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
def shared(q1, q2): return sum(1 for a, b_ in edges(q1) for c_, e_ in edges(q2) if max(abs(a[i] - e_[i]) for i in range(3)) < 0.0141 and max(abs(b_[i] - c_[i]) for i in range(3)) < 0.0141)
print('TECH', K, '| pans', [round(p.L, 3) for p in PANS], '| platforms', len(P), 'areas', [round(abs(area([(v[0], v[2]) for v in q['verts']])), 1) for q in P], '| shared edge between pans', shared(P[0], P[1]) if NP == 2 else '-')
print('  gate end (game x, z):', [(round(gate(z)[0], 4), round(gate(z)[1], 4)) for z in GZ], '| free end', [(round(free(z)[0], 4), round(free(z)[1], 4)) for z in (0.5, 3.0, 9.0)])
print('  hard', [(round(x, 3), round(z, 3)) for x, z in OUT], '| ground_ad', [(round(x, 3), round(z, 3)) for x, z in GAD])
print('  ef', len(r1['eflines']), dict(collections.Counter((e['action'], e['parent']) for e in r1['eflines'])), '| collision verts', len(r1['collision']['verts']), 'faces', len(r1['collision']['faces']), '| dock', dock)
assert NP == 1 or shared(P[0], P[1]) == 1

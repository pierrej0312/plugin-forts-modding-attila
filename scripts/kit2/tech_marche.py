# -*- coding: utf-8 -*-
"""Tech file of the two stepped bastions (kit_marche.py), TWO states as vanilla (author, 24 Dec 2026). Base: the vanilla tech of the same building
(eastern_fort_straight_stepped_up / _down_10m_square_bastion_a: 3 pieces, 2 states each, no pipe, no docking line, no file reference).
Kept from vanilla, unchanged: the platforms of every piece and state (ours has the same footprint and levels; damaged state = the terrace with its front notch),
the EF lines (57 then 45 on piece01, 4 on the low end piece), the smoke emitters, the flag.
Ours: hard outline and no-go ring on the foot of our battered base (bastion front at z -8.9, low flank at 8.9 from the middle, city side at 10.5 as the kit straight wall),
collision prisms on our masses (approximation: battered base as a low box, bite of the damaged state as a lowered box), bounding boxes.
usage: KIT=marche_up|marche_down python3 tech_marche.py <output folder>      writes also <output folder>/../listes_db_<kit>.json"""
import sys, os, copy, math, json, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit2_cfg as CF
K = CF.KEY; S = CF.CFG['marche']; O = sys.argv[1]; V = K.replace('jerusalem_fort_', 'eastern_fort_')
d = cs2rw.read(open(f'/root/w/geo/kit2/marche24/van/{V}_tech.cs2.parsed', 'rb').read())
P = {p['name']: p for p in d['pieces']}
def area(q): return sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2
def mx(q): return [(S * x, z) for x, z in q]          # our plan is written for 'up'; 'down' is its mirror in x
def pr(q, y0, y1):
    q = mx(q); y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * len(q)
    return [[x, y0, z] for x, z in q] + [[x, y1[i], z] for i, (x, z) in enumerate(q)]
def R(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
F, W, H, TOP = -2.0, 15.0, 25.0, 26.8
OUT = mx([(-10.0, 10.5), (-10.0, -2.0), (-8.9, -2.0), (-8.9, -8.9), (10.0, -8.9), (10.0, 10.5)])
def masses(damaged):
    M = [pr(R(-10, 10, -0.1, 9.3), F, W),                                   # wall body
         pr(R(-8.9, 10, -8.9, -7.0), F, 1.2), pr(R(-8.9, -7.0, -7.0, -0.1), F, 1.2),          # battered base of the bastion, as a low box
         pr(R(-5.7, 10, 0.6, 5.0), W, H), pr(R(6.2, 10, 5.0, 9.3), W, H),      # high block behind the face line, high walkway
         pr(R(-5.78, 6.2, 5.0, 9.3), W, [W, H, H, W]),                         # stair wedge
         pr(R(-5.78, 6.2, 9.0, 9.3), W, [W + 1.0, H + 1.0, H + 1.0, W + 1.0]), pr(R(6.2, 10, 9.0, 9.3), H, H + 1.0),          # rails on the city side
         pr(R(-5.7, 6.2, 4.5, 5.0), H, H + 1.0), pr(R(-5.7, -5.0, 0.6, 4.5), H, TOP), pr(R(-7.0, -5.0, -0.6, 0.6), H, TOP),      # rail above the stair, parapet of the high block over the low walkway, return
         pr(R(-7.0, -6.3, -7.0, -0.6), H, TOP), pr(R(9.3, 10, -7.0, -0.1), H, TOP),          # flank parapets of the bastion
         pr(R(-8.0, -7.0, -0.1, 0.6), W, 16.8)]                                 # parapet of the low wall between the bastion and the low end piece
    if not damaged:
        M += [pr(R(-7.0, 10, -7.0, 0.6), F, H), pr(R(-7.0, 10, -7.0, -6.3), H, TOP)]
    else:                                                                       # the bite: vanilla notch pulled 0.6 m inside (marche_destr.py), chute of 58 degrees down to the front face
        a, b, zb = -0.56, 5.37, -3.4
        M += [pr(R(-7.0, a, -7.0, 0.6), F, H), pr(R(b, 10, -7.0, 0.6), F, H), pr(R(a, b, zb, 0.6), F, H), pr(R(a, b, -7.0, zb), F, [18.9, 18.9, H - 0.4, H - 0.4]),
              pr(R(-7.0, a, -7.0, -6.3), H, TOP), pr(R(b, 10, -7.0, -6.3), H, TOP)]
    return M
def set_col(de, prisms):
    c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in prisms for t in TC.box_tris(p)])
def bb(de, prisms):
    xs = [v[0] for p in prisms for v in p]; ys = [v[1] for p in prisms for v in p]; zs = [v[2] for p in prisms for v in p]
    if len(de['bbox']) == 6: de['bbox'][:] = [min(xs), max(0.0, min(ys)), min(zs), max(xs), max(ys), max(zs)]
for i, de in enumerate(P['piece01']['destructs']):
    hl = next(l for l in de['lines'] if l['type'] == 5); old = [(v[0], v[2]) for v in hl['verts']]; y = hl['verts'][0][1]
    o = OUT if area(OUT) * area(old) > 0 else OUT[::-1]
    hl['verts'] = [[float(x), y, float(z)] for x, z in o]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in o]]
    m = masses(i == 1); set_col(de, m); bb(de, m + [pr(R(-10, 10, 9.3, 10.5), 0.0, 1.0)])
ENDS = {'piece02': (R(-10, -8, -0.14, 3.0), 11.0, W), 'piece03': (R(8, 10, -0.14, 3.0), 21.0, H)}          # vanilla names: piece02 = low end, piece03 = high end
for n, (q, y0, w) in ENDS.items():
    for i, de in enumerate(P[n]['destructs']):
        m = [pr(q, y0, w)] + ([pr([q[0], q[1], (q[1][0], 0.6), (q[0][0], 0.6)], w, w + 1.8)] if i == 0 else []); set_col(de, m); bb(de, m)
d['bbox'][:] = [-10.0, 0.0, -8.9, 10.0, 26.8, 12.0] if len(d['bbox']) == 6 else d['bbox']          # vanilla top box with our front foot
os.makedirs(O, exist_ok=True); Fn = f'{O}/{K}_tech.cs2.parsed'; open(Fn, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(Fn, 'rb').read())
# lists for the models_building row (EF lines of every piece and state; no docking line, as vanilla)
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c / 0.381 for c in e['dir']] for p in r['pieces'] for de in p['destructs'] for e in de['eflines']]
json.dump(dict(ef={K: ef}, dock={K: []}), open(os.path.dirname(O.rstrip('/')) + f'/listes_db_{CF.KIT}.json', 'w'))
# ---- checks on the file read back
def inside(x, z, vs):
    c = False
    for i in range(len(vs)):
        a, b_ = vs[i], vs[(i + 1) % len(vs)]
        if (a[2] > z) != (b_[2] > z) and x < (b_[0] - a[0]) * (z - a[2]) / (b_[2] - a[2]) + a[0]: c = not c
    return c
for p in r['pieces']:
    for i, de in enumerate(p['destructs']):
        Q = de['platforms']['polys']; okn = sum(all(abs(sum(q['normal'][k] * (v[k] - q['verts'][0][k]) for k in range(3))) < 2e-3 for v in q['verts']) for q in Q)
        par = sum(1 for e in de['eflines'] if e['parent'] < len(Q) and inside((e['start'][0] + e['end'][0]) / 2, (e['start'][2] + e['end'][2]) / 2, Q[e['parent']]['verts']))
        ol = [(v[0], v[2]) for l in de['lines'] if l['type'] == 5 for v in l['verts']]
        out_pl = sum(1 for q in Q for v in q['verts'] if ol and not (min(x for x, z in ol) - 0.01 <= v[0] <= max(x for x, z in ol) + 0.01 and min(z for x, z in ol) - 0.01 <= v[2] <= max(z for x, z in ol) + 0.01))
        print('TECH %s %s state %d | platforms %d planar %d | ef %d, middle inside their parent platform %d | outline corners %d, platform vertices outside its box %d | nogo %d | collision verts %d faces %d | bbox %s' % (
            CF.KIT, p['name'], i + 1, len(Q), okn, len(de['eflines']), par, len(ol), out_pl, len(de['nogo'][0]) if de['nogo'] else 0, len(de['collision']['verts']), len(de['collision']['faces']), [round(t, 2) for t in de['bbox']]))
print('  pipes', sum(len(de['pipes']) for p in r['pieces'] for de in p['destructs']), 'docking lines', sum(len(de['docking_lines']) for p in r['pieces'] for de in p['destructs']), 'file refs', sum(len(de['file_refs']) for p in r['pieces'] for de in p['destructs']), '| top bbox', [round(t, 2) for t in r['bbox']])

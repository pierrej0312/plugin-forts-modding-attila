# -*- coding: utf-8 -*-
"""26 Dec 2026. Tech file of the solid square bastion of the kit (kit_plein.py), TWO states as vanilla. Base: the vanilla tech of egyptian_fort_straight_with_solid_squared_bastion
(3 pieces, 2 states each; no pipe, no file reference, no fire emitter). Kept from vanilla, unchanged: platforms of every piece and state, EF lines (among them the one line of
action 22 on the bastion platform, taken to be the engine place), flag. Ours: hard outline and no-go ring on the foot of our battered base, collision prisms, boxes.
Docking line of the models_building row = the vanilla row. usage: KIT=plein python3 tech_plein.py <output folder>"""
import sys, os, copy, math, json, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit2_cfg as CF
K = CF.KEY; S = 1; O = sys.argv[1]; V = K.replace('jerusalem_fort_', 'egyptian_fort_')
d = cs2rw.read(open(f'/root/w/geo/kit2/plein26/van/rigidmodels/buildings/{V}/{V}_tech.cs2.parsed', 'rb').read())
P = {p['name']: p for p in d['pieces']}
def area(q): return sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2
def mx(q): return [(S * x, z) for x, z in q]          # our plan is written for 'up'; 'down' is its mirror in x
def pr(q, y0, y1):
    q = mx(q); y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * len(q)
    return [[x, y0, z] for x, z in q] + [[x, y1[i], z] for i, (x, z) in enumerate(q)]
def R(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
F, W, TOP = -2.0, 15.0, 16.8
OUT = [(-10.0, 10.5), (-10.0, -2.0), (-8.6, -2.0), (-8.6, -10.1), (8.6, -10.1), (8.6, -2.0), (10.0, -2.0), (10.0, 10.5)]
def masses(damaged):
    M = [pr(R(-10, 10, -0.1, 9.3), F, W), pr(R(-10, 10, 9.0, 9.3), W, 15.2),                                                  # wall body, city kerb
         pr(R(-8.6, 8.6, -10.1, -8.2), F, 1.2), pr(R(-8.6, -6.7, -8.2, -0.1), F, 1.2), pr(R(6.7, 8.6, -8.2, -0.1), F, 1.2)]      # battered base of the bastion, as low boxes
    if not damaged:
        M += [pr(R(-6.7, 6.7, -8.2, 0.6), F, W), pr(R(-6.7, 6.7, -8.2, -7.5), W, TOP), pr(R(-6.7, -6.0, -7.5, 0.6), W, TOP), pr(R(6.0, 6.7, -7.5, 0.6), W, TOP),
              pr(R(-8.0, -6.7, -0.1, 0.6), W, TOP), pr(R(6.7, 8.0, -0.1, 0.6), W, TOP)]
    else:                                                                                                                   # the bastion broken down towards its front (plein_destr.py)
        M += [pr(R(-6.7, 6.7, -4.4, 0.6), F, [13.8, 13.8, W, W]), pr(R(-6.7, 6.7, -8.2, -4.4), F, [9.0, 9.0, 13.8, 13.8])]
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
ENDS = {'piece02': (R(-10, -8, -0.14, 3.0), 11.0, W), 'piece03': (R(8, 10, -0.14, 3.0), 11.0, W)}          # vanilla names: piece02 = low end, piece03 = high end
for n, (q, y0, w) in ENDS.items():
    for i, de in enumerate(P[n]['destructs']):
        m = [pr(q, y0, w)] + ([pr([q[0], q[1], (q[1][0], 0.6), (q[0][0], 0.6)], w, w + 1.8)] if i == 0 else []); set_col(de, m); bb(de, m)
d['bbox'][:] = [-10.0, 0.0, -10.1, 10.0, 16.8, 9.0] if len(d['bbox']) == 6 else d['bbox']          # vanilla top box with our front foot
os.makedirs(O, exist_ok=True); Fn = f'{O}/{K}_tech.cs2.parsed'; open(Fn, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(Fn, 'rb').read())
# lists for the models_building row (EF lines of every piece and state; no docking line, as vanilla)
ef = [[e['name'], e['action']] + e['start'] + e['end'] + [c / 0.381 for c in e['dir']] for p in r['pieces'] for de in p['destructs'] for e in de['eflines']]
DOCK = [['DockingLine_piece01_destruct01_line01', 0.6319999694824219, -7.945000171661377, -0.6040000319480896, -7.945000171661377, 0.0, -1.0]]
json.dump(dict(ef={K: ef}, dock={K: DOCK}), open(os.path.dirname(O.rstrip('/')) + f'/listes_db_{CF.KIT}.json', 'w'))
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

# fire lists against the collision meshes (26 Dec rule)
import struct
bad = 0
for p in r['pieces']:
    for de in p['destructs']:
        nf = len(de['collision']['faces'])
        for key in ('vfx_att', 'vfx2_att'):
            bad += sum(1 for l in (de.get(key) or []) for x in l if x >= nf)
        assert len(de.get('vfx_att') or []) == len(de.get('vfx') or [])
print('  fire emitters', sum(len(de.get('vfx') or []) for p in r['pieces'] for de in p['destructs']), '| list numbers outside the collision mesh', bad, '| EF action 22:', [(e['name'], [round(c, 2) for c in e['start']], [round(c, 2) for c in e['end']], e['parent']) for p in r['pieces'] for de in p['destructs'] for e in de['eflines'] if e['action'] == 22])

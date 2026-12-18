# -*- coding: utf-8 -*-
"""Tech file of the citadel wall m1 rebuilt on 6 Dec (short wall between gate p1 and tower t1, oblique end against t1; see cit_m1.py).
Author, 6 Dec 16:49: INDESTRUCTIBLE, like the towers and the gates (the wall is 5 to 9.7 m long, the bridging columns of the kit are 8.4 m each). So one state
per piece: the damaged and destroyed states of the draft tech are dropped. Starts from the DRAFT tech (pieces, names, templates); every coordinate is rewritten in
the kit frame of the new model (x along the wall, outside towards z < 0; origin at world (87.55, -8.0), x axis at 90 degrees).
- platforms at 15 m: the walkway z 0.5..9.0 up to the oblique face of t1, in four polygons round the two joint tiles (piece02: kit end on the p1 side; piece03: tile against t1);
- EF lines laid like those of the kit walls (measured on jerusalem_fort_straight): row 1 m inside the platform edge, slots 0.5 m every metre, actions 19 / 18 / 21 / 20
  in phase with the crenels, then two rows of action 3; a slot that straddles two polygons is dropped;
- hard outline, no-go ring and the type 26 line of the draft, moved to the new frame; collision from prisms (body with the oblique end, parapet, battered base).
usage: python3 tech_cit_m1.py <output folder>"""
import sys, os, copy, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_m1'; O = sys.argv[1]; WY = 15.0; FOUND = -18.0
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02', 'piece03']
tpl = copy.deepcopy(d['pieces'][0]['destructs'][0]['platforms']['polys'][0]); et = copy.deepcopy(d['pieces'][0]['destructs'][0]['eflines'][0])
for p in d['pieces']: p['destructs'] = p['destructs'][:1]
p1, p2, p3 = d['pieces']; de = p1['destructs'][0]; d2 = p2['destructs'][0]; d3 = p3['destructs'][0]
XP = -4.855
def xe(z): return 4.855 - 0.5 * (z + 0.1)          # oblique end: the south face of t1
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
A, B, C_ = (XP, 3.0), (XP, 9.0), (xe(9.0), 9.0); D_, E_, F_, G_ = (2.59, 4.43), (0.59, 4.43), (1.71, 2.19), (3.71, 2.19); H_ = (xe(0.5), 0.5)
I_, J_, K_, L_, M_ = (-2.855, 0.5), (-2.855, 3.0), (-2.855, 2.19), (-2.855, 4.43), (XP, 4.43)
PL1 = [[I_, H_, G_, F_, K_], [K_, F_, E_, L_, J_], [A, J_, L_, M_], [M_, L_, E_, D_, C_, B]]
PL2 = [[(XP, 0.5), I_, K_, J_, A]]; PL3 = [[E_, F_, G_, D_]]
de['platforms']['polys'] = [poly(p) for p in PL1]; d2['platforms']['polys'] = [poly(p) for p in PL2]; d3['platforms']['polys'] = [poly(p) for p in PL3]
def inside(pt, pts):
    s = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; c = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
        if abs(c) < 1e-9: continue
        if s is None: s = c > 0
        elif (c > 0) != s: return False
    return True
ACT = {0: 19, 1: 18, 2: 21, 3: 20}; EF = {1: [], 2: [], 3: []}; dropped = 0
for zk in (1.5, 2.5, 3.5):
    c = -4.5
    while c + 0.25 < xe(zk) - 0.2:
        S, E2 = (c + 0.25, zk), (c - 0.25, zk); hit = None
        for n, PL in ((1, PL1), (2, PL2), (3, PL3)):
            for i, pp in enumerate(PL):
                if inside(S, pp) and inside(E2, pp): hit = (n, i)
        if hit:
            e = copy.deepcopy(et); L = EF[hit[0]]; e['name'] = f'EFline_piece0{hit[0]}_destruct01_line{len(L) + 1:02d}'; e['action'] = ACT[int(round(c + 7.5)) % 4] if zk == 1.5 else 3
            e['start'] = [float(S[0]), WY, zk]; e['end'] = [float(E2[0]), WY, zk]; e['dir'] = [0.0, 0.0, -0.38]; e['parent'] = hit[1]; L.append(e)
        else: dropped += 1
        c += 1.0
de['eflines'] = EF[1]; d2['eflines'] = EF[2]; d3['eflines'] = EF[3]
def pr(q, y0, y1, q1=None): q1 = q1 or q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
SOL = [pr([(XP, -0.1), (xe(-0.1), -0.1), (xe(9.3), 9.3), (XP, 9.3)], FOUND, WY), pr([(XP, -0.1), (xe(-0.1), -0.1), (xe(0.5), 0.5), (XP, 0.5)], WY, 16.8),
       pr([(XP, -2.0), (xe(-2.0), -2.0), (xe(-0.1), -0.1), (XP, -0.1)], FOUND, 0.0),
       pr([(XP, -2.0), (xe(-2.0), -2.0), (xe(-0.1), -0.1), (XP, -0.1)], 0.0, 2.5, [(XP, -0.15), (xe(-0.15), -0.15), (xe(-0.1), -0.1), (XP, -0.1)])]
def setcol(dd, sol):
    c = dd['collision']; s = TC.outward_sign(c); dd['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in sol for t in TC.box_tris(p)])
setcol(de, SOL); setcol(d2, [pr([(XP, -0.1), (-2.855, -0.1), (-2.855, 3.0), (XP, 3.0)], 11.0, WY)]); setcol(d3, [pr([E_, F_, G_, D_], 11.0, WY)]); TC.attach(d2); TC.attach(d3)
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]
new_h = [(xe(-2.0), -2.0), (XP, -2.0), (XP, 9.3), (xe(9.3), 9.3)]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
for l in de['lines']:
    if l['type'] == 26: y = l['verts'][0][1]; l['verts'] = [[xe(5.0), y, 5.0], [XP, y, 5.0]]
TC.smoke(de, [(0.0, WY, 4.0), (-2.0, WY, 6.5), (1.0, 8.0, -0.1), (-3.0, 12.0, -0.1), (0.0, WY, 1.5)])
BB = [XP, FOUND, -2.0, xe(-2.0), 16.9, 9.3]; d['bbox'][:] = BB
for dd, q in ((de, None), (d2, [(XP, -0.1), (-2.855, 3.0)]), (d3, [E_, F_, G_, D_])):
    b = dd['bbox']
    if len(b) == 6: b[:] = BB if q is None else [min(p[0] for p in q), 11.0, min(p[1] for p in q), max(p[0] for p in q), 16.9, max(p[1] for p in q)]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read())
print('TECH m1 states', [len(p['destructs']) for p in r['pieces']], 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'ef', [len(p['destructs'][0]['eflines']) for p in r['pieces']], 'slots dropped', dropped,
      'stitched', st, 'partial links', pl, 'line types', sorted(l['type'] for l in r['pieces'][0]['destructs'][0]['lines']), 'draft ef state 1', 19 + 3 + 0)

# -*- coding: utf-8 -*-
"""Tech file of the citadel stair e1 rebuilt on 13 Dec (see cit_e1.py). One state (author, 13 Dec): the damaged and destroyed states of the draft tech are dropped.
Starts from the DRAFT tech; every coordinate is rewritten in the frame of the new model (game x = -0.225 - draft z, game z = 4.47 + draft x; game x = -Blender X,
z = -Blender Y).
- platforms: the sloping flight (8.4 m wide, 0 -> 15 m), in two convex polygons (the part along the bastion, the part along the slanting face of m6c). The top edge
  lies on the north edge of the bastion platform (world z -94.05, x 16.03 to 24.43; the bastion has a vertex at both ends), as in the draft;
- no EF line, no teleport, no emitter (as in the draft);
- hard outline and no-go ring: the draft outline in the new frame, widened by the guard wall (0.3 m) on the court side;
- collision: wedges under the flight, guard wall.
usage: python3 tech_cit_e1.py <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_e1'; O = sys.argv[1]; WY = 15.0; FOUND = -18.0
GEO = json.load(open('/root/w/geo/kit2/citadel_e1_geo.json')); XN, NA, NB, X0, X1, YW, YC, RT, RH = (GEO[k] for k in ('XN', 'NA', 'NB', 'X0', 'X1', 'YW', 'YC', 'RT', 'RH'))
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read()); assert [p['name'] for p in d['pieces']] == ['piece01']
p1 = d['pieces'][0]; p1['destructs'] = p1['destructs'][:1]; de = p1['destructs'][0]
print('draft: platform polys', len(de['platforms']['polys']), 'ef', len(de['eflines']), 'pipes', len(de['pipes']), 'emitters', len(de['arrow_emitters']))
tpl = copy.deepcopy(de['platforms']['polys'][0])
old_h = [(-0.225 - v[2], 4.47 + v[0]) for v in next(l for l in de['lines'] if l['type'] == 5)['verts']]
def g(X, Y): return (-X, -Y)
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def hh(X): return max(0.0, min(WY, WY * (X0 - X) / (X0 - X1)))
def poly(pts):
    P = [(g(X, Y), hh(X)) for X, Y in pts]
    if area([p for p, _ in P]) * SGN < 0: P = P[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), float(y), float(z)] for (x, z), y in P]
    a, b, c = q['verts'][0], q['verts'][1], q['verts'][2]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.sqrt(sum(t * t for t in n)); n = [t / L for t in n]
    if n[1] < 0: n = [-t for t in n]
    q['normal'] = n; return q
de['platforms']['polys'] = [poly([(X1, YC), (XN, YC), (XN, -NA), (XN, YW), (X1, YW)]), poly([(XN, YC), (X0, YC), (X0, -NB), (XN, -NA)])] if NB > 0 else [poly([(X1, YC), (X0, YC), (X0, YW), (X1, YW)])]
de['eflines'] = []; de['pipes'] = []; de['arrow_emitters'] = []
def pr(q, y0, y1): q = [g(*p) for p in q]; y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * 4; return [[x, y0, z] for x, z in q] + [[x, y1[i], z] for i, (x, z) in enumerate(q)]
HN = hh(XN)
SOL = [pr([(X1, YC), (XN, YC), (XN, YW), (X1, YW)], FOUND, [WY, HN, HN, WY]), pr([(XN, YC), (X0, YC), (X0, -NB), (XN, -NA)] if NB > 0 else [(XN, YC), (X0, YC), (X0, YW), (XN, YW)], FOUND, [HN, 0.0, 0.0, HN]),
       pr([(X1, YC - RT), (X0, YC - RT), (X0, YC), (X1, YC)], FOUND, [WY + RH, RH, RH, WY + RH])]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
hl = next(l for l in de['lines'] if l['type'] == 5)
new_h = [g(*p) for p in ([(X1, YC - RT), (X0, YC - RT), (X0, -NB), (XN, -NA), (XN, YW), (X1, YW)] if NB > 0 else [(X1, YC - RT), (X0, YC - RT), (X0, YW), (X1, YW)])]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
dev = max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in new_h) for a in old_h)
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
sm = [(-7.0, -4.0), (-2.0, -4.0), (3.0, -4.0), (8.0, -4.0), (-6.0, YC - RT), (-1.0, YC - RT)]
TC.smoke(de, [(g(X, Y)[0], hh(X) if Y > YC - RT else max(1.0, hh(X) - 3.0), g(X, Y)[1]) for X, Y in sm])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs), FOUND, min(zs), max(xs), WY + RH + 0.1, max(zs)]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
print('TECH e1 states', [len(p['destructs']) for p in r['pieces']], 'platform polys', len(r1['platforms']['polys']), 'normals', [[round(t, 3) for t in q['normal']] for q in r1['platforms']['polys']],
      'ef', len(r1['eflines']), 'pipes', len(r1['pipes']), 'stitched', st, 'partial links', pl, 'outline: max distance draft -> new', round(dev, 2))
print('world', [[(round(16.03 + v[2], 2), round(v[1], 2), round(-83.725 - v[0], 2)) for v in q['verts']] for q in r1['platforms']['polys']])
print('outline draft (new frame)', [(round(a, 2), round(b, 2)) for a, b in old_h]); print('outline new', [(round(a, 2), round(b, 2)) for a, b in new_h])

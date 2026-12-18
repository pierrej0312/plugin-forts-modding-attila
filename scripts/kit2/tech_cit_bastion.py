# -*- coding: utf-8 -*-
"""Tech file of the bastion block rebuilt on 6 Dec (see cit_bastion.py). One state per piece (the draft had three for piece01: dropped, a solid block is not a wall).
Starts from the DRAFT tech and keeps its frame (world - (20.5, -100.5)).
- platform at 15 m, PLAYABLE, over the whole block including the former hole towards t4 (author, 6 Dec 20:31): six convex polygons + the joint tile towards m4.
  Its edges are the platform edges of the neighbours (0.3 m inside the court faces of m6a, m6b, m6c, i.e. over their wall tops, as in the drafts; the end of m6a;
  the walkway end of m4; the top of stair e1), with a vertex wherever a neighbour has one; 0.3 m back from the east edge above e1 (kerb);
- 7 Dec: two more vertices on the west edge (world z -87.15 and -106.35) = the two top corners of the scree platform of m6b destroyed (tech_cit_rampe.py);
- EF lines: those of the draft that still lie on the platform, unchanged;
- hard outline and no-go ring = the new footprint; collision from five boxes; no teleport, no emitter.
usage: python3 tech_cit_bastion.py <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_bastion'; O = sys.argv[1]; WY = 15.0; FOUND = -18.0
GEO = json.load(open('/root/w/geo/kit2/citadel_bastion_geo.json')); TX0, TX1, TZ0, TZ1 = GEO['tile']
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read()); assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02']
for p in d['pieces']: p['destructs'] = p['destructs'][:1]
p1, p2 = d['pieces']; de = p1['destructs'][0]; d2 = p2['destructs'][0]
tpl = copy.deepcopy(de['platforms']['polys'][0])
def L(xw, zw): return (xw - 20.5, zw + 100.5)          # world -> local (game x, z)
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    pts = [L(*p) for p in pts]; pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; q['normal'] = [0.0, 1.0, 0.0]; return q
def zt(x): return -107.9 - (x - 14.5) * 0.1 / 12.0     # north line of t4
XW, XK, XE = -0.3, 15.73, 25.65; ZN, ZE1, ZS = -79.42, -94.05, -115.49
PL1 = [[(XW, ZN), (XK, ZN), (XK, ZE1), (14.5, ZE1), (XW, ZE1), (XW, -87.15), (XW, -85.75), (XW, -83.75)],                                        # north-west part, behind m6c and m6b
       [(XW, ZE1), (14.5, ZE1), (14.5, zt(14.5)), (XW, zt(14.5)), (XW, -107.75), (XW, -106.35)],                                                  # middle band, west
       [(14.5, ZE1), (XK, ZE1), (16.03, ZE1), (TX0, ZE1), (TX0, TZ1), (TX0, TZ0), (TX0, zt(TX0)), (14.5, zt(14.5))],               # middle band, towards the top of e1
       [(TX0, ZE1), (24.43, ZE1), (XE, ZE1), (XE, -94.35), (XE, TZ1), (TX0, TZ1)],                                                 # north of the tile, against m4
       [(TX0, TZ0), (XE, TZ0), (XE, zt(XE)), (TX0, zt(TX0))],                                                                      # south of the tile
       [(XW, zt(14.5)), (14.5, zt(14.5)), (14.5, ZS), (6.95, ZS), (XW, ZS), (XW, -109.75)],                                        # behind m6a (west pan and south pan)
       [(6.95, ZS), (14.5, ZS), (14.5, -120.0), (6.95, -120.0)]]                                                                   # the former hole, up to the tower of t4
PL2 = [[(TX0, TZ0), (XE, TZ0), (XE, TZ1), (TX0, TZ1)]]
old_ef = de['eflines']
de['platforms']['polys'] = [poly(p) for p in PL1]; d2['platforms']['polys'] = [poly(p) for p in PL2]
def inside(pt, pts):
    s = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; c = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
        if abs(c) < 1e-9: continue
        if s is None: s = c > 0
        elif (c > 0) != s: return False
    return True
LP = [[L(*p) for p in q] for q in PL1]; kept = []
for e in old_ef:
    hit = [i for i, q in enumerate(LP) if inside((e['start'][0], e['start'][2]), q) and inside((e['end'][0], e['end'][2]), q)]
    if hit: e = copy.deepcopy(e); e['parent'] = hit[0]; e['name'] = f'EFline_piece01_destruct01_line{len(kept) + 1:02d}'; kept.append(e)
de['eflines'] = kept; d2['eflines'] = []; de['pipes'] = []; de['arrow_emitters'] = []
def pr(x0, x1, z0, z1, y0, y1): q = [L(x0, z0), L(x1, z0), L(x1, z1), L(x0, z1)]; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q]
SOL = [pr(0.0, 16.03, -94.05, -79.72, FOUND, WY), pr(0.0, 25.65, -107.95, -94.05, FOUND, WY), pr(0.0, 14.5, -115.19, -107.95, FOUND, WY), pr(6.95, 14.5, -120.0, -115.19, FOUND, WY), pr(25.65, 26.5, -108.0, -103.3, FOUND, WY)]
def setcol(dd, sol):
    c = dd['collision']; s = TC.outward_sign(c); dd['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in sol for t in TC.box_tris(p)])
setcol(de, SOL); setcol(d2, [pr(TX0, TX1, TZ0, TZ1, 11.0, WY)]); TC.attach(d2)
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]
new_h = [L(*p) for p in GEO['world']]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.smoke(de, [(*L(5, -90)[:1], WY, L(5, -90)[1]), (*L(8, -105)[:1], WY, L(8, -105)[1]), (*L(20, -100)[:1], WY, L(20, -100)[1]), (*L(10, -118)[:1], WY, L(10, -118)[1])])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs), FOUND, min(zs), max(xs), 15.3, max(zs)]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
if len(d2['bbox']) == 6: t = [L(TX0, TZ0), L(TX1, TZ1)]; d2['bbox'][:] = [t[0][0], 11.0, t[0][1], t[1][0], 15.1, t[1][1]]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
A = sum(abs(area(q)) for q in LP) + abs(area([L(*p) for p in PL2[0]]))
print('TECH bastion states', [len(p['destructs']) for p in r['pieces']], 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'platform area m2', round(A, 1), 'ef kept', len(kept), 'of', len(old_ef),
      'stitched', st, 'partial links', pl, 'convex', [all((lambda a, b, c: ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])))(q[i], q[(i + 1) % len(q)], q[(i + 2) % len(q)]) * (1 if area(q) > 0 else -1) >= -1e-6 for i in range(len(q))) for q in LP])

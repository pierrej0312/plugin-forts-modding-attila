# -*- coding: utf-8 -*-
"""Tech file of the citadel wall m6a rebuilt on 6 Dec (south-west corner wall of the bastion, two pans; see cit_m6a.py).
Author, 6 Dec 19:10: INDESTRUCTIBLE, south pan shortened to the west face of t4. One state per piece: the damaged and destroyed states of the draft are dropped.
Starts from the DRAFT tech; every coordinate is rewritten in the frame of the new model (x = draft x, z = draft z + 7.99; game x = -Blender X, z = -Blender Y).
- platforms at 15 m: the walkway (0.5 m inside the outer face lines, 0.3 m inside the court faces: the edge shared with the platform of the bastion in the drafts),
  three polygons + the end piece;
- EF lines laid like those of the kit walls on each pan (row 1 m inside the platform edge, slots of 0.5 m every metre, actions 19 / 18 / 21 / 20 in phase with the
  crenels of the pan, then two rows of action 3); the rows stop before the corner so that they do not cross; a slot astride two polygons is dropped;
- hard outline and no-go ring = footprint with the battered base; the type 26 line of the draft, cut at the new east end;
- collision from boxes (two body blocks, two parapets, battered base in two runs).
usage: python3 tech_cit_m6a.py <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_m6a'; O = sys.argv[1]; WY = 15.0; FOUND = -18.0
GEO = json.load(open('/root/w/geo/kit2/citadel_m6a_geo.json')); XE, XB, YN = GEO['XE'], GEO['XB'], GEO['YN']
OZ, CI = 0.1, -9.3; XBC = XB - 9.4
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02']
tpl = copy.deepcopy(d['pieces'][0]['destructs'][0]['platforms']['polys'][0]); et = copy.deepcopy(d['pieces'][0]['destructs'][0]['eflines'][0])
old_h = [(v[0], v[2] + 7.99) for v in next(l for l in d['pieces'][0]['destructs'][0]['lines'] if l['type'] == 5)['verts']]
old26 = [[(min(v[0], -XE), v[1], v[2] + 7.99) for v in l['verts']] for l in d['pieces'][0]['destructs'][0]['lines'] if l['type'] == 26]
for p in d['pieces']: p['destructs'] = p['destructs'][:1]
p1, p2 = d['pieces']; de = p1['destructs'][0]; d2 = p2['destructs'][0]
def g(X, Y): return (-X, -Y)                       # Blender (X, Y) -> game (x, z)
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    pts = [g(*p) for p in pts]; pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
# walkway (Blender): edges
YA, XW_ = OZ - 0.6, XB - 0.6                       # platform edges behind the two parapets
YAc, XWc = CI + 0.3, XBC + 0.3                     # and along the two court faces (shared with the bastion)
YT = YN + 2.0; XT = XB - 3.1                       # end piece: the last 2 m of pan W, 2.5 m wide behind the parapet
TN = [(XT, YN), (XW_, YN), (XW_, YT), (XT, YT)]
PL1 = [[(XE, YAc), (XWc, YAc), (XWc, YA), (XE, YA), (XE, -4.49)],      # (XE, -4.49) = world z -120: the corner of the bastion platform on the end of m6a (the end is shared with the bastion from there to the court edge)
       [(XWc, YT), (XT, YT), (XW_, YT), (XW_, YA), (XWc, YA), (XWc, YAc)],
       [(XWc, YN), (XT, YN), (XT, YT), (XWc, YT)]]
PL2 = [TN]
de['platforms']['polys'] = [poly(p) for p in PL1]; d2['platforms']['polys'] = [poly(p) for p in PL2]
def inside(pt, pts):
    s = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; c = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
        if abs(c) < 1e-9: continue
        if s is None: s = c > 0
        elif (c > 0) != s: return False
    return True
# EF lines. A pan = (local -> Blender function, outward direction in Blender, crenel centre, [(row offset from the face line, local x range)])
ACT = {0: 19, 1: 18, 2: 21, 3: 20}; EF = {1: [], 2: []}; dropped = 0
LS = lambda s, t: (s, OZ - t); LW = lambda s, t: (XB - t, -s)
PANS = [(LS, (0, 1), GEO['CCS'], [(1.6, XE + 0.2, XW_ - 0.2), (2.6, XE + 0.2, 0.9), (3.6, XE + 0.2, 0.9)]),
        (LW, (1, 0), GEO['CCW'], [(1.6, 2.0, -YN - 0.2), (2.6, 4.2, -YN - 0.2), (3.6, 4.2, -YN - 0.2)])]
for L, out, cc, rows in PANS:
    for r, (t, s0, s1) in enumerate(rows):
        s = cc + 0.5 + math.ceil((s0 + 0.25 - cc - 0.5)) * 1.0
        while s + 0.25 <= s1:
            S, E2 = L(s - 0.25, t), L(s + 0.25, t); hit = None          # kit x = -local x: the line starts at its high kit x end
            for n, PL in ((1, PL1), (2, PL2)):
                for i, pp in enumerate(PL):
                    if inside(S, pp) and inside(E2, pp): hit = (n, i)
            if hit:
                e = copy.deepcopy(et); Lst = EF[hit[0]]; e['name'] = f'EFline_piece0{hit[0]}_destruct01_line{len(Lst) + 1:02d}'
                e['action'] = ACT[int(round(-(s - cc) + 2 + 7.5)) % 4] if r == 0 else 3
                gs, ge = g(*S), g(*E2); go = g(*out); e['start'] = [float(gs[0]), WY, float(gs[1])]; e['end'] = [float(ge[0]), WY, float(ge[1])]; e['dir'] = [0.38 * go[0], 0.0, 0.38 * go[1]]; e['parent'] = hit[1]; Lst.append(e)
            else: dropped += 1
            s += 1.0
de['eflines'] = EF[1]; d2['eflines'] = EF[2]
# collision
def pr(q, y0, y1, q1=None): q = [g(*p) for p in q]; q1 = [g(*p) for p in q1] if q1 else q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
def rc(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
F = 1.9; FP = 1.0          # FP: plinth of the m6 (16 Dec evening), F: kept for the hard outline
SOL = [pr(rc(XE, XB, CI, OZ), FOUND, WY), pr(rc(XBC, XB, YN, CI), FOUND, WY),
       pr(rc(XE, XB, OZ - 0.7, OZ), WY, 16.8), pr(rc(XB - 0.7, XB, YN, OZ - 0.7), WY, 16.8),
       pr(rc(XE, XB + FP, OZ, OZ + FP), FOUND, 7.0), pr(rc(XB, XB + FP, YN, OZ), FOUND, 7.0),
       pr(rc(XE, XB + FP, OZ, OZ + FP), 7.0, 10.0, rc(XE, XB + 0.05, OZ, OZ + 0.05)), pr(rc(XB, XB + FP, YN, OZ), 7.0, 10.0, rc(XB, XB + 0.05, YN, OZ))]
def setcol(dd, sol):
    c = dd['collision']; s = TC.outward_sign(c); dd['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in sol for t in TC.box_tris(p)])
setcol(de, SOL); setcol(d2, [pr(rc(XT, XB, YN, YT), 11.0, WY)]); TC.attach(d2)
# hard outline, no-go ring, type 26 line
hl = next(l for l in de['lines'] if l['type'] == 5)
new_h = [g(*p) for p in [(XE, CI), (XBC, CI), (XBC, YN), (XB + F, YN), (XB + F, OZ + F), (XE, OZ + F)]]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
dev = max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in new_h) for a in old_h)
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
k = 0
for l in de['lines']:
    if l['type'] == 26: l['verts'] = [[float(x), float(y), float(z)] for x, y, z in old26[k]]; k += 1
sm = [g(-8.0, -4.0), g(0.0, -5.0), g(0.0, -12.0)]
TC.smoke(de, [(sm[0][0], WY, sm[0][1]), (sm[1][0], WY, sm[1][1]), (sm[2][0], WY, sm[2][1]), (g(-6.0, OZ)[0], 8.0, g(-6.0, OZ)[1]), (g(XB, -8.0)[0], 12.0, g(XB, -8.0)[1])])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs), FOUND, min(zs), max(xs), 16.9, max(zs)]; d['bbox'][:] = BB
def bb(q): q = [g(*p) for p in q]; return [min(p[0] for p in q), 11.0, min(p[1] for p in q), max(p[0] for p in q), 16.9, max(p[1] for p in q)]
for dd, q in ((de, None), (d2, rc(XT, XB, YN, YT))):
    b = dd['bbox']
    if len(b) == 6: b[:] = BB if q is None else bb(q)
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); Fp = f'{O}/{K}_tech.cs2.parsed'; open(Fp, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(Fp, 'rb').read())
import collections
print('TECH m6a states', [len(p['destructs']) for p in r['pieces']], 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'ef', [len(p['destructs'][0]['eflines']) for p in r['pieces']],
      'actions', dict(collections.Counter(e['action'] for p in r['pieces'] for e in p['destructs'][0]['eflines'])), 'slots dropped', dropped, 'stitched', st, 'partial links', pl,
      'line types', sorted(l['type'] for l in r['pieces'][0]['destructs'][0]['lines']), 'draft ef state 1', 93 + 1, 'outline: max distance draft -> new', round(dev, 2))

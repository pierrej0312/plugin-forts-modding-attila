# -*- coding: utf-8 -*-
"""Tech file of the citadel wall m6c rebuilt on 6 Dec (north-west corner wall of the bastion, three pans; see cit_m6c.py).
INDESTRUCTIBLE: one state per piece, the damaged and destroyed states of the draft are dropped. Starts from the DRAFT tech; every coordinate is rewritten in the frame
of the new model (x = -(draft z), z = draft x + 9.3; game x = -Blender X, z = -Blender Y).
- platforms at 15 m: the walkway (0.5 m inside the outer face lines, 0.3 m inside the court faces), six polygons + the two end pieces; the part towards m7 is cut
  along the axes of m7 (3.54 degrees off);
- EF lines laid like those of the kit walls: on pans W and N a row 1 m inside the platform edge (slots of 0.5 m every metre, actions 19 / 18 / 21 / 20 in phase with
  the crenels), then two rows of action 3; on the stub towards m7 (solid parapet) three slots per row, actions 19 / 20 / 19; a slot astride two polygons is dropped;
- hard outline and no-go ring = footprint with the battered base; the type 26 line of the draft in the new frame;
- collision from prisms (three body blocks, three parapets, battered base in three runs).
usage: python3 tech_cit_m6c.py <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_m6c'; O = sys.argv[1]; WY = 15.0; FOUND = -18.0
GEO = json.load(open('/root/w/geo/kit2/citadel_m6c_geo.json')); XS, XB, LS, XF, LN1 = (GEO[k] for k in ('XS', 'XB', 'LS', 'XF', 'LN1'))
OZ, CI = 0.1, -9.3; XBC = XB - 9.4; TS, NS, OS = GEO['TS'], GEO['NS'], GEO['OS']
def ws(x, y): return (OS[0] + x * TS[0] + y * NS[0], OS[1] + x * TS[1] + y * NS[1])          # frame of the stub towards m7 -> Blender
def xs_at(X, y): return (X - OS[0] - y * NS[0]) / TS[0]                                      # local x of the point of the line local y = y that is at Blender X
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02', 'piece03']
tpl = copy.deepcopy(d['pieces'][0]['destructs'][0]['platforms']['polys'][0]); et = copy.deepcopy(d['pieces'][0]['destructs'][0]['eflines'][0])
old_h = [(-v[2], v[0] + 9.3) for v in next(l for l in d['pieces'][0]['destructs'][0]['lines'] if l['type'] == 5)['verts']]
old26 = [[(-v[2], v[1], v[0] + 9.3) for v in l['verts']] for l in d['pieces'][0]['destructs'][0]['lines'] if l['type'] == 26]
for p in d['pieces']: p['destructs'] = p['destructs'][:1]
p1, p2, p3 = d['pieces']; de = p1['destructs'][0]; d2 = p2['destructs'][0]; d3 = p3['destructs'][0]
def g(X, Y): return (-X, -Y)                       # Blender (X, Y) -> game (x, z)
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    pts = [g(*p) for p in pts]; pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
# walkway (Blender): edges
YA, XN_ = OZ - 0.6, XB - 0.6                       # platform edges behind the parapets of pans W and N
YAc, XNc = CI + 0.3, XBC + 0.3                     # and along the court faces (bastion)
YS, YSc = OZ - 0.6, CI + 0.3                       # frame of the stub: behind its parapet, along the east (court) face
YE = GEO['YE']; YEc = YE + 0.3          # 13 Dec: east face on the line of the bastion (world x 16.03), platform edge 0.3 m behind it
def es(x, Y=None): Y = YEc if Y is None else Y; return ws(x, (Y - OS[1] - x * TS[1]) / NS[1])          # point of the line Blender Y = Y on the cross line local x of the stub
c1 = ws(xs_at(XN_, YS), YS); f1 = (XN_, YEc); f0 = (XNc, YEc)      # points of the lines of the stub on the edges X = XN_ and X = XNc
XT = LS - 2.0; XM = -3.5; fM = (XM, YEc)           # W | corner split on a slot boundary of pan W
T2 = [(XS, -3.0), (XS + 2.0, -3.0), (XS + 2.0, YA), (XS, YA)]; T3 = [ws(XT, -3.0), ws(LS, -3.0), ws(LS, YS), ws(XT, YS)]
PL1 = [[(XS, YAc), (XS + 2.0, YAc), (XS + 2.0, -3.0), (XS, -3.0)],
       [(XS + 2.0, YAc), (XNc, YAc), (XM, YAc), (XM, YA), (XS + 2.0, YA), (XS + 2.0, -3.0)],
       [(XM, YA), (XM, YAc), fM, f1, c1, (XN_, YA)],
       [(XNc, YAc), f0, fM, (XM, YAc)],                      # the 0.42 m left along the bastion edge of pan N
       [c1, f1, es(XT), ws(XT, -3.0), ws(XT, YS)],
       [ws(XT, -3.0), es(XT), es(LS), ws(LS, -3.0)]]
PL2 = [T2]; PL3 = [T3]
de['platforms']['polys'] = [poly(p) for p in PL1]; d2['platforms']['polys'] = [poly(p) for p in PL2]; d3['platforms']['polys'] = [poly(p) for p in PL3]
def inside(pt, pts):
    s = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; c = (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0])
        if abs(c) < 1e-9: continue
        if s is None: s = c > 0
        elif (c > 0) != s: return False
    return True
# EF lines. A pan = (local -> Blender function, outward direction in Blender, crenel centre, [(row offset from the face line, local x range)])
ACT = {0: 19, 1: 18, 2: 21, 3: 20}; EF = {1: [], 2: [], 3: []}; dropped = 0
LW = lambda s, t: (s, OZ - t); LN = lambda s, t: (XB - t, -s); LSt = lambda s, t: ws(s, OZ - t)
PANS = [(LW, (0, 1), GEO['CCW'], [(1.6, XS + 0.2, XN_ - 0.2), (2.6, XS + 0.2, 0.9), (3.6, XS + 0.2, 0.9)], None),
        (LN, (1, 0), GEO['CCN'], [(1.6, 2.0, LN1 - 0.3), (2.6, 4.2, LN1 - 0.3), (3.6, 4.2, LN1 - 0.3)], None),
        (LSt, (NS[0], NS[1]), 0.58, [(1.6, 0.8, LS - 0.2), (2.6, 0.8, LS - 0.2), (3.6, 0.8, LS - 0.2)], [19, 20, 19])]
for L, out, cc, rows, fixed in PANS:
    for r, (t, s0, s1) in enumerate(rows):
        s = cc + 0.5 + math.ceil((s0 + 0.25 - cc - 0.5)) * 1.0; k = 0
        while s + 0.25 <= s1:
            S, E2 = L(s - 0.25, t), L(s + 0.25, t); hit = None
            for n, PL in ((1, PL1), (2, PL2), (3, PL3)):
                for i, pp in enumerate(PL):
                    if inside(S, pp) and inside(E2, pp): hit = (n, i)
            if hit:
                e = copy.deepcopy(et); Lst = EF[hit[0]]; e['name'] = f'EFline_piece0{hit[0]}_destruct01_line{len(Lst) + 1:02d}'
                e['action'] = (fixed[k % len(fixed)] if fixed else ACT[int(round(-(s - cc) + 2 + 7.5)) % 4]) if r == 0 else 3
                gs, ge = g(*S), g(*E2); go = g(*out); e['start'] = [float(gs[0]), WY, float(gs[1])]; e['end'] = [float(ge[0]), WY, float(ge[1])]; e['dir'] = [0.38 * go[0], 0.0, 0.38 * go[1]]; e['parent'] = hit[1]; Lst.append(e)
            else: dropped += 1
            s += 1.0; k += 1
de['eflines'] = EF[1]; d2['eflines'] = EF[2]; d3['eflines'] = EF[3]
# collision
def pr(q, y0, y1, q1=None): q = [g(*p) for p in q]; q1 = [g(*p) for p in q1] if q1 else q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
def rc(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
F = 1.9; FP = 1.0          # FP: plinth of the m6 (16 Dec evening), F: kept for the hard outline
PC = (XB, GEO['PC'][1]); e_ = es(LS, YE); fF = (XBC, YE); dD = ws(LS, OZ); eN = (XB, YE)
SOL = [pr(rc(XS, XB, CI, OZ), FOUND, WY), pr([(XBC, CI), (XB, CI), eN, fF], FOUND, WY), pr([PC, eN, e_, dD], FOUND, WY),
       pr(rc(XS, XB, OZ - 0.7, OZ), WY, 16.8), pr(rc(XB - 0.7, XB, PC[1], OZ - 0.7), WY, 16.8), pr([ws(-0.7, OZ - 0.7), ws(LS, OZ - 0.7), ws(LS, OZ), ws(-0.7, OZ)], WY, 16.8),
       pr(rc(XS, XB + FP, OZ, OZ + FP), FOUND, 7.0), pr(rc(XB, XB + FP, PC[1] + FP, OZ), FOUND, 7.0), pr([ws(0.0, OZ), ws(LS, OZ), ws(LS, OZ + F), ws(0.0, OZ + F)], FOUND, 0.0),
       pr(rc(XS, XB + FP, OZ, OZ + FP), 7.0, 10.0, rc(XS, XB + 0.05, OZ, OZ + 0.05)), pr(rc(XB, XB + FP, PC[1] + FP, OZ), 7.0, 10.0, rc(XB, XB + 0.05, PC[1] + 0.05, OZ)),
       pr([ws(0.0, OZ), ws(LS, OZ), ws(LS, OZ + F), ws(0.0, OZ + F)], 0.0, 2.5, [ws(0.0, OZ), ws(LS, OZ), ws(LS, OZ + 0.05), ws(0.0, OZ + 0.05)])]
def setcol(dd, sol):
    c = dd['collision']; s = TC.outward_sign(c); dd['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in sol for t in TC.box_tris(p)])
B2 = rc(XS, XS + 2.0, -3.0, OZ); B3 = [ws(XT, -3.0), ws(LS, -3.0), ws(LS, OZ), ws(XT, OZ)]
setcol(de, SOL); setcol(d2, [pr(B2, 11.0, WY)]); setcol(d3, [pr(B3, 11.0, WY)]); TC.attach(d2); TC.attach(d3)
# hard outline, no-go ring, type 26 line
hl = next(l for l in de['lines'] if l['type'] == 5)
new_h = [g(*p) for p in [(XS, CI), (XBC, CI), fF, e_, ws(LS, OZ + F), ws(xs_at(XB + F, OZ + F), OZ + F), (XB + F, OZ + F), (XS, OZ + F)]]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
dev = max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in new_h) for a in old_h)
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
k = 0
for l in de['lines']:
    if l['type'] == 26: l['verts'] = [[float(x), float(y), float(z)] for x, y, z in old26[k]]; k += 1
sm = [g(-4.0, -4.0), g(1.0, -8.0), g(1.0, -18.0)]
TC.smoke(de, [(sm[0][0], WY, sm[0][1]), (sm[1][0], WY, sm[1][1]), (sm[2][0], WY, sm[2][1]), (g(-3.0, OZ)[0], 8.0, g(-3.0, OZ)[1]), (g(XB, -8.0)[0], 12.0, g(XB, -8.0)[1])])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs), FOUND, min(zs), max(xs), 16.9, max(zs)]; d['bbox'][:] = BB
def bb(q): q = [g(*p) for p in q]; return [min(p[0] for p in q), 11.0, min(p[1] for p in q), max(p[0] for p in q), 16.9, max(p[1] for p in q)]
for dd, q in ((de, None), (d2, B2), (d3, B3)):
    b = dd['bbox']
    if len(b) == 6: b[:] = BB if q is None else bb(q)
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); Fp = f'{O}/{K}_tech.cs2.parsed'; open(Fp, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(Fp, 'rb').read())
import collections
print('TECH m6c states', [len(p['destructs']) for p in r['pieces']], 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'ef', [len(p['destructs'][0]['eflines']) for p in r['pieces']],
      'actions', dict(collections.Counter(e['action'] for p in r['pieces'] for e in p['destructs'][0]['eflines'])), 'slots dropped', dropped, 'stitched', st, 'partial links', pl,
      'line types', sorted(l['type'] for l in r['pieces'][0]['destructs'][0]['lines']), 'draft ef state 1', 91 + 3 + 1, 'outline: max distance draft -> new', round(dev, 2))

# -*- coding: utf-8 -*-
"""Tech file of the citadel tower t6 rebuilt on 6 Dec. Starts from the DRAFT tech of t6 (pieces, names, templates) and replaces every coordinate: the tower is now in
its own frame (kit convention, outside towards z < 0, the massif behind at z = +10.8; see cit_t6.py).
- platforms: the terrace at 20 m (three polygons round the notch, inside the parapets: |x|, |z| <= 10.5), the stair (one sloped polygon 20 -> 15 m, 8.5 m wide),
  the landing at 15 m and the joint tile (piece02, flat; it sloped in the draft);
- EF lines on the terrace along the three outer parapets, laid like those of the kit walls (measured on jerusalem_fort_straight): a first row 1 m inside the platform
  edge, slots 0.5 m long every metre, actions 19 / 18 / 21 / 20 with a period of 4 m in phase with the crenels (18 and 21 on the two sides of a crenel), then two rows of
  action 3 one and two metres behind. The draft had 212 lines with its own merlon period (2.2 m);
- no teleport passage (none in the draft);
- one arrow emitter behind every darkened loop (list written by cit_t6.py), 0.1 m behind the face;
- collision from boxes: body round the notch, floor of the notch, stair wedge, low walls of the terrace, battered base; hard outline and no-go ring: base + 0.1 m on the
  three outer sides, flush at the back; bbox, flag, smoke anchors.
usage: python3 tech_cit_t6.py <output folder>"""
import sys, os, copy, json, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_t6'; O = sys.argv[1]; WY, TOP = 15.0, 20.0
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
p1, p2 = d['pieces']; de = p1['destructs'][0]; assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02']
H, PE, NX, NZ, LZ = 10.8, 10.5, 4.25, 2.5, 8.8; KX = NX + 0.35; FOUND = -18.0; GO, GH = 0.6, 2.5; E_ = H + 0.35
tpl = copy.deepcopy(de['platforms']['polys'][0])
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):          # pts: (x, y, z)
    pts = pts if area([(p[0], p[2]) for p in pts]) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(a) for a in p] for p in pts]; return q
T = TOP
PL = [[(-KX, T, NZ), (-NX, T, NZ), (NX, T, NZ), (KX, T, NZ), (PE, T, -PE), (-PE, T, -PE)],          # terrace, front
      [(KX, T, NZ), (KX, T, PE), (PE, T, PE), (PE, T, -PE)], [(-KX, T, PE), (-KX, T, NZ), (-PE, T, -PE), (-PE, T, PE)],      # terrace, two sides of the notch
      [(-NX, T, NZ), (NX, T, NZ), (NX, WY, LZ), (-1.75, WY, LZ), (-NX, WY, LZ)],                    # stair
      [(-1.75, WY, LZ), (NX, WY, LZ), (NX, WY, H), (-1.75, WY, H)]]                                 # landing
TILE = [(-NX, WY, LZ), (-1.75, WY, LZ), (-1.75, WY, H), (-NX, WY, H)]
de['platforms']['polys'] = [poly(p) for p in PL]; p2['destructs'][0]['platforms']['polys'] = [poly(TILE)]
# EF lines
def inside(pt, pts):
    s = None
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; c = (b[0] - a[0]) * (pt[1] - a[2]) - (b[2] - a[2]) * (pt[0] - a[0])
        if abs(c) < 1e-9: continue
        if s is None: s = c > 0
        elif (c > 0) != s: return False
    return True
ACT = {0: 19, 1: 18, 2: 21, 3: 20}; et = de['eflines'][0]; EF = []
def slot(c, zk, act, rot):          # a kit slot (centre x = c, row at z = zk, facing -z), turned to its face
    S, E2, Dv = (c + 0.25, zk), (c - 0.25, zk), (0.0, -0.38)
    f = {0: lambda p: p, 1: lambda p: (p[1], -p[0]), 2: lambda p: (-p[1], p[0])}[rot]          # 1: face x = -10.8 (outward -x); 2: face x = +10.8
    S, E2, Dv = f(S), f(E2), f(Dv); mid = ((S[0] + E2[0]) / 2, (S[1] + E2[1]) / 2)
    par = next(i for i, p in enumerate(PL[:3]) if inside(mid, p))
    e = copy.deepcopy(et); e['name'] = f'EFline_piece01_destruct01_line{len(EF) + 1:02d}'; e['action'] = act
    e['start'] = [float(S[0]), T, float(S[1])]; e['end'] = [float(E2[0]), T, float(E2[1])]; e['dir'] = [float(Dv[0]), 0.0, float(Dv[1])]; e['parent'] = par; EF.append(e)
half = lambda a, b: [a + k for k in range(int(round(b - a)) + 1)]
for c in half(-9.5, 9.5): slot(c, -9.5, ACT[int(round(c + 7.5)) % 4], 0)
for zk in (-8.5, -7.5):
    for c in half(-7.5, 7.5): slot(c, zk, 3, 0)
for rot, cs, cs2 in ((1, half(-9.5, 8.5), half(-9.5, 6.5)), (2, half(-8.5, 9.5), half(-6.5, 9.5))):
    for c in cs: slot(c, -9.5, ACT[int(round(c + 7.5)) % 4], rot)
    for zk in (-8.5, -7.5):
        for c in cs2: slot(c, zk, 3, rot)
de['eflines'] = EF
old = de['arrow_emitters'][0]; L = json.load(open('/root/w/geo/kit2/citadel_t6_loops.json')); E = []
for i, (x, y, z, n) in enumerate(L):
    e = copy.deepcopy(old); e['name'] = f'piece01_destruct01_arrow_emitter{i + 1:02d}'
    e['m'] = [float(-n[2]), 0.0, float(n[0]), 0.0, float(n[0]), 0.0, float(n[2]), 0.0, 0.0, 1.0, 0.0, 0.0, float(x - 0.1 * n[0]), float(y), float(z - 0.1 * n[2]), 1.0]; E.append(e)
de['arrow_emitters'] = E
def bx(x0, x1, z0, z1, y0, y1): return [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]
def pr(q, y0, y1, q1=None): q1 = q1 or q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
SOL = [bx(-H, H, -H, NZ, FOUND, T), bx(NX, H, NZ, H, FOUND, T), bx(-H, -NX, NZ, H, FOUND, T), bx(-NX, NX, NZ, H, FOUND, WY),
       [[-NX, WY, NZ], [NX, WY, NZ], [NX, WY, LZ], [-NX, WY, LZ], [-NX, T, NZ], [NX, T, NZ], [NX, WY + 0.02, LZ], [-NX, WY + 0.02, LZ]],          # stair wedge
       bx(-E_, E_, -E_, -PE, T, T + 1.0), bx(-E_, -PE, -PE, E_, T, T + 1.0), bx(PE, E_, -PE, E_, T, T + 1.0), bx(-PE, -KX, PE, E_, T, T + 1.0), bx(KX, PE, PE, E_, T, T + 1.0),
       bx(NX, KX, NZ - 0.35, PE, T, T + 0.9), bx(-KX, -NX, NZ - 0.35, PE, T, T + 0.9),
       bx(-H - GO, H + GO, -H - GO, -H, FOUND, 0.0), bx(-H - GO, -H, -H, H, FOUND, 0.0), bx(H, H + GO, -H, H, FOUND, 0.0),
       pr([(-H - GO, -H - GO), (H + GO, -H - GO), (H, -H), (-H, -H)], 0.0, GH, [(-H - 0.05, -H - 0.05), (H + 0.05, -H - 0.05), (H, -H), (-H, -H)]),
       pr([(-H - GO, -H - GO), (-H, -H), (-H, H), (-H - GO, H)], 0.0, GH, [(-H - 0.05, -H - 0.05), (-H, -H), (-H, H), (-H - 0.05, H)]),
       pr([(H, -H), (H + GO, -H - GO), (H + GO, H), (H, H)], 0.0, GH, [(H, -H), (H + 0.05, -H - 0.05), (H + 0.05, H), (H, H)])]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
cc = p2['destructs'][0]['collision']; s2 = TC.outward_sign(cc)
p2['destructs'][0]['collision'] = TC.recode(cc, [t if s2 > 0 else [t[0], t[2], t[1]] for t in TC.box_tris(bx(-NX, -1.75, LZ, H, 11.0, WY))]); TC.attach(p2['destructs'][0])
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]; e = GO + 0.1
new_h = [(H + e, -H - e), (-H - e, -H - e), (-H - e, H), (H + e, H)]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.smoke(de, [(0.0, T, -5.0), (-7.0, T, 6.0), (7.0, T, 6.0), (H, 12.0, 0.0), (-H, 12.0, 0.0), (0.0, 17.0, 6.0)])
BB = [-H - e - 1.0, FOUND, -H - e, H + e, 22.0, E_]
d['bbox'][:] = BB; de['bbox'][:] = BB if len(de['bbox']) == 6 else de['bbox']
b = p2['destructs'][0]['bbox']
if len(b) == 6: b[:] = [-NX, 11.0, LZ, -1.75, WY, H]
d['flag']['m'][12:15] = [0.0, 22.8, -3.0]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
from collections import Counter
print('TECH t6 emitters', len(r1['arrow_emitters']), 'pipes', len(r1['pipes']), 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'stitched', st, 'partial links', pl,
      'collision verts', len(r1['collision']['verts']), 'ef', len(r1['eflines']), dict(Counter((l['action'], l['parent']) for l in r1['eflines'])), 'draft outline area sign', area(old_h) > 0)

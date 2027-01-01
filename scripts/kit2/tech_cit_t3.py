# -*- coding: utf-8 -*-
"""Tech file of the citadel tower t3 rebuilt on 6 Dec (court at the walkway level). Starts from the DRAFT tech of t3 (pieces, names, hard outline,
no-go ring, joints) and replaces what the new model changes:
- platforms: ONE level, 15 m: the landing and the court, without the bays (the decor stair was removed on 6 Dec); the two joint tiles keep their piece;
  the tile towards m4 uses the kit convention (edge 0.1 m under the parapet face: z 4.15 to 6.65) so that it matches the end piece of m4;
- no pipe (the draft had three, from 15 to 19 and 24 m): the court is reached on foot from the two walkways;
- no EF line: the draft had none at 15 m, and its 203 lines were on the 24 m ring, which is decor now;
- one arrow emitter behind every darkened loop of the model (8 loops in the faces, 6 in the brattices since 6 Dec; 20 before), 0.1 m behind the face (0.25 m in front of the back of the 0.35 m recess, as the check of the kit asks);
- collision rebuilt from boxes (mass, landing, three walls, high block); bbox, flag and smoke anchors moved.
usage: python3 tech_cit_t3.py <output folder>"""
import sys, os, copy
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_t3'; O = sys.argv[1]
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
p1, p2, p3 = d['pieces']; de = p1['destructs'][0]; assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02', 'piece03']
# game frame of the tower (x = -X Blender, z = -Y Blender of cit_t3.py)
XE, XW, ZS, ZN, ZL, XL, XLW = 7.55, -10.05, -9.25, 13.25, 4.25, 0.356, -8.65; TW = 4.0; FOUND, WY, TOP, BTOP = -18.0, 15.0, 24.0, 28.5
CX0, CX1, CZ0 = XW + TW, XE - TW, ZS + TW            # court: x -6.05..3.55, z -5.25..4.25
SX = CX1 - 1.1                                       # the stair takes x 2.45..3.55
J2 = (-2.14, XL, ZN - 2.0, ZN); J3 = (XLW, XLW + 2.0, ZL - 0.1, ZL + 2.4)
tpl = copy.deepcopy(de['platforms']['polys'][0])
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def rect(x0, x1, z0, z1):
    pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
de['platforms']['polys'] = [rect(CX0, SX, CZ0, ZL),                       # court
                            rect(J3[1], XL, ZL, J2[2]),                   # landing, in front of the court
                            rect(XLW, J3[1], J3[3], J2[2]),               # landing, west band behind the tile of m4
                            rect(XLW, J2[0], J2[2], ZN)]                  # landing, north band beside the tile of m3b
p2['destructs'][0]['platforms']['polys'] = [rect(*J2)]; p3['destructs'][0]['platforms']['polys'] = [rect(*J3)]
de['pipes'] = []; de['eflines'] = []
# arrow emitters
L = []
for z in (-6.1, 1.1): L.append((XE, 18.25, z, (1, 0, 0))); L.append((XW, 18.25, z, (-1, 0, 0)))
for x in (-7.01, 4.51): L.append((x, 18.25, ZS, (0, 0, -1)))
L += [(XE, 25.95, 8.75, (1, 0, 0)), (3.953, 25.95, ZN, (0, 0, 1))]          # 6 Dec: 14 loops left in the model (see cit_t3.py)
for dz in (-2.067, -2.933): L.append((XE + 1.1, 19.85, dz, (1, 0, 0))); L.append((XW - 1.1, 19.85, dz, (-1, 0, 0)))
for x in (-0.817, -1.683): L.append((x, 19.85, ZS - 1.1, (0, 0, -1)))
old = de['arrow_emitters'][0]
def emit(i, x, y, z, n):
    # rows of the matrix as read on the kit tower and on the draft: row0 = n x up, row1 = n (outward), row2 = up
    r0 = (-n[2], 0.0, n[0]); e = copy.deepcopy(old); e['name'] = f'piece01_destruct01_arrow_emitter{i:02d}'
    e['m'] = [float(r0[0]), 0.0, float(r0[2]), 0.0, float(n[0]), 0.0, float(n[2]), 0.0, 0.0, 1.0, 0.0, 0.0, float(x - 0.1 * n[0]), float(y), float(z - 0.1 * n[2]), 1.0]; return e
chk = [round(v, 3) for v in old['m'][:12]]
de['arrow_emitters'] = [emit(i + 1, *t) for i, t in enumerate(L)]
# collision
def bx(x0, x1, z0, z1, y0, y1): return [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]
SOL = [bx(XW, XE, ZS, ZL, FOUND, WY), bx(XL, XE, ZL, ZN, FOUND, WY), bx(XLW, XL, ZL, ZN, FOUND, WY),
       bx(CX1, XE, ZS, ZL, WY, TOP), bx(XW, XE, ZS, CZ0, WY, TOP), bx(XW, CX0, ZS, ZL, WY, TOP), bx(XL, XE, ZL, ZN, WY, BTOP)]          # 6 Dec: no stair wedge any more
c = de['collision']; s = TC.outward_sign(c); tris = [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)]
de['collision'] = TC.recode(c, tris)
for pc, J in ((p2, J2), (p3, J3)):
    cc = pc['destructs'][0]['collision']; s2 = TC.outward_sign(cc)
    pc['destructs'][0]['collision'] = TC.recode(cc, [t if s2 > 0 else [t[0], t[2], t[1]] for t in TC.box_tris(bx(J[0], J[1], J[2], J[3], 11.0, WY))])
    for v in pc['destructs'][0].get('vfx') or []: v['m'][12], v['m'][13], v['m'][14] = (J[0] + J[1]) / 2, WY, (J[2] + J[3]) / 2
    TC.attach(pc['destructs'][0])
TC.smoke(de, [((XL + XE) / 2, BTOP, (ZL + ZN) / 2), (-1.8, WY, -0.5), (-4.1, WY, 8.7), (-1.2, TOP, -7.25), (XE, 12.0, -2.0)])
BB = [-11.3, FOUND, -10.5, 8.8, 30.0, 13.95]
d['bbox'][:] = BB; de['bbox'][:] = BB if len(de['bbox']) == 6 else de['bbox']
d['flag']['m'][12:15] = [(XL + XE) / 2, 31.3, (ZL + ZN) / 2]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read())
print('TECH t3', 'old emitter rows', chk, 'emitters', len(de['arrow_emitters']), 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'stitched', st, 'partial links', pl,
      'collision verts', len(r['pieces'][0]['destructs'][0]['collision']['verts']), 'pipes', len(r['pieces'][0]['destructs'][0]['pipes']), 'ef', len(r['pieces'][0]['destructs'][0]['eflines']))

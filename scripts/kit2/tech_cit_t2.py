# -*- coding: utf-8 -*-
"""Tech file of the citadel tower t2 rebuilt on 6 Dec. Starts from the DRAFT tech of t2 (pieces, names, joint tile of m3a) and replaces what the new model changes:
- platform: one level, 15 m: the floor of the OBLIQUE tunnel (5 m wide, 14.1 degrees, see cit_t2.py; z -8.6..9.15) around the joint tile; the court at 25 m and the wall
  tops are decor (author, 6 Dec): no platform there;
- 9 teleport passages (author, 6 Dec): 3 per ground door of the court face, built like those of the kit towers (8 points: 1 m outside the hard
  outline, 1 m inside, end of the corridor, 3 hidden points 0.28 m above the exit level, 2 exit points 0.5 m apart along the EAST wall of the passage,
  0.5 m in front of it). The draft had three passages from 15 to 25 and 30 m: removed;
- no EF line (the draft had none at 15 m; its 197 lines were on the 30 m ring);
- one arrow emitter behind every darkened loop of the model (list written by cit_t2.py), 0.1 m behind the face;
- collision rebuilt from boxes; hard outline and no-go ring of the draft, widened by the battered base on the outer faces; bbox, flag, smoke anchors.
usage: python3 tech_cit_t2.py <output folder>"""
import sys, os, copy, json, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit_fort_logic as KL
K = 'jerusalem_citadel_fort_t2'; O = sys.argv[1]; WY = 15.0
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
p1, p2 = d['pieces']; de = p1['destructs'][0]; assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02']
XE, XW, ZS, ZN = 11.6, -15.76, -8.95, 9.5; FOUND, CF_, TOP = -18.0, 25.0, 30.0
HW, MN, MS = 2.5, 5.7, 10.35; TH = math.atan2(MS - MN, ZN - ZS); CT, ST = math.cos(TH), math.sin(TH); HWX = HW / CT      # tunnel of cit_t2.py (Blender X = -x, Y = -z)
def gc(z): return -(MN + (-z + ZN) / (ZN - ZS) * (MS - MN))          # axis of the tunnel (game x) at game z
def gw(z): return gc(z) - HWX                                          # its west wall
def ge(z): return gc(z) + HWX                                          # its east wall
def east(u, v):          # point of the frame ME of cit_t2.py (u = distance to the axis towards the east wall, v along the wall) -> game (x, z)
    lx, ly = -u, -v; X = -gc(0.0) + lx * CT + ly * ST; Y = -lx * ST + ly * CT; return -X, -Y
J = (-10.3, -7.8, -8.6, -6.6); PZ0, PZ1 = -8.6, 9.15; BAYS = (5.6, 0.0, -5.6)          # game z of the three doors (Blender Y -5.6, 0, 5.6)
tpl = copy.deepcopy(de['platforms']['polys'][0])
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def rect(x0, x1, z0, z1):
    pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
def poly(pts):
    pts = pts if area(pts) * SGN > 0 else pts[::-1]; q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
assert gw(PZ0) < J[0] and ge(PZ0) > J[1], (gw(PZ0), ge(PZ0))
de['platforms']['polys'] = [poly([(gw(J[3]), J[3]), (J[0], J[3]), (J[1], J[3]), (ge(J[3]), J[3]), (ge(PZ1), PZ1), (gw(PZ1), PZ1)]),
                            poly([(gw(PZ0), PZ0), (J[0], PZ0), (J[0], J[3]), (gw(J[3]), J[3])]), poly([(J[1], PZ0), (ge(PZ0), PZ0), (ge(J[3]), J[3]), (J[1], J[3])])]
p2['destructs'][0]['platforms']['polys'] = [rect(*J)]
de['eflines'] = []
# teleport passages
def huit(p):
    P0, P1, PA, PB = [list(v) for v in p[:4]]; dx, dz = P1[0] - P0[0], P1[2] - P0[2]; n = math.hypot(dx, dz) or 1.0
    P2 = [P1[0] + dx / n * 1.9, P1[1], P1[2] + dz / n * 1.9]; yh = PA[1] + 0.28
    P3 = [P2[0], yh, P2[2]]; P4 = [(P2[0] + PA[0]) / 2, yh, (P2[2] + PA[2]) / 2]
    ex, ez = PA[0] - P4[0], PA[2] - P4[2]; m = math.hypot(ex, ez) or 1.0; P5 = [PA[0] - ex / m * min(1.5, 0.6 * m), yh, PA[2] - ez / m * min(1.5, 0.6 * m)]
    return [P0, P1, P2, P3, P4, P5, PA, PB]
XH = XW - 0.35; pipes = []
for zc in BAYS:
    for k, off in enumerate((-1.05, 0.0, 1.05)):
        ze = zc + off; va = zc + 1.25 - k * 1.0; ea, eb = east(HW - 0.5, va), east(HW - 0.5, va - 0.5)      # exit pairs as on the kit towers: 0.15, 1.15, 2.15 m from the edge of the 2.8 m exit, 0.5 m in front of the east wall
        V8 = huit([[XH - 1.0, 0.0, ze], [XH + 1.0, 0.5, ze], [ea[0], WY, ea[1]], [eb[0], WY, eb[1]]])
        c4, c5 = east(HW + 2.0, va - 0.25), east(HW + 0.9, va - 0.25); V8[4] = [c4[0], V8[4][1], c4[1]]; V8[5] = [c5[0], V8[5][1], c5[1]]      # the two last hidden points behind the east wall, in the stair cage: the men come out through the exit
        pipes.append({'name': f'piece01_destruct01_pipe_wall_door{len(pipes) + 1:02d}', 'verts': V8, 'type': 30})
de['pipes'] = pipes
# arrow emitters
old = de['arrow_emitters'][0]; L = json.load(open('/root/w/geo/kit2/citadel_t2_loops.json')); E = []
for i, (x, y, z, n) in enumerate(L):
    e = copy.deepcopy(old); e['name'] = f'piece01_destruct01_arrow_emitter{i + 1:02d}'
    e['m'] = [float(-n[2]), 0.0, float(n[0]), 0.0, float(n[0]), 0.0, float(n[2]), 0.0, 0.0, 1.0, 0.0, 0.0, float(x - 0.1 * n[0]), float(y), float(z - 0.1 * n[2]), 1.0]; E.append(e)
de['arrow_emitters'] = E
# collision
def bx(x0, x1, z0, z1, y0, y1): return [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]
def wedge(a, b, y0, y1): (ax, az), (bx_, bz), (cx, cz), (dx, dz) = a; (ex, ez), (fx, fz), (gx, gz), (hx, hz) = b; return [[ax, y0, az], [bx_, y0, bz], [cx, y0, cz], [dx, y0, dz], [ex, y1, ez], [fx, y1, fz], [gx, y1, gz], [hx, y1, hz]]
GO, GH = 0.6, 2.5; XGN, XGS = 1.05, -5.99
def ob(f0, f1, y0, y1): q = [(f0(ZS), ZS), (f1(ZS), ZS), (f1(ZN), ZN), (f0(ZN), ZN)]; return wedge(q, q, y0, y1)      # block between two lines x = f(z)
SOL = [bx(XW, XE, ZS, ZN, FOUND, WY), ob(lambda z: XW, gw, WY, CF_), ob(ge, lambda z: XE, WY, CF_),
       ob(gw, ge, 20.96, CF_), ob(gw, lambda z: gw(z) + 0.8, 19.6, 20.96), ob(lambda z: ge(z) - 0.8, ge, 19.6, 20.96),      # vault of the passage, in steps
       bx(7.25, XE, ZS, ZN, CF_, TOP), bx(XW, XE, 5.15, ZN, CF_, TOP), bx(XW, XE, ZS, -4.6, CF_, TOP), bx(XW, XW + 0.6, -4.6, 5.15, CF_, CF_ + 1.0),
       bx(XE, XE + GO, ZS - GO, ZN + GO, FOUND, 0.0), bx(XGN, XE, ZN, ZN + GO, FOUND, 0.0), bx(XGS, XE, ZS - GO, ZS, FOUND, 0.0),
       wedge([(XE, ZS), (XE + GO, ZS - GO), (XE + GO, ZN + GO), (XE, ZN)], [(XE, ZS), (XE + 0.05, ZS - 0.05), (XE + 0.05, ZN + 0.05), (XE, ZN)], 0.0, GH),
       wedge([(XGN, ZN), (XE, ZN), (XE + GO, ZN + GO), (XGN, ZN + GO)], [(XGN, ZN), (XE, ZN), (XE + 0.05, ZN + 0.05), (XGN, ZN + 0.05)], 0.0, GH),
       wedge([(XGS, ZS - GO), (XE + GO, ZS - GO), (XE, ZS), (XGS, ZS)], [(XGS, ZS - 0.05), (XE + 0.05, ZS - 0.05), (XE, ZS), (XGS, ZS)], 0.0, GH)]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
cc = p2['destructs'][0]['collision']; s2 = TC.outward_sign(cc)
p2['destructs'][0]['collision'] = TC.recode(cc, [t if s2 > 0 else [t[0], t[2], t[1]] for t in TC.box_tris(bx(J[0], J[1], J[2], J[3], 11.0, WY))]); TC.attach(p2['destructs'][0])
# hard outline and no-go ring: the draft outline, the three outer sides pushed out by the battered base (2.0 m + the 0.1 m margin)
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(round(v[0], 2), round(v[2], 2)) for v in hl['verts']]
i0 = old_h.index((1.05, 9.15)); i1 = old_h.index((-3.8, -8.6)); assert i1 > i0, old_h
new_h = old_h[:i0 + 1] + [(XGN, ZN + GO + 0.1), (XE + GO + 0.1, ZN + GO + 0.1), (XE + GO + 0.1, ZS - GO - 0.1), (XGS, ZS - GO - 0.1)] + old_h[i1:]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.smoke(de, [(9.4, TOP, 0.0), (-4.0, CF_, 0.3), (gc(0.0), WY, 0.0), (XE, 14.0, 2.0), (-2.0, TOP, 7.3)])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs) - 1.0, FOUND, min(zs), max(xs), 31.5, max(zs)]
d['bbox'][:] = BB; de['bbox'][:] = BB if len(de['bbox']) == 6 else de['bbox']
d['flag']['m'][12:15] = [9.4, 32.8, 0.0]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
print('TECH t2 hard outline', len(old_h), '->', len(new_h), 'points | emitters', len(r1['arrow_emitters']), 'pipes', len(r1['pipes']), 'points per pipe', sorted({len(q['verts']) for q in r1['pipes']}),
      'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'stitched', st, 'partial links', pl, 'collision verts', len(r1['collision']['verts']), 'ef', len(r1['eflines']))
print('first pipe', [[round(v, 2) for v in p] for p in r1['pipes'][0]['verts']])

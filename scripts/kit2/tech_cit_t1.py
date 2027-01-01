# -*- coding: utf-8 -*-
"""Tech file of the citadel tower t1 rebuilt on 6 Dec. Starts from the DRAFT tech of t1 (pieces, names, templates) and replaces every coordinate: the tower is now in
its own frame (x along the long side, towards the outside; see cit_t1.py), no longer in the draft frame.
- platforms: one level, 15 m: the floor of the oblique tunnel (5 m wide), with the two joint tiles (piece02 south, piece03 north); the terrace at 30 m is decor;
- 3 teleport passages (author, 6 Dec): the ground door of the court face north of m12 -> the exit in the west wall of the tunnel; built like those of the kit towers (8 points);
- no EF line (the draft had none);
- one arrow emitter behind every darkened loop of the model (list written by cit_t1.py), 0.1 m behind the face;
- collision from prisms (body, two masses beside the tunnel, slab over it, battered base); hard outline and no-go ring redrawn in the new frame from the draft outline
  (flush where m1, m10b and m12 abut, 0.35 m in front of the free court faces, base + 0.1 m on the outer faces); bbox, flag, smoke anchors.
usage: python3 tech_cit_t1.py <output folder>"""
import sys, os, copy, json, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit_fort_logic as KL
K = 'jerusalem_citadel_fort_t1'; O = sys.argv[1]; WY = 15.0
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
p1, p2, p3 = d['pieces']; de = p1['destructs'][0]; assert [p['name'] for p in d['pieces']] == ['piece01', 'piece02', 'piece03']
XE, XW, ZS, ZN = 16.9, -18.9, -15.75, 15.75; FOUND, TOP = -18.0, 30.0; GO, GH = 1.0, 15.0      # 18 Dec: east face 2 m closer (cit_t1.py)
MS, MN = -12.8, -4.73                                 # game x of the centres of the south and north mouths
TH = math.atan2(MN - MS, ZN - ZS); CT, ST = math.cos(TH), math.sin(TH); HW = 2.5; MW = HW / CT; SH = 2.0 * ST / CT
def tun(xl, yl):                                      # tunnel frame of cit_t1.py (local X towards the court, local Y towards the south) -> game (x, z)
    return (-((-MS - MN) / 2 + xl * CT + yl * ST), -(-xl * ST + yl * CT))
DOOR_Z, EXIT = 12.9, -6.0                             # ground door: game z of its axis (Blender Y -12.9); exit: position along the tunnel axis (tunnel frame)
tpl = copy.deepcopy(de['platforms']['polys'][0])
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts):
    pts = pts if area(pts) * SGN > 0 else pts[::-1]
    q = copy.deepcopy(tpl); q['verts'] = [[float(x), WY, float(z)] for x, z in pts]; return q
sw, se, ne, nw = (MS - MW, ZS), (MS + MW, ZS), (MN + MW, ZN), (MN - MW, ZN)
T2 = [(se[0] - 2.5, ZS), se, (se[0] + SH, ZS + 2.0), (se[0] - 2.5 + SH, ZS + 2.0)]          # joint tile of the south mouth (piece02), against its east jamb
T3 = [(ne[0] - 2.5, ZN), ne, (ne[0] - SH, ZN - 2.0), (ne[0] - 2.5 - SH, ZN - 2.0)]          # joint tile of the north mouth (piece03)
de['platforms']['polys'] = [poly([sw, T2[0], T2[3], (sw[0] + SH, ZS + 2.0)]),
                            poly([(sw[0] + SH, ZS + 2.0), T2[3], T2[2], T3[2], T3[3], (nw[0] - SH, ZN - 2.0)]),
                            poly([(nw[0] - SH, ZN - 2.0), T3[3], T3[0], nw])]
p2['destructs'][0]['platforms']['polys'] = [poly(T2)]; p3['destructs'][0]['platforms']['polys'] = [poly(T3)]
de['eflines'] = []
def huit(p):
    P0, P1, PA, PB = [list(v) for v in p[:4]]; dx, dz = P1[0] - P0[0], P1[2] - P0[2]; n = math.hypot(dx, dz) or 1.0
    P2 = [P1[0] + dx / n * 1.9, P1[1], P1[2] + dz / n * 1.9]; yh = PA[1] + 0.28
    P3 = [P2[0], yh, P2[2]]; P4 = [(P2[0] + PA[0]) / 2, yh, (P2[2] + PA[2]) / 2]
    ex, ez = PA[0] - P4[0], PA[2] - P4[2]; m = math.hypot(ex, ez) or 1.0; P5 = [PA[0] - ex / m * min(1.5, 0.6 * m), yh, PA[2] - ez / m * min(1.5, 0.6 * m)]
    return [P0, P1, P2, P3, P4, P5, PA, PB]
XH = XW - 0.35; pipes = []
for k, off in enumerate((-1.05, 0.0, 1.05)):
    ze = DOOR_Z + off; ya = EXIT - 1.4 + 0.15 + k * 1.0; A = tun(HW - 0.5, ya); B = tun(HW - 0.5, ya + 0.5)
    pipes.append({'name': f'piece01_destruct01_pipe_wall_door{k + 1:02d}', 'verts': huit([[XH - 1.0, 0.0, ze], [XH + 1.0, 0.5, ze], [A[0], WY, A[1]], [B[0], WY, B[1]]]), 'type': 30})
de['pipes'] = pipes
old = de['arrow_emitters'][0]; L = json.load(open('/root/w/geo/kit2/citadel_t1_loops.json')); E = []
for i, (x, y, z, n) in enumerate(L):
    e = copy.deepcopy(old); e['name'] = f'piece01_destruct01_arrow_emitter{i + 1:02d}'
    e['m'] = [float(-n[2]), 0.0, float(n[0]), 0.0, float(n[0]), 0.0, float(n[2]), 0.0, 0.0, 1.0, 0.0, 0.0, float(x - 0.1 * n[0]), float(y), float(z - 0.1 * n[2]), 1.0]; E.append(e)
de['arrow_emitters'] = E
def pr(q, y0, y1, q1=None): q1 = q1 or q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
XGS, XGN = -8.28, -0.36                                # the base starts where m1 (south face) and m10b (north face) end
SOL = [pr([(XW, ZS), (XE, ZS), (XE, ZN), (XW, ZN)], FOUND, WY),
       pr([(XW, ZS), sw, nw, (XW, ZN)], WY, TOP), pr([se, (XE, ZS), (XE, ZN), ne], WY, TOP), pr([sw, se, ne, nw], 20.96, TOP),
       pr([(XE, ZS - GO), (XE + GO, ZS - GO), (XE + GO, ZN + GO), (XE, ZN + GO)], FOUND, GH - 5.0), pr([(XGN, ZN), (XE, ZN), (XE, ZN + GO), (XGN, ZN + GO)], FOUND, GH - 5.0), pr([(XGS, ZS - GO), (XE, ZS - GO), (XE, ZS), (XGS, ZS)], FOUND, GH - 5.0),
       pr([(XE, ZS), (XE + GO, ZS - GO), (XE + GO, ZN + GO), (XE, ZN)], GH - 5.0, GH, [(XE, ZS), (XE + 0.05, ZS - 0.05), (XE + 0.05, ZN + 0.05), (XE, ZN)]),
       pr([(XGN, ZN), (XE, ZN), (XE + GO, ZN + GO), (XGN, ZN + GO)], GH - 5.0, GH, [(XGN, ZN), (XE, ZN), (XE + 0.05, ZN + 0.05), (XGN, ZN + 0.05)]),
       pr([(XGS, ZS - GO), (XE + GO, ZS - GO), (XE, ZS), (XGS, ZS)], GH - 5.0, GH, [(XGS, ZS - 0.05), (XE + 0.05, ZS - 0.05), (XE, ZS), (XGS, ZS)])]
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
for pc, T in ((p2, T2), (p3, T3)):
    cc = pc['destructs'][0]['collision']; s2 = TC.outward_sign(cc)
    pc['destructs'][0]['collision'] = TC.recode(cc, [t if s2 > 0 else [t[0], t[2], t[1]] for t in TC.box_tris(pr(T, 11.0, WY))]); TC.attach(pc['destructs'][0])
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]; e = GO + 0.1
new_h = [(XE + e, ZS - e), (XGS, ZS - e), (XGS, ZS), (XW, ZS), (XW, 3.4), (XW - 0.35, 3.4), (XW - 0.35, ZN + 0.35), (-10.53, ZN + 0.35), (-10.53, ZN), (2.01, ZN), (2.01, ZN + e), (XE + e, ZN + e)]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.smoke(de, [(8.0, TOP, 0.0), (-8.0, TOP, 6.0), (XE, 14.0, 3.0), (0.0, TOP, -9.0), (-8.8, WY, 0.0)])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs) - 1.0, FOUND, min(zs), max(xs), 31.5, max(zs)]
d['bbox'][:] = BB; de['bbox'][:] = BB if len(de['bbox']) == 6 else de['bbox']
for pc, T in ((p2, T2), (p3, T3)):
    b = pc['destructs'][0]['bbox']
    if len(b) == 6: b[:] = [min(p[0] for p in T), 11.0, min(p[1] for p in T), max(p[0] for p in T), WY, max(p[1] for p in T)]
d['flag']['m'][12:15] = [10.0, 32.8, 0.0]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
print('TECH t1 hard outline', len(old_h), '->', len(new_h), 'points | emitters', len(r1['arrow_emitters']), 'pipes', len(r1['pipes']), 'points per pipe', sorted({len(q['verts']) for q in r1['pipes']}),
      'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'stitched', st, 'partial links', pl, 'collision verts', len(r1['collision']['verts']), 'ef', len(r1['eflines']))
print('first pipe', [[round(v, 2) for v in p] for p in r1['pipes'][0]['verts']])
print('other keys with content:', {k: len(v) for k, v in de.items() if hasattr(v, '__len__') and not isinstance(v, (str, bytes, dict)) and len(v) and k not in ('lines', 'pipes', 'nogo', 'bbox', 'arrow_emitters', 'eflines')})

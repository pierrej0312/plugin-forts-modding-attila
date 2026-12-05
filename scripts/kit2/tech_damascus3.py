# -*- coding: utf-8 -*-
"""TEST tech file of jerusalem_fort_gate_damascus, version 3 (nothing is installed; the kit tech file is not modified).
Same generator as version 2 (kit_fort_logic), plus what the author asked on 5 Dec 2026:
- firing steps: a sloped platform (x -7.4..7.4, from y 15.0 at z 6.6 to y 20.3 at z 0.6) and a top platform behind the crenels of the central
  block (y 20.3, z -2.0..0.6, both sides of the turret), with two firing rows there; the walkway keeps a 2.6 m landing in front of each
  tunnel mouth and a 2.4 m strip behind the steps;
- one arrow emitter per modelled slit (27);
- pipes with 8 waypoints like vanilla; no EF line in the tunnels (pipe exits) nor on the landings that face the blank wall;
- piece02 with its two states (closed, broken) taken from the kit tech file;
- collision under the steps (three stepped boxes), of the turret, the two bartizans and the parapet of the central block.
Not tested in game. usage: python tech_damascus3.py"""
import sys, os, json, math, collections, copy
sys.path.insert(0, '/root/w'); import cs2rw, kit_fort_logic as KL
from kit_fort_logic import ring, WY
W = '/root/w/geo/kit2'; key = 'jerusalem_fort_gate_damascus'; B = dict(KL.DAMASCUS)
TRX = 2.3; GX, ZF, ZT, YT = 7.4, 6.6, 0.6, 20.3                      # steps: half-width, foot (z), top (z), top height
def eight(p):
    """8-waypoint pipe as read on vanilla eastern_fort_tower_c_straight_with_extension (same function as the towers)"""
    P0, P1, PA, PB = [list(v) for v in p[:4]]; dx, dz = P1[0] - P0[0], P1[2] - P0[2]; n = math.hypot(dx, dz) or 1.0
    P2 = [P1[0] + dx / n * 1.9, P1[1], P1[2] + dz / n * 1.9]; yh = PA[1] + 0.28
    P3 = [P2[0], yh, P2[2]]; P4 = [(P2[0] + PA[0]) / 2, yh, (P2[2] + PA[2]) / 2]
    ex, ez = PA[0] - P4[0], PA[2] - P4[2]; m = math.hypot(ex, ez) or 1.0; P5 = [PA[0] - ex / m * min(1.5, 0.6 * m), yh, PA[2] - ez / m * min(1.5, 0.6 * m)]
    return [P0, P1, P2, P3, P4, P5, PA, PB]
ENT = (-3.6, -2.55, -1.5, 1.5, 2.55, 3.6); SOR = ((-4.05, -3.55), (-3.05, -2.55), (-2.05, -1.55), (1.55, 2.05), (2.55, 3.05), (3.55, 4.05))
B['rings'] = [ring((-30, 3), (-28, 3), (-28, 9), (-30, 9)), ring((28, 3), (30, 3), (30, 9), (28, 9)),
              ring((-28, 2), (-10, 2), (-10, 7), (-28, 7)), ring((10, 2), (28, 2), (28, 7), (10, 7)),
              ring((-10, ZT), (-GX, ZT), (-GX, ZF), (-10, ZF), (-10, 2)), ring((GX, ZT), (10, ZT), (10, 2), (10, ZF), (GX, ZF)),          # landings in front of the tunnel mouths
              ring((-10, ZF), (-GX, ZF), (GX, ZF), (10, ZF), (10, 7), (10, 9), (-10, 9), (-10, 7))]                                         # strip behind the steps
DL, DR = KL.DL, KL.DR
B['hard'] = [('outline01_hard', ring((-30, -2.0), (-28.6, -2.0), (-28.6, -15.5), DL['hard'][0], DL['hard'][1], (-4.5, -3.0), (-4.5, 12.15), (-5.6, 12.15), (-5.6, 10.5), (-9.4, 10.5), (-9.4, 14.4), (-28.6, 14.4), (-28.6, 10.5), (-30, 10.5))),
             ('outline02_hard', ring((4.5, -3.0), DR['hard'][1], DR['hard'][0], (28.6, -15.5), (28.6, -2.0), (30, -2.0), (30, 10.5), (28.6, 10.5), (28.6, 14.4), (9.4, 14.4), (9.4, 10.5), (5.6, 10.5), (5.6, 12.15), (4.5, 12.15)))]
sys.path.insert(0, W); import tech_common as TC
PASS = TC.drop_steps(4.5, 8.5)
coll = TC.end_boxes(-30, -28) + TC.end_boxes(28, 30) + [
        (-10, -4.5, -2.5, 9.3, 0.0, WY), (4.5, 10, -2.5, 9.3, 0.0, WY), (-4.5, 4.5, -1.9, 2.35, 8.5, WY), (-10, 10, -2.5, 0.6, WY, YT),      # mass above the leaves (review v7: through hole y 8.5..13.8)
        (-5.6, -4.5, 9.3, 12.15, 0.0, 14.6), (4.5, 5.6, 9.3, 12.15, 0.0, 14.6), (-6.2, -4.5, -2.5, -1.9, 0.0, WY), (4.5, 6.2, -2.5, -1.9, 0.0, WY)]
coll += TC.arch_boxes(4.5, PASS, 2.35, 9.3, WY) + TC.arch_boxes(4.5, PASS, 9.3, 12.15, 14.6) + TC.arch_boxes(6.2, TC.drop_steps(6.2, 8.5), -2.5, -1.9, WY)      # passage vault, city portal, front recess arch
coll += [(-GX, GX, ZT + 1.5 * i, ZT + 1.5 * (i + 1), WY, WY + (YT - WY) * (1 - (i + 1) / 4)) for i in range(3)]                           # under the steps (kept below the sloped platform)
coll += [(-TRX, TRX, -2.76, 0.5, YT, YT + 2.4), (-5.35, -3.85, -3.9, -2.5, 16.2, 19.1), (3.85, 5.35, -3.9, -2.5, 16.2, 19.1), (-10, 10, -2.7, -2.1, YT, YT + 1.4)]      # turret, two bartizans, parapet of the central block
for s in (-1, 1):
    T = [(s * 28, 13.8), (s * 28, -15), (s * 15, -15), (s * 10, -2.5), (s * 10, 13.8)]; D_ = DL if s < 0 else DR
    coll += [('poly', D_['talus'], 0.0, 2.5), ('poly', T, 0.0, WY), ('poly', KL.clip_half(T, 0, 1, -2.0), WY, 23.3), ('poly', KL.clip_half(T, 0, -1, 7.0), WY, 23.3),
             (min(s * 10, s * 28), max(s * 10, s * 28), 2.0, 7.0, 21.0, 23.3), ('poly', D_['mach'][0], 16.4, 18.6), ('poly', D_['mach'][1], 16.4, 18.6)]
B['coll'] = coll
B['pipes'] = [eight([[s * 19 + xe, 0.0, 15.4], [s * 19 + xe, 0.5, 13.4],      # 1 m outside and 1 m inside the hard outline (z 14.4), like vanilla
                      [s * 19 + xa, WY, 6.5], [s * 19 + xb, WY, 6.5]]) for s in (-1, 1) for xe, (xa, xb) in zip(ENT, SOR)]
# ---- arrow emitters: one per modelled slit (positions from the constants of gate_damascus2.py, game frame)
u = (5.0 / math.hypot(5, 12.5), 12.5 / math.hypot(5, 12.5)); LFL = math.hypot(5, 12.5); RG = (10.4, 16.4); YB = 17.55
em = [(0.0, YB, -3.4, 0, -1), (-4.6, YB, -3.85, 0, -1), (4.6, YB, -3.85, 0, -1)] + [(s * 8.4, h, -2.5, 0, -1) for s in (-1, 1) for h in RG]     # brattice, 2 bartizans, 2 pairs of the central block
for s in (-1, 1):
    fm = (s * (15 - u[0] * LFL / 2), -15 + u[1] * LFL / 2); nf = (-s * u[1], -u[0])          # middle of the canted flank, shooting toward the gate axis
    for h in RG: em += [(s * 21.5, h, -15.0, 0, -1), (fm[0], h, fm[1], nf[0], nf[1]), (s * 28, h, -8.5, s, 0)]
    em += [(s * 16.67, YB, -16.6, 0, -1), (s * (15 - u[0] * 2.27) + nf[0] * 1.6, YB, -15 + u[1] * 2.27 + nf[1] * 1.6, nf[0], nf[1])]            # two slits of the corner brattices
    em += [(s * 12.5, 19.5, 13.8, 0, 1), (s * 25.5, 19.5, 13.8, 0, 1)]                                                                       # city side
B['emitters'] = em; B['zmax'] = 14.4
B['efl_keep'] = lambda a, s_, t_, d_: not ((10 <= abs((s_[0] + t_[0]) / 2) <= 28 and 2 <= s_[2] <= 7 and 2 <= t_[2] <= 7) or (abs((s_[0] + t_[0]) / 2) < 10 and max(s_[2], t_[2]) < ZF))
KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
d['pieces'] = [p for p in d['pieces'] if p['name'] not in ('piece05', 'piece02')]      # no piece05 (oil box) on this gate, as in the kit tech
kit = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read())
p2 = copy.deepcopy(next(p for p in kit['pieces'] if p['name'] == 'piece02')); d['pieces'].append(p2)
de = d['pieces'][0]['destructs'][0]; polys = de['platforms']['polys']
def plat(vs): return {'normal': KL.poly_normal(vs), 'verts': [[float(c) for c in v] for v in vs], 'flags': [0, 0, 0]}
i_slope = len(polys); polys.append(dict(plat([[-GX, WY, ZF], [-GX, YT, ZT], [GX, YT, ZT], [GX, WY, ZF]]), flags=[0, 1, 0]))      # flags of the vanilla stair platforms (0,1,0), read on stairs_30m and on our wall stairs
tops = {}
for s in (-1, 1):
    x0, x1 = sorted((s * TRX, s * 10.0)); xs = s * GX
    tops[s] = len(polys); polys.append(plat([[x0, YT, -2.0], [x0, YT, ZT]] + ([[xs, YT, ZT]] if s > 0 else []) + [[x1, YT, ZT], [x1, YT, -2.0]] if s > 0 else [[x0, YT, -2.0], [x0, YT, ZT], [xs, YT, ZT], [x1, YT, ZT], [x1, YT, -2.0]]))
# orientation: same winding as the generated walkway platforms (normal up)
def turn(vs): return sum((vs[(i + 1) % len(vs)][0] - vs[i][0]) * (vs[(i + 1) % len(vs)][2] + vs[i][2]) for i in range(len(vs)))
sign = turn(polys[0]['verts'])
for i in (i_slope, tops[-1], tops[1]):
    if polys[i]['normal'][1] < 0: raise SystemExit('platform normal down')
    if turn(polys[i]['verts']) * sign < 0: polys[i]['verts'].reverse()
# two firing rows on the top platforms: the standing rows of the straight wall tile (parapet at z 0.5, rows at z 1.5 and 2.5) moved 2.5 m forward and 5.3 m up
src = [e for e in KL.ST['pieces'][0]['destructs'][0]['eflines'] if e['action'] != 0 and min(abs(e['start'][2] - q) for q in (1.5, 2.5)) < 0.01 and e['dir'][2] < 0]
n0 = len(de['eflines']); added = 0
for e in src:
    for s in (-1, 1):
        a, b = e['start'], e['end']; x0, x1 = sorted((s * TRX, s * 10.0))
        if not (x0 + 0.1 <= min(a[0], b[0]) and max(a[0], b[0]) <= x1 - 0.1): continue
        q = copy.deepcopy(e); q['action'] = e['action'] if round(abs((a[0] + b[0]) / 2), 1) in (5.5, 6.5) else 3;      # v9 review N8: the four slots at |x| 5.5 and 6.5 face a real lip and keep their low-wall action
        q['start'] = [a[0], YT, a[2] - 2.5]; q['end'] = [b[0], YT, b[2] - 2.5]; q['parent'] = tops[s]; added += 1
        q['name'] = 'EFline_piece01_destruct01_top%02d' % added; de['eflines'].append(q)
# smoke anchors and torches like the towers (review v7: none on this gate); joint pieces: anchor moved from x +-10 to x +-30
TC.smoke(de, [(-19, 23.3, -4.0), (19, 23.3, -4.0), (-19, 23.3, 6.0), (19, 23.3, 6.0), (0.0, 20.3, -1.0), (-19, 1.2, 12.0), (19, 1.2, 12.0), (0.0, 14.4, 5.0)])      # v9 review N10: last anchor was in the open air of the passage; now in the mass above the vault (crown 13.82)
dn = 'piece01_destruct01'
de['file_refs'] = [TC.torch(dn, s * 19.0, 0.69, 13.85, 0, 1, 310 + i) for i, s in enumerate((-1, 1))] + [TC.torch(dn, s * 9.95, 14.85, 1.3, -s, 0, 312 + i) for i, s in enumerate((-1, 1))] + [TC.torch(dn, s * 5.05, 0.69, 12.2, 0, 1, 314 + i) for i, s in enumerate((-1, 1))]
moved_anchors = TC.cap_vfx(d, 30.0); stitched = TC.stitch(d)
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
o = f'{W}/jeu_test_gate_damascus/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
rep = dict(smoke=len(de['vfx']), faces_attached=sum(len(a) for a in de['vfx_att']), torches=len(de['file_refs']), joint_anchors_moved=moved_anchors, platform_vertices_added=stitched, partial_platform_links=TC.partial_links(d), pieces={p['name']: [x['name'] for x in p['destructs']] for p in d['pieces']}, bbox=[round(v, 2) for v in d['bbox']], platforms=len(polys), sloped_platform=i_slope, top_platforms=[tops[-1], tops[1]],
           slope_deg=round(math.degrees(math.atan2(YT - WY, ZF - ZT)), 1), pipes=len(de['pipes']), pipe_points=sorted({len(p['verts']) for p in de['pipes']}), arrow_emitters=len(de['arrow_emitters']),
           ef_lines=dict(collections.Counter(e['action'] for e in de['eflines'])), ef_lines_top=added, ef_lines_without_platform=sum(e['parent'] is None for e in de['eflines']),
           ef_lines_in_tunnels=sum(1 for e in de['eflines'] if 10 <= abs(e['start'][0]) <= 28 and 2 <= e['start'][2] <= 7 and abs(e['start'][1] - WY) < 0.1 and 2 <= e['end'][2] <= 7), collision_tris=len(de['collision']['faces']),
           source_rows=sorted({(e['action'], round(e['start'][2], 2)) for e in KL.ST['pieces'][0]['destructs'][0]['eflines']}))
json.dump(rep, open(f'{o}/tech_report.json', 'w'), indent=1); print('TECH_DAMASCUS', rep)

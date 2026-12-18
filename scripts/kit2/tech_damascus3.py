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
HM = float(os.environ.get('DAMAS_HALF', '28.0')); HE = HM - 2.0          # 18 Dec (author, doc 32): the gate stops at the faces of its towers (x +-28); the end tiles piece03/04 are the last 2 m of the tunnels (26..28)
B['half'] = HM; B['ground_ad'] = [(-HM, 1.75), (HM, 1.75)]; B['caps'] = {'piece04': (-HM, -HE, 'piece02'), 'piece03': (HE, HM, 'piece03')}
B['rings'] = [ring((-HM, 2), (-HE, 2), (-HE, 7), (-HM, 7)), ring((HE, 2), (HM, 2), (HM, 7), (HE, 7)),
              ring((-HE, 2), (-10, 2), (-10, 7), (-HE, 7)), ring((10, 2), (HE, 2), (HE, 7), (10, 7)),
              ring((-10, ZT), (10, ZT), (10, 2), (10, 7), (10, 9), (-10, 9), (-10, 7), (-10, 2))]      # 6 Dec (author): flat court between the two tunnels, no firing steps, top of the central block not reachable
DL, DR = KL.DL, KL.DR
B['hard'] = [('outline01_hard', ring((-28.6, -2.0), (-28.6, -15.5), DL['hard'][0], DL['hard'][1], (-4.5, -3.0), (-4.5, 10.5), (-9.4, 10.5), (-9.4, 14.4), (-28.6, 14.4), (-28.6, 10.5))),
             ('outline02_hard', ring((4.5, -3.0), DR['hard'][1], DR['hard'][0], (28.6, -15.5), (28.6, -2.0), (28.6, 10.5), (28.6, 14.4), (9.4, 14.4), (9.4, 10.5), (4.5, 10.5)))]
sys.path.insert(0, W); import tech_common as TC
PASS = TC.drop_steps(4.5, 8.5)
coll = TC.end_boxes(-HM, -HE) + TC.end_boxes(HE, HM) + [
        (-10, -4.5, -2.5, 9.3, 0.0, WY), (4.5, 10, -2.5, 9.3, 0.0, WY), (-4.5, 4.5, -1.9, 2.35, 8.5, WY), (-10, 10, -2.5, 0.6, WY, YT),      # mass above the leaves (review v7: through hole y 8.5..13.8)
        (-6.2, -4.5, -2.5, -1.9, 0.0, WY), (4.5, 6.2, -2.5, -1.9, 0.0, WY)]
coll += TC.arch_boxes(4.5, PASS, 2.35, 9.3, WY) + TC.arch_boxes(6.2, TC.drop_steps(6.2, 8.5), -2.5, -1.9, WY)      # passage vault, city portal, front recess arch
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
B['efl_keep'] = lambda a, s_, t_, d_: not ((10 <= abs((s_[0] + t_[0]) / 2) <= 28 and 2 <= s_[2] <= 7 and 2 <= t_[2] <= 7) or (abs((s_[0] + t_[0]) / 2) < 10 and max(s_[2], t_[2]) < 5.0))      # court: no standing line facing the blind wall of the central block (as on the gatehouse)
KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
d['pieces'] = [p for p in d['pieces'] if p['name'] not in ('piece05', 'piece02')]      # no piece05 (oil box) on this gate, as in the kit tech
kit = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read())
p2 = copy.deepcopy(next(p for p in kit['pieces'] if p['name'] == 'piece02')); d['pieces'].append(p2)
de = d['pieces'][0]['destructs'][0]; polys = de['platforms']['polys']
polys = de['platforms']['polys']
# smoke anchors and torches like the towers (review v7: none on this gate); joint pieces: anchor moved from x +-10 to x +-30
TC.smoke(de, [(-19, 23.3, -4.0), (19, 23.3, -4.0), (-19, 23.3, 6.0), (19, 23.3, 6.0), (0.0, 20.3, -1.0), (-19, 1.2, 12.0), (19, 1.2, 12.0), (0.0, 14.4, 5.0)])      # v9 review N10: last anchor was in the open air of the passage; now in the mass above the vault (crown 13.82)
dn = 'piece01_destruct01'
de['file_refs'] = [TC.torch(dn, s * 19.0, 0.69, 13.85, 0, 1, 310 + i) for i, s in enumerate((-1, 1))] + [TC.torch(dn, s * 9.95, 14.85, 1.3, -s, 0, 312 + i) for i, s in enumerate((-1, 1))] + [TC.torch(dn, s * 5.6, 0.69, 9.35, 0, 1, 314 + i) for i, s in enumerate((-1, 1))]
moved_anchors = TC.cap_vfx(d, HM); stitched = TC.stitch(d)
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
o = f'{W}/jeu_test_gate_damascus/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
rep = dict(smoke=len(de['vfx']), faces_attached=sum(len(a) for a in de['vfx_att']), torches=len(de['file_refs']), joint_anchors_moved=moved_anchors, platform_vertices_added=stitched, partial_platform_links=TC.partial_links(d), pieces={p['name']: [x['name'] for x in p['destructs']] for p in d['pieces']}, bbox=[round(v, 2) for v in d['bbox']], platforms=len(polys), pipes=len(de['pipes']), pipe_points=sorted({len(p['verts']) for p in de['pipes']}), arrow_emitters=len(de['arrow_emitters']),
           ef_lines=dict(collections.Counter(e['action'] for e in de['eflines'])), ef_lines_without_platform=sum(e['parent'] is None for e in de['eflines']),
           ef_lines_in_tunnels=sum(1 for e in de['eflines'] if 10 <= abs(e['start'][0]) <= 28 and 2 <= e['start'][2] <= 7 and abs(e['start'][1] - WY) < 0.1 and 2 <= e['end'][2] <= 7), collision_tris=len(de['collision']['faces']),
           source_rows=sorted({(e['action'], round(e['start'][2], 2)) for e in KL.ST['pieces'][0]['destructs'][0]['eflines']}))
json.dump(rep, open(f'{o}/tech_report.json', 'w'), indent=1); print('TECH_DAMASCUS', rep)

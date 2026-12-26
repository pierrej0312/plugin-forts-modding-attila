# -*- coding: utf-8 -*-
"""TEST tech file of jerusalem_fort_gatehouse, version 3 (nothing is installed; the kit tech file is not modified).
Generator: kit_fort_logic (GATEHOUSE), plus what the author asked on 5 Dec 2026:
- one logical passage on each side of the gate: 3 pipes per pier, from the ground door on the city side (pier axis |x| 8.2) up to the exit in
  the walkway tunnel, 8 waypoints like vanilla;
- one arrow emitter per modelled slit, read from gh2_info.json written by the model generator (brattices, front niches, lancets);
- no EF line inside the tunnel (pipe exits);
- piece02 with its two states (closed, broken) taken from the kit tech file.
Not tested in game. usage: python tech_gatehouse3.py"""
import sys, os, json, math, collections, copy
sys.path.insert(0, '/root/w'); import cs2rw, kit_fort_logic as KL
from kit_fort_logic import WY
W = '/root/w/geo/kit2'; key = 'jerusalem_fort_gatehouse'; B = dict(KL.GATEHOUSE); YC = -4.6; XM = 8.2; BZ = KL.GH_BZ
def eight(p):
    """8-waypoint pipe as read on vanilla eastern_fort_tower_c_straight_with_extension (same function as the towers)"""
    P0, P1, PA, PB = [list(v) for v in p[:4]]; dx, dz = P1[0] - P0[0], P1[2] - P0[2]; n = math.hypot(dx, dz) or 1.0
    P2 = [P1[0] + dx / n * 1.9, P1[1], P1[2] + dz / n * 1.9]; yh = PA[1] + 0.28
    P3 = [P2[0], yh, P2[2]]; P4 = [(P2[0] + PA[0]) / 2, yh, (P2[2] + PA[2]) / 2]
    ex, ez = PA[0] - P4[0], PA[2] - P4[2]; m = math.hypot(ex, ez) or 1.0; P5 = [PA[0] - ex / m * min(1.5, 0.6 * m), yh, PA[2] - ez / m * min(1.5, 0.6 * m)]
    return [P0, P1, P2, P3, P4, P5, PA, PB]
B['pipes'] = [eight([[s * XM + e, 0.0, BZ + 1.6], [s * XM + e, 0.5, BZ - 0.4],      # 1 m outside and 1 m inside the hard outline (z 15.8), like vanilla
                      [s * XM + e - 0.25, WY, 6.5], [s * XM + e + 0.25, WY, 6.5]]) for s in (-1, 1) for e in (-1.0, 0.0, 1.0)]
em = []
for kind, xs, yo, z0, z1, my in json.load(open('/root/w/geo/gh2/gh2_info.json'))['slits']:
    Y = 2 * YC - yo if my else yo                                  # Blender Y of the face; game: x = -X, z = -Y
    em.append((-xs, (z0 + z1) / 2, -Y, 0, 1 if my else -1))
em = [(x, y, (KL.GH_FZ + 0.6) if (o == -1 and y < 8.0 and z > KL.GH_FZ + 0.6) else z, 0, o) for x, y, z, _, o in em]      # v9 review N12: two niche emitters were 0.85 m behind the collision face (vanilla: 0 to 0.6)
B['emitters'] = sorted(em, key=lambda e: (e[4], e[1], e[0]))
B['efl_keep'] = lambda a, s_, t_, d_: abs((s_[0] + t_[0]) / 2) > 11.0
sys.path.insert(0, W); import tech_common as TC
FZ = KL.GH_FZ; P2 = TC.pointed_steps(4.5, 8.5); P1 = TC.pointed_steps(5.4, 8.0); PV = TC.drop_steps(4.5, 8.5)
def tower(x0, x1, y_low): return [(x0, x1, FZ, 2.0, y_low, 23.0), (x0, x1, 2.0, 7.0, y_low, WY), (x0, x1, 2.0, 7.0, 21.0, 23.0), (x0, x1, 7.0, BZ, y_low, 23.0)]
HG = 10.0; EG = HG - 2.0          # 18 Dec (author, doc 32): tower alone, module of 20 m (was 40: wings 11..18, ends 18..20); the ends piece03/04 are the last 2 m of the walkway tunnel
ring = KL.ring
B['half'] = HG; B['ground_ad'] = [(-HG, 1.75), (HG, 1.75)]; B['caps'] = {'piece04': (-HG, -EG, 'piece02'), 'piece03': (EG, HG, 'piece03')}
B['rings'] = [ring((-HG, 2.0), (-EG, 2.0), (-EG, 7.0), (-HG, 7.0)), ring((-EG, 2.0), (EG, 2.0), (EG, 7.0), (-EG, 7.0)), ring((EG, 2.0), (HG, 2.0), (HG, 7.0), (EG, 7.0))]
B['hard'] = [('outline01_hard', ring((-11.6, KL.GH_FZ - 0.6), (-4.5, KL.GH_FZ - 0.6), (-4.5, KL.GH_BZ + 0.6), (-11.6, KL.GH_BZ + 0.6))),
             ('outline02_hard', ring((4.5, KL.GH_FZ - 0.6), (11.6, KL.GH_FZ - 0.6), (11.6, KL.GH_BZ + 0.6), (4.5, KL.GH_BZ + 0.6)))]
coll = (TC.end_boxes(-HG, -EG) + TC.end_boxes(EG, HG)
        + [(-11.6, -4.5, FZ - 0.6, BZ + 0.6, 0.0, 2.5), (4.5, 11.6, FZ - 0.6, BZ + 0.6, 0.0, 2.5)] + tower(-11.0, -4.5, 2.5) + tower(4.5, 11.0, 2.5)
        # above the gate (review v7: the arch was closed by collision from 8.5 m): outer pointed arches of both faces, lintel mass, passage vault; walkway tunnel left free
        + [(-4.5, 4.5, FZ, 2.0, 17.4, 23.0), (-4.5, 4.5, 7.0, BZ, 17.4, 23.0), (-4.5, 4.5, 2.0, 7.0, 21.0, 23.0), (-4.5, 4.5, -0.1, 0.2, 8.5, WY), (-4.5, 4.5, 9.0, 9.3, 8.5, WY)]      # v9 review N4: the model has two thin walls above the leaves (z -0.1..0.2 and 9.0..9.3); the front one was 2.15 m too deep and the rear one had no collision
        + TC.arch_boxes(4.5, P2, FZ + 1.15, -0.1, 17.4) + TC.arch_boxes(4.5, P2, 9.3, BZ - 1.15, 17.4) + TC.arch_boxes(5.4, P1, FZ, FZ + 1.15, 17.4) + TC.arch_boxes(5.4, P1, BZ - 1.15, BZ, 17.4)
        + TC.arch_boxes(4.5, PV, 2.35, 7.0, WY) + TC.arch_boxes(4.5, PV, 7.0, 9.3, 17.4) + [(-4.5, 4.5, -0.1, 2.0, WY, 17.4), (-4.5, 4.5, 7.0, 9.3, 14.9, 17.4)]
        # roof slab, crown parapet up to the merlons (y 24..25.4), six brattices (review v7: top stopped at 23 m, brattices uncovered)
        + [(-11.35, 11.35, FZ - 0.35, BZ + 0.35, 23.0, 24.0), (-11.35, 11.35, FZ - 0.35, FZ + 0.25, 24.0, 25.4), (-11.35, 11.35, BZ - 0.25, BZ + 0.35, 24.0, 25.4), (-11.35, -10.75, FZ + 0.25, BZ - 0.25, 24.0, 25.4), (10.75, 11.35, FZ + 0.25, BZ - 0.25, 24.0, 25.4)]
        + [(x - w / 2, x + w / 2, z0, z1, y0, y1) for (x, w, y0, y1, pr) in ((-8.2, 2.0, 17.6, 20.4, 1.0), (8.2, 2.0, 17.6, 20.4, 1.0), (0.0, 3.4, 18.6, 21.2, 1.3)) for (z0, z1) in ((FZ - pr, FZ), (BZ, BZ + pr))])
B['coll'] = coll
KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
kit = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read())
names = [p['name'] for p in d['pieces']]
d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece02'] + [copy.deepcopy(next(p for p in kit['pieces'] if p['name'] == 'piece02'))]
if 'piece05' not in [p['name'] for p in kit['pieces']]: d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece05']       # same piece list as the kit tech
de = d['pieces'][0]['destructs'][0]
TC.smoke(de, [(0.0, 25.0, 4.6), (-7.0, 18.0, -6.0), (7.0, 18.0, -6.0), (-12.0, 12.8, 4.0), (12.0, 12.8, 4.0), (5.9, 1.2, BZ - 0.3), (0.0, 14.5, 4.6)])      # v9 review N10: two anchors were in the open air of the passage
dn = 'piece01_destruct01'
de['file_refs'] = [TC.torch(dn, s * 5.9, 0.69, BZ + 0.05, 0, 1, 320 + i) for i, s in enumerate((-1, 1))] + [TC.torch(dn, s * 11.05, 14.85, 1.3, s, 0, 322 + i) for i, s in enumerate((-1, 1))]
moved_anchors = TC.cap_vfx(d, HG); stitched = TC.stitch(d)
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
o = f'{W}/jeu_test_gatehouse/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
rep = dict(smoke=len(de['vfx']), faces_attached=sum(len(a) for a in de['vfx_att']), torches=len(de['file_refs']), joint_anchors_moved=moved_anchors, platform_vertices_added=stitched, partial_platform_links=TC.partial_links(d), pieces={p['name']: [x['name'] for x in p['destructs']] for p in d['pieces']}, kit_pieces=[p['name'] for p in kit['pieces']], platforms=len(de['platforms']['polys']), pipes=len(de['pipes']),
           pipe_points=sorted({len(p['verts']) for p in de['pipes']}), arrow_emitters=len(de['arrow_emitters']), emitters_by_side=dict(collections.Counter('city' if e[4] > 0 else 'front' for e in em)),
           ef_lines=dict(collections.Counter(e['action'] for e in de['eflines'])), ef_lines_without_platform=sum(e['parent'] is None for e in de['eflines']),
           ef_lines_in_tunnel=sum(1 for e in de['eflines'] if abs((e['start'][0] + e['end'][0]) / 2) < 11.0), collision_tris=len(de['collision']['faces']))
json.dump(rep, open(f'{o}/tech_report.json', 'w'), indent=1); print('TECH_GATEHOUSE', rep)

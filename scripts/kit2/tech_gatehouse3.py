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
B['pipes'] = [eight([[s * XM + e, 0.0, BZ + 1.1], [s * XM + e, 0.5, BZ + 0.6], [s * XM + e - 0.25, WY, 6.5], [s * XM + e + 0.25, WY, 6.5]]) for s in (-1, 1) for e in (-1.0, 0.0, 1.0)]
em = []
for kind, xs, yo, z0, z1, my in json.load(open('/root/w/geo/gh2/gh2_info.json'))['slits']:
    Y = 2 * YC - yo if my else yo                                  # Blender Y of the face; game: x = -X, z = -Y
    em.append((-xs, (z0 + z1) / 2, -Y, 0, 1 if my else -1))
B['emitters'] = sorted(em, key=lambda e: (e[4], e[1], e[0]))
B['efl_keep'] = lambda a, s_, t_, d_: abs((s_[0] + t_[0]) / 2) > 11.0
KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
kit = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read())
names = [p['name'] for p in d['pieces']]
d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece02'] + [copy.deepcopy(next(p for p in kit['pieces'] if p['name'] == 'piece02'))]
if 'piece05' not in [p['name'] for p in kit['pieces']]: d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece05']       # same piece list as the kit tech
de = d['pieces'][0]['destructs'][0]
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
o = f'{W}/jeu_test_gatehouse/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
rep = dict(pieces={p['name']: [x['name'] for x in p['destructs']] for p in d['pieces']}, kit_pieces=[p['name'] for p in kit['pieces']], platforms=len(de['platforms']['polys']), pipes=len(de['pipes']),
           pipe_points=sorted({len(p['verts']) for p in de['pipes']}), arrow_emitters=len(de['arrow_emitters']), emitters_by_side=dict(collections.Counter('city' if e[4] > 0 else 'front' for e in em)),
           ef_lines=dict(collections.Counter(e['action'] for e in de['eflines'])), ef_lines_without_platform=sum(e['parent'] is None for e in de['eflines']),
           ef_lines_in_tunnel=sum(1 for e in de['eflines'] if abs((e['start'][0] + e['end'][0]) / 2) < 11.0), collision_tris=len(de['collision']['faces']))
json.dump(rep, open(f'{o}/tech_report.json', 'w'), indent=1); print('TECH_GATEHOUSE', rep)

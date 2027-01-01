# -*- coding: utf-8 -*-
"""21 Dec 2026 (author's choice, option 2): on the two walls with a teleport door (straight_stairs_door, straight_stairs_door_toit) the court stair and its landing
leave the hard outline, so that units walk up the stair to the door of the landing.
Measured: the 6 type-30 pipes of these walls enter at y 7.5 on the landing, INSIDE the hard outline (a hole in the walkable ground), on ground platforms [0,1,0].
Vanilla: 92 of 92 fort teleport entries are at y 0 and outside the hard outline; in game the units never used these two doors.
What changes (states 1 and 2 of piece01, hard outline type 5 and no-go ring): the rectangle of the stair (x -7.2..9.7, z 9.6..13.3) is taken out; a strip 0.3 m wide stays
along the guard wall (z 13.3..13.6) and 0.25 m at the end of the landing (x 9.7..9.95), as the two side strips of vanilla stairs_30m. The stair is open at its foot (x -7.2).
Nothing else changes: platforms, pipes, EF lines, collision. NOT tested in game: no vanilla teleport entry stands above the ground.
usage: python3 tech_porte_escalier_hors_contour.py <tech in> <tech out>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~'))
import cs2rw
OLD = [(10.0, -2.0), (10.0, 9.6), (9.95, 9.6), (9.95, 13.6), (-7.2, 13.6), (-7.2, 9.6), (-10.0, 9.6), (-10.0, -2.0)]
NEW = [(10.0, -2.0), (10.0, 9.6), (9.95, 9.6), (9.95, 13.6), (-7.2, 13.6), (-7.2, 13.3), (9.7, 13.3), (9.7, 9.6), (-10.0, 9.6), (-10.0, -2.0)]
def same(a, b): return len(a) == len(b) and all(abs(p[0] - q[0]) < 0.011 and abs(p[1] - q[1]) < 0.011 for p, q in zip(a, b))
d = cs2rw.read(open(sys.argv[1], 'rb').read()); n = 0
for pc in d['pieces']:
    for de in pc['destructs']:
        for l in de['lines']:
            if l['type'] == 5 and same([(v[0], v[2]) for v in l['verts']], OLD):
                y = l['verts'][0][1]; l['verts'] = [[float(x), float(y), float(z)] for x, z in NEW]; n += 1
        for i, ring in enumerate(de['nogo']):
            if same([p for p, _ in ring], OLD): de['nogo'][i] = [([float(x), float(z)], 2) for x, z in NEW]; n += 1
assert n == 4, n
open(sys.argv[2], 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(sys.argv[2], 'rb').read())
def inside(p, poly):
    x, z = p; c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
for s in (0, 1):
    de = r['pieces'][0]['destructs'][s]; ring = [(v[0], v[2]) for v in next(l for l in de['lines'] if l['type'] == 5)['verts']]
    ent = [inside((q['verts'][0][0], q['verts'][0][2]), ring) for q in de['pipes']]
    gp = [q for q in de['platforms']['polys'] if q['flags'][1] == 1 and max(v[2] for v in q['verts']) > 9.0]
    ctr = [inside((sum(v[0] for v in q['verts']) / len(q['verts']), sum(v[2] for v in q['verts']) / len(q['verts'])), ring) for q in gp]
    print('state', s + 1, 'outline corners', len(ring), '| teleport entries inside the outline', sum(ent), 'of', len(ent), '| stair platforms with their centre inside the outline', sum(ctr), 'of', len(ctr), '| nogo', len(de['nogo'][0]))
    assert not any(ent) and not any(ctr)

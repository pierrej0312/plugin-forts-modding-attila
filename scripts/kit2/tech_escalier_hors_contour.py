# -*- coding: utf-8 -*-
"""22 Dec 2026: the two walls with a walked stair (straight_stairs_stone, straight_stairs_wood). Same defect as the door walls (doc 45): the two flights, the landing
and the top landing are ground platforms [0,1,0] INSIDE the hard outline, i.e. in a hole of the walkable ground.
New hard outline and no-go ring (states 1 and 2 of piece01), one polygon:
- the stair leaves the outline: flight 1 (x -7.2..5.7, z 13.67..17.67), landing (x 5.7..9.7, z 9..17.67), flight 2 and top landing (x -9.5..5.7, z 9..13.3);
- strips stay where a drop must not be crossed: outer guard wall (z 17.67..17.97), end of the landing (x 9.7..9.95), between the two flights (z 13.3..13.67),
  west end of the top landing (x -9.8..-9.5);
- the edge where the top landing meets the walkway, (-9.5, 9.0) -> (-5.5, 9.0), is now an edge of the outline between two consecutive corners: the walkway platform
  already has that edge, so the ground can link to it (rule 2 of doc 44; ground height taken from the ground platform, rule 6, inferred).
Platforms, EF lines and collision unchanged. NOT tested in game.
usage: python3 tech_escalier_hors_contour.py <tech in> <tech out>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~'))
import cs2rw
OLD = [(10.0, -2.0), (10.0, 10.5), (9.95, 10.5), (9.95, 17.97), (-7.2, 17.97), (-7.2, 13.67), (-9.5, 13.67), (-9.5, 10.5), (-10.0, 10.5), (-10.0, -2.0)]
NEW = [(10.0, -2.0), (10.0, 10.5), (9.95, 10.5), (9.95, 17.97), (-7.2, 17.97), (-7.2, 17.67), (9.7, 17.67), (9.7, 9.0), (-5.5, 9.0), (-9.5, 9.0), (-9.5, 13.3), (5.7, 13.3), (5.7, 13.67),
       (-9.8, 13.67), (-9.8, 10.5), (-10.0, 10.5), (-10.0, -2.0)]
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
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
for s in (0, 1):
    de = r['pieces'][0]['destructs'][s]; ring = [(v[0], v[2]) for v in next(l for l in de['lines'] if l['type'] == 5)['verts']]; m = len(ring)
    gp = [q for q in de['platforms']['polys'] if q['flags'][1] == 1 and max(v[2] for v in q['verts']) > 8.9]
    # every stair platform: sample points inside it, none may fall inside the outline
    bad = 0; tot = 0
    for q in gp:
        xs = [v[0] for v in q['verts']]; zs = [v[2] for v in q['verts']]; pq = [(v[0], v[2]) for v in q['verts']]
        for i in range(21):
            for j in range(21):
                p = (min(xs) + (max(xs) - min(xs)) * (i + 0.5) / 21, min(zs) + (max(zs) - min(zs)) * (j + 0.5) / 21)
                if inside(p, pq): tot += 1; bad += inside(p, ring)
    link = 0
    for q in de['platforms']['polys']:
        if q['flags'][1] == 1: continue
        v = q['verts']; k = len(v)
        for i in range(k):
            a, b = v[i], v[(i + 1) % k]
            for u in range(m):
                c0, c1 = ring[u], ring[(u + 1) % m]
                if (math.hypot(c0[0] - a[0], c0[1] - a[2]) <= 0.0141 and math.hypot(c1[0] - b[0], c1[1] - b[2]) <= 0.0141) or (math.hypot(c0[0] - b[0], c0[1] - b[2]) <= 0.0141 and math.hypot(c1[0] - a[0], c1[1] - a[2]) <= 0.0141):
                    link += 1; print('     walkway edge on two consecutive outline corners:', [round(t, 2) for t in a], [round(t, 2) for t in b])
    print('state', s + 1, 'outline corners', m, 'area %.1f (was %.1f)' % (abs(area(ring)), abs(area(OLD))), '| stair platforms', len(gp), 'sample points inside the outline', bad, 'of', tot, '| walkway edges that can link to the ground', link)
    assert bad == 0 and link == 1

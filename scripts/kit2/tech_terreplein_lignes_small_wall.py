# -*- coding: utf-8 -*-
"""22 Dec 2026. Terre-plein walls (straight and external corner): placement lines rebuilt on the recipe measured in the game's
eastern_fort_small_wall_straight (the only vanilla wall whose walk is made of ground platforms, flags [0,1,0]):
per metre one 'HighWall' line (action 1, 0.505 m, facing out) 1.4 m behind the walk's outer edge, and two 'Overflow' lines (action 3) 1 m
and 2 m further in. The 15 m wall's set (LowWall 0, crenels 18-21) is removed: no vanilla file pairs it with ground platforms.
A line is kept only if both ends lie on a platform of its own piece level; its height comes from that platform's plane, its parent is
that platform's index. Docking lines (db list): moved to the wall's outer face (z 0 / x -20), 0.5 m from the walk as on eastern_fort_straight.
usage: python3 tech_terreplein_lignes_small_wall.py <tech in> <tech out> <straight|corner>
NOT TESTED IN GAME."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cs2rw
SRC, DST, KIND = sys.argv[1:4]
t = cs2rw.read(open(SRC, 'rb').read())
def inside(x, z, vs):
    c = False; n = len(vs)
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        if (a[2] > z) != (b[2] > z) and x < (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]) + a[0]: c = not c
    return c
def plane_y(p, x, z):
    n = p['normal']; v = p['verts'][0]
    return v[1] - (n[0] * (x - v[0]) + n[2] * (z - v[2])) / n[1]
def find(polys, x, z):
    for i, p in enumerate(polys):
        if inside(x, z, p['verts']): return i
    return None
def flat15(p): return abs(p['normal'][1] - 1) < 1e-4 and abs(p['verts'][0][1] - 15.0) < 0.01
H = 0.2525
def arm_points(arm, c, depth):
    """centre of a line at c metres along the arm, depth metres in from the outer face; returns (x, z), along vector, dir"""
    if arm == 'A': return (c, depth), (-1.0, 0.0), [0.0, 0.0, -1.0]          # outer face z = 0, lines run towards -x (vanilla)
    return (-20.0 + depth, c), (0.0, 1.0), [-1.0, 0.0, 0.0]                   # corner's second arm: outer face x = -20
def edge(polys, arm, c):
    d = 0.5
    while d < 9.0:
        (x, z), _, _ = arm_points(arm, c, d + 0.01)
        if any(flat15(p) and inside(x, z, p['verts']) for p in polys): return d
        d += 0.1
    return None
if KIND == 'straight': ARMS = [('A', [i + 0.5 for i in range(-10, 10)])]
else: ARMS = [('A', [i + 0.5 for i in range(-20, 0)]), ('B', [i + 0.5 for i in range(0, 20)])]
total = {}
for p in t['pieces']:
    for d in p['destructs']:
        polys = d['platforms']['polys']; old = len(d['eflines']); new = []
        if polys and not d['name'].endswith('destruct03') and not (p['name'] != 'piece01' and d['name'].endswith('destruct02')):
            for arm, cs in ARMS:
                for c in cs:
                    e = 0.5 if d['name'].endswith('destruct01') else edge(polys, arm, c)
                    if e is None: continue
                    for action, off in ((1, 1.4), (3, 2.4), (3, 3.4)):
                        (x, z), al, dr = arm_points(arm, c, e + off)
                        if KIND == 'corner' and ((arm == 'A' and z > x + 20.0) or (arm == 'B' and z <= x + 20.0)): continue   # mitre: each arm keeps its side
                        s = (x - al[0] * H, z - al[1] * H); en = (x + al[0] * H, z + al[1] * H)
                        i = find(polys, x, z)
                        if i is None or find(polys, *s) is None or find(polys, *en) is None: continue
                        new.append(dict(action=action, start=[s[0], plane_y(polys[i], *s), s[1]], end=[en[0], plane_y(polys[i], *en), en[1]],
                                        dir=[dr[0] * 0.381, 0.0, dr[2] * 0.381], parent=i))
        for k, e in enumerate(new): e['name'] = 'EFline_%s_line%02d' % (d['name'], k + 1)
        d['eflines'] = new; total[d['name']] = (old, len(new), sum(1 for e in new if e['action'] == 1))
open(DST, 'wb').write(cs2rw.write(t))
for k, v in total.items(): print('%s : %d lignes -> %d (dont %d HighWall)' % ((k,) + v))

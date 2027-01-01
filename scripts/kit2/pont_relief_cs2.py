# -*- coding: utf-8 -*-
"""22 Dec 2026. Raw CS2 carrying the height-map mesh of the kit's flat bridge, for BOB (the vanilla bridge_stone_1 recipe: battlefield_buildings.height_map_mesh = 1,
BOB stamps the mesh into the map's final heights; docs/formats/tile_compile.md of the WCE reverse engineering).
Template: the kit's global_ground_10x10.CS2 (version 1.15); its three meshes (lod01, collision3d, height_map_mesh01) get the walked surface:
deck x +-8.1, z +-14.73 and the two approach ramps down 1.25 m over 2.5 m, all 0.05 m under the model's deck (14.55) so that the terrain does not fight the deck's faces.
usage: python3 pont_relief_cs2.py <template.CS2> <out.cs2>      NOT TESTED WITH BOB WHEN WRITTEN."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cas2py
SRC, DST = sys.argv[1:3]
raw = open(SRC, 'rb').read(); d = cas2py.parse(raw)
assert cas2py.build(d) == raw, 'round trip'
HW, HL, D, AD, AL, E = (float(sys.argv[5]) if len(sys.argv) > 5 else 8.1), (float(sys.argv[3]) if len(sys.argv) > 3 else 14.73), 14.55, 1.25, 2.5, 0.05          # 3rd argument: half length of the deck (7.365 for the half modules)
RISE = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0          # 4th argument: rise of the deck from the low foot (z = -HL) to the high foot (z = +HL); the CS2 frame is the logic file's (checked on ruin_floor_1: 39 of 39 collision corners equal)
yL, yH = D - E, D - E + RISE
Q = [[(HW, yH, HL), (HW, yL, -HL), (-HW, yL, -HL), (-HW, yH, HL)],
     [(HW, yH - AD, HL + AL), (HW, yH, HL), (-HW, yH, HL), (-HW, yH - AD, HL + AL)],
     [(HW, yL, -HL), (HW, yL - AD, -HL - AL), (-HW, yL - AD, -HL - AL), (-HW, yL, -HL)]]
def nrm(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; l = sum(x * x for x in n) ** 0.5
    return [x / l for x in n]
V = []
for q in Q:
    for tri in ((q[0], q[1], q[2]), (q[2], q[3], q[0])):
        n = nrm(*tri); assert n[1] > 0.8, n
        for p in tri: V.append((list(p), n, [1.0, 1.0, 1.0, 0.0], [[(p[0] + HW) / (2 * HW), (p[2] + HL + AL) / (2 * (HL + AL)), 0.0]]))
box = [min(v[0][0] for v in V), min(v[0][1] for v in V), min(v[0][2] for v in V), max(v[0][0] for v in V), max(v[0][1] for v in V), max(v[0][2] for v in V)]
for c in d['chunks']:
    if c['kind'] == 7:
        m = c['mesh']; m['verts'] = V; m['groups'] = [([[i, i + 1, i + 2] for i in range(0, len(V), 3)], m['groups'][0][1])]
        if m['prop']: m['prop']['boxes'] = [box]
out = cas2py.build(d); open(DST, 'wb').write(out)
chk = cas2py.parse(out)
for c in chk['chunks']:
    if c['kind'] == 7: print(c['mesh']['name'], dict(c['mesh']['meta']['strings'])['class_rigidINFO'], len(c['mesh']['verts']), 'sommets, relu jusqu au bout:', c['ok'])
print('boite', [round(x, 2) for x in box])

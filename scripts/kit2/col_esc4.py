# -*- coding: utf-8 -*-
"""27 Dec 2026. Bridging column on the LANDING side of a kit stair wall with the stone stair (the _left column, placed at wall x = +10, local z = -wall z):
its stump keeps a piece of the landing (15 m high, wall z 9.3 .. 14.8) that the column tech of the kit (hard outline to wall z 10.5) left walkable.
State 1: the hard outline and the no-go polygon go on to local z -14.8 over the first 2 m, one solid added to the collision, fire lists rebuilt. usage: python3 col_esc4.py <column tech>"""
import sys, struct, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2'); import cs2rw, tech_common as TC
F = sys.argv[1]; d = cs2rw.read(open(F, 'rb').read()); de = d['pieces'][0]['destructs'][0]
hl = next(l for l in de['lines'] if l['type'] == 5); old = [(round(v[0], 3), round(v[2], 3)) for v in hl['verts']]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
zs = [z for x, z in old]; assert min(zs) < -10 and max(zs) > 1.5, old          # the left column: local z from -10.5 to 2
i0 = min(range(len(old)), key=lambda i: old[i][1]); a = old[i0]; nb = [old[(i0 - 1) % len(old)], old[(i0 + 1) % len(old)]]; b = max(nb, key=lambda p: p[0])          # the corner at local z -10.5 and its neighbour at x 4
assert abs(a[0]) < 0.01 and b[0] > 3.9, (a, b); zc = a[1] + (b[1] - a[1]) * 2.0 / (b[0] - a[0])
ext = [(2.0, zc), (2.0, -14.8), (0.0, -14.8)]; rest = [old[(i0 + k) % len(old)] for k in range(1, len(old))]
new = (ext[::-1] + rest) if rest[0] == b else (rest + ext)
new = [(float(x), float(z)) for x, z in new]
if area(new) * area(old) < 0: new = new[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new]]
box = [[x, y, z] for y in (-2.0, 15.0) for x, z in ((0.0, -14.8), (2.0, -14.8), (2.0, -9.3), (0.0, -9.3))]
n0 = len(de['collision']['faces']); TC.add_solids(de, [box]); col = de['collision']; V = col['verts']
for key in ('vfx', 'vfx2'):
    ems = de.get(key) or []
    if not ems: de[key + '_att'] = []; continue
    Ls = [[] for _ in ems]
    for i, fc in enumerate(col['faces']):
        a, b, c = struct.unpack_from('<3I', fc, 5); cx = [(V[a][j] + V[b][j] + V[c][j]) / 3 for j in range(3)]
        Ls[min(range(len(ems)), key=lambda e: sum((ems[e]['m'][12 + j] - cx[j]) ** 2 for j in range(3)))].append(i)
    de[key + '_att'] = Ls
if len(de['bbox']) == 6: de['bbox'][2] = min(de['bbox'][2], -14.8)
d['bbox'][2] = min(d['bbox'][2], -14.8)
open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); nf = len(r['pieces'][0]['destructs'][0]['collision']['faces'])
bad = sum(1 for k in ('vfx_att', 'vfx2_att') for l in (r['pieces'][0]['destructs'][0].get(k) or []) for x in l if x >= nf); assert bad == 0
print('COL_ESC4', F.split('/')[-1], json.dumps(dict(old=old, new=new, collision=(n0, nf), fire_outside=bad)))

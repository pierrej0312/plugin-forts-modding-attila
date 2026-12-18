# -*- coding: utf-8 -*-
"""Destroyed state of a citadel wall whose rubble forms a scree ramp up to the platform behind it (cfg key 'rampe', see destr2.py: ramp_h).
Run AFTER tech_cit_mur.py on the same lot. Only piece01 / destruct03 is changed:
- platforms: the kit polygons of the low mound are replaced by ONE planar convex polygon lying on the scree (same flags as the kit rubble polygons),
  from below the ground (the kit rubble polygons also dip under y = 0) to the top edge (z_top, y_top - 0.15) = edge of the platform of the block behind;
  half width = 0.5 m off the stumps of the two bridging columns (4.2 m wide at the ground, 0.9 m at the top);
- collision: one wedge under that plane (0.25 m below it), replacing the kit low mound;
- bounding boxes raised.
usage: KIT=<citadel wall kit> python3 tech_cit_rampe.py <lot folder>"""
import sys, os, copy, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, kit2_cfg as CF, tech_common as TC
LOT = sys.argv[1]; KEY = CF.KEY; HL = CF.CFG['half']; RP = CF.CFG['rampe']
F = f'{LOT}/{KEY}/{KEY}_tech.cs2.parsed'; d = cs2rw.read(open(F, 'rb').read())
zt, yt, tg = RP['z_top'], RP['y_top'] - 0.15, math.tan(math.radians(RP['deg']))
YB = -0.5                                             # the polygon goes 0.5 m under the ground
def z_at(y): return zt - (yt - y) / tg
def hw(y): return (HL - 4.2 - 0.5) + max(0.0, y) / yt * (4.2 - 0.9)      # 0.5 m inside the stump of each column
pc = next(p for p in d['pieces'] if p['name'] == 'piece01'); ds = pc['destructs'][2]; assert ds['name'].endswith('destruct03')
old = ds['platforms']['polys']; tpl = copy.deepcopy(old[0]); assert all(q['flags'] == tpl['flags'] for q in old), 'kit rubble polygons do not share one flag set'
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
pts = [(-hw(0), YB, z_at(YB)), (hw(0), YB, z_at(YB)), (hw(0), 0.0, z_at(0.0)), (hw(yt), yt, zt), (-hw(yt), yt, zt), (-hw(0), 0.0, z_at(0.0))]
if area([(p[0], p[2]) for p in pts]) * SGN < 0: pts = pts[::-1]
q = copy.deepcopy(tpl); q['verts'] = [[float(c) for c in p] for p in pts]; nl = math.hypot(tg, 1.0); q['normal'] = [0.0, 1.0 / nl, -tg / nl]
ds['platforms']['polys'] = [q]; assert not ds.get('eflines'), 'EF lines on the destroyed state: their parent index must be redone'
# ---- collision: wedge 0.25 m under the plane, down to 3 m under the ground
DY = 0.25; A = [(-hw(0), -3.0, z_at(-3.0 + DY)), (hw(0), -3.0, z_at(-3.0 + DY)), (hw(yt), -3.0, zt), (-hw(yt), -3.0, zt), (hw(yt), yt - DY, zt), (-hw(yt), yt - DY, zt)]
FA = [(0, 1, 2), (0, 2, 3), (0, 1, 4), (0, 4, 5), (2, 3, 5), (2, 5, 4), (1, 2, 4), (0, 3, 5)]; g = [sum(p[k] for p in A) / 6 for k in range(3)]; tris = []
for t in FA:
    a, b, c = [A[i] for i in t]; u = [b[k] - a[k] for k in range(3)]; v = [c[k] - a[k] for k in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    out = sum(n[k] * (a[k] - g[k]) for k in range(3)) > 0; tris.append([a, b, c] if out else [a, c, b])
s = TC.outward_sign(ds['collision']); ds['collision'] = TC.recode(ds['collision'], [t if s > 0 else [t[0], t[2], t[1]] for t in tris])
for bb in (ds['bbox'], d['bbox']):
    if len(bb) == 6: bb[4] = max(bb[4], RP['y_top'] + 0.15); bb[2] = min(bb[2], z_at(YB)); bb[5] = max(bb[5], zt)
open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r3 = next(p for p in r['pieces'] if p['name'] == 'piece01')['destructs'][2]
v = r3['platforms']['polys'][0]['verts']; rise = max(p[1] for p in v); run = max(p[2] for p in v) - min(p[2] for p in v)
print('RAMPE', KEY, 'kit polys replaced', len(old), '-> 1; verts', [[round(c, 2) for c in p] for p in v], 'flags', r3['platforms']['polys'][0]['flags'],
      'slope deg', round(math.degrees(math.atan2(rise - YB, run)), 1), 'collision verts', len(r3['collision']['verts']), 'bbox', [round(c, 2) for c in r3['bbox']])

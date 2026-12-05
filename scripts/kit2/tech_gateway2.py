# -*- coding: utf-8 -*-
"""Test tech file of jerusalem_fort_gateway after the terrace change (author decision of 5 Dec 2026): the walkway now runs over the
advanced block up to its front parapet. Starts from the kit tech file (never modified in place) and writes a TEST copy:
- front platform pushed from z 0.5 to z -2.0 (10 cm inside the block parapet, vanilla convention);
- the three firing rows in front (z 1.5 / 2.5 / 3.5, |x| < 8) move 2.5 m forward (z -1.0 / 0.0 / 1.0) and all belong to the front platform;
- two standing lines per side facing the side crenels of the block (L-shaped battlements);
- 9 arrow emitters, one per modelled slit (niches, advanced towers, brattice);
- collision rebuilt from the model: wall, forward block, city portal, parapet of the block (front and returns).
Not tested in game. usage: python tech_gateway2.py"""
import sys, os, json, copy
sys.path.insert(0, '/root/w'); import cs2rw
SRC = '/root/w/kit_final/jerusalem_fort_gateway/jerusalem_fort_gateway_tech.cs2.parsed'
OUT = '/root/w/geo/kit2/jeu_test_gateway/jerusalem_fort_gateway'; os.makedirs(OUT, exist_ok=True)
d = cs2rw.read(open(SRC, 'rb').read()); de = d['pieces'][0]['destructs'][0]; rep = {}
polys = de['platforms']['polys']; front = None
for i, pl in enumerate(polys):
    vs = pl['verts'] if isinstance(pl, dict) else pl
    if any(abs(v[2] - 0.5) < 1e-3 for v in vs):
        front = i
        for v in vs:
            if abs(v[2] - 0.5) < 1e-3: v[2] = -2.0
assert front is not None; rep['front_platform'] = front
moved = 0
for e in de['eflines']:
    zs = e['start'][2]
    if abs(e['start'][0]) < 8.0 and abs(e['end'][0]) < 8.0 and min(abs(zs - q) for q in (1.5, 2.5, 3.5)) < 0.01 and e['dir'][2] < 0:
        e['start'][2] -= 2.5; e['end'][2] -= 2.5; e['parent'] = front; moved += 1
rep['lines_moved'] = moved
tpl = next(e for e in de['eflines'] if e['action'] == 3 and e['dir'][2] < 0); n0 = len(de['eflines']); added = 0
for sg in (-1, 1):
    for z in (-1.5, -0.5):
        e = copy.deepcopy(tpl); e['name'] = 'EFline_piece01_destruct01_side%02d' % (added + 1)
        e['start'] = [sg * 7.5, 15.0, z + 0.25]; e['end'] = [sg * 7.5, 15.0, z - 0.25]; e['dir'] = [sg * 0.38, 0.0, 0.0]; e['parent'] = front; de['eflines'].append(e); added += 1
rep['side_lines_added'] = added
# collision rebuilt from the model (the kit collision still described the old shape: wall parapet behind the block, block top at 16 m).
# Boxes (x0, x1, z0, z1, y0, y1) from the constants of gateway2.py; each collision face is re-attached to the nearest existing vfx anchor.
import struct, kit_fort_logic as KL
WY = 15.0
boxes = [(-10, -8, -2.0, 9.3, 0.0, 11.0), (8, 10, -2.0, 9.3, 0.0, 11.0), (-10, -8, 3.0, 9.3, 11.0, WY), (8, 10, 3.0, 9.3, 11.0, WY),      # wall ends (their front top is piece03 / piece04)
         (-8, -4.5, -0.1, 9.3, 0.0, WY), (4.5, 8, -0.1, 9.3, 0.0, WY), (-4.5, 4.5, -0.1, 9.3, 13.8, WY),                                   # wall around the passage
         (-9.35, -5.27, -2.5, -0.1, 0.0, WY), (5.27, 9.35, -2.5, -0.1, 0.0, WY), (-5.27, 5.27, -2.5, -0.1, 12.8, WY),                      # forward block: two piers, mass above the porch
         (-5.6, -4.5, 9.3, 12.15, 0.0, 14.6), (4.5, 5.6, 9.3, 12.15, 0.0, 14.6), (-4.5, 4.5, 9.3, 12.15, 13.8, 14.6),                      # city-side portal
         (-9.35, 9.35, -2.5, -1.9, WY, 16.8), (-9.35, -8.75, -1.9, -0.1, WY, 16.0), (8.75, 9.35, -1.9, -0.1, WY, 16.0)]                    # parapet of the block: front (up to the merlons) and both returns
old = de['collision']; c = KL.coll(boxes, old['name']); c['node_index'] = old['node_index']; c['u2'] = old['u2']; de['collision'] = c
anchors = [v['m'][12:15] for v in de['vfx']]; att = [[] for _ in anchors]
for i, f in enumerate(c['faces']):
    tri = struct.unpack('<3I', f[5:17]); g = [sum(c['verts'][v][k] for v in tri) / 3 for k in range(3)]
    att[min(range(len(anchors)), key=lambda j: sum((g[k] - anchors[j][k]) ** 2 for k in range(3)))].append(i)
de['vfx_att'] = att
rep['collision_faces'] = len(c['faces']); rep['collision_heights'] = sorted({round(v[1], 1) for v in c['verts']}); rep['vfx_att_sizes'] = [len(a) for a in att]
# one arrow emitter per modelled slit (author rule; the vanilla gateway and the kit tech have none): 2 niche slits, 4 slits of the advanced
# towers (front face z -2.5, |x| 7.31), 3 slits of the brattice (front face z -3.7). Matrix convention measured on the kit tower tech.
SL = [(sg * 7.31, y, -2.5) for sg in (-1, 1) for y in (4.15, 8.15, 13.85)] + [(x, 15.45, -3.7) for x in (-0.75, 0.0, 0.75)]
de['arrow_emitters'] = [KL.emitter('piece01_destruct01_arrow_emitter%02d' % (i + 1), x, y, z, 0, -1) for i, (x, y, z) in enumerate(SL)]
rep['arrow_emitters'] = len(de['arrow_emitters'])
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
open(f'{OUT}/jerusalem_fort_gateway_tech.cs2.parsed', 'wb').write(b); rep['eflines'] = len(de['eflines'])
json.dump(rep, open(f'{OUT}/tech_report.json', 'w'), indent=1); print('TECH_GATEWAY', rep)

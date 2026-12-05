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
sys.path.insert(0, '/root/w/geo/kit2'); import tech_common as TC
PASS = TC.drop_steps(4.5, 8.5, n=6)                      # passage vault and city portal: drop arch, half-width 4.5, springing 8.5
boxes = (TC.end_boxes(-10, -9.35) + TC.end_boxes(9.35, 10)                                                                               # wall ends outside the forward block, following the batter
         + [(-9.35, -4.5, -0.1, 9.3, 0.0, WY), (4.5, 9.35, -0.1, 9.3, 0.0, WY), (-4.5, 4.5, -0.1, 2.35, 8.5, WY)]                         # wall around the passage; lintel mass above the leaves
         + TC.arch_boxes(4.5, PASS, 2.35, 9.3, WY)                                                                                       # above the passage vault
         + [(-9.35, -5.27, -2.5, -0.1, 0.0, WY), (5.27, 9.35, -2.5, -0.1, 0.0, WY), (-9.35, -5.27, -3.1, -2.5, 0.0, 2.5), (5.27, 9.35, -3.1, -2.5, 0.0, 2.5)]   # forward block: two piers and their plinth
         + TC.arch_boxes(5.27, TC.drop_steps(5.27, 6.5, n=6), -2.5, -0.1, WY)                                                                 # above the porch arch
         + [(-5.6, -4.5, 9.3, 12.15, 0.0, 14.6), (4.5, 5.6, 9.3, 12.15, 0.0, 14.6)] + TC.arch_boxes(4.5, PASS, 9.3, 12.15, 14.6)           # city-side portal
         + [(-9.35, 9.35, -2.5, -1.9, WY, 16.8), (-9.35, -8.75, -1.9, 0.6, WY, 16.0), (8.75, 9.35, -1.9, 0.6, WY, 16.0)])                  # parapet of the block: front (up to the merlons) and both returns
old = de['collision']; c = KL.coll(boxes, old['name']); c['node_index'] = old['node_index']; c['u2'] = old['u2']; de['collision'] = c
TC.attach(de); att = de['vfx_att']
rep['collision_faces'] = len(c['faces']); rep['collision_heights'] = sorted({round(v[1], 1) for v in c['verts']}); rep['vfx_att_sizes'] = [len(a) for a in att]
# hard outline and no-go zone rebuilt on the model footprint (tech review v7, blocking: they were the vanilla ones: city piers 0.75 m outside,
# 11.5 m2 of empty ground enclosed on each side, plinth of the forward block 0.6 m outside). Wall strip kept to z 10.5 like the kit walls.
R1 = [(4.5, -0.1), (5.27, -0.1), (5.27, -3.1), (9.35, -3.1), (9.35, -2.0), (10, -2.0), (10, 10.5), (5.6, 10.5), (5.6, 12.15), (4.5, 12.15)]
rings = [R1, [(-x, z) for x, z in R1][::-1]]; k = 0
for l in de['lines']:
    if l['type'] == 5: l['verts'] = KL.hard_line(l['name'], rings[k])['verts']; k += 1
de['nogo'] = [KL.nogo_of(r) for r in rings]; rep['outline_points'] = [len(r) for r in rings]
# bounding boxes from the model (they were the vanilla ones)
de['bbox'] = [-10.0, 0.0, -3.1, 10.0, 16.9, 12.3]
# piece05: the vanilla oil box (collision, bbox, smoke) replaced by the brattice of the model (x +-1.62, y 13.4..17.1, z -3.82..-2.5)
p5 = next(p for p in d['pieces'] if p['name'] == 'piece05')['destructs'][0]
o5 = p5['collision']; c5 = KL.coll([(-1.5, 1.5, -3.7, -2.5, 14.4, 16.4), (-1.62, 1.62, -3.82, -2.5, 16.4, 17.1)], o5['name']); c5['node_index'] = o5['node_index']; c5['u2'] = o5['u2']; p5['collision'] = c5
p5['bbox'] = [-1.62, 13.4, -3.82, 1.62, 17.1, -2.48]
for v, q in zip(p5['vfx'], ((1.0, 17.1, -3.1), (-1.0, 14.4, -3.1))): v['m'][12:15] = [float(x) for x in q]
TC.attach(p5); rep['piece05'] = dict(collision_faces=len(c5['faces']), vfx_att=[len(a) for a in p5['vfx_att']])
d['bbox'] = [-10.0, 0.0, -3.82, 10.0, 17.1, 12.3]
# one arrow emitter per modelled slit (author rule; the vanilla gateway and the kit tech have none): 2 niche slits, 4 slits of the advanced
# towers (front face z -2.5, |x| 7.31), 3 slits of the brattice (front face z -3.7). Matrix convention measured on the kit tower tech.
SL = [(sg * 7.31, y, -2.5) for sg in (-1, 1) for y in (4.15, 8.15, 13.85)] + [(x, 15.45, -3.7) for x in (-0.75, 0.0, 0.75)]
de['arrow_emitters'] = [KL.emitter('piece01_destruct01_arrow_emitter%02d' % (i + 1), x, y, z, 0, -1) for i, (x, y, z) in enumerate(SL)]
rep['arrow_emitters'] = len(de['arrow_emitters'])
# 5 Dec (tech review v9, N2): the four torches kept the vanilla positions, 0.14 to 0.19 m INSIDE our passage wall (face at |x| 4.5). Vanilla gateway_e has
# them 0.31 to 0.36 m in front of its wall: same offset in front of ours.
for de_ in (de,):
    for fr in de_.get('file_refs', []):
        if 'torch' in fr.get('file', '') and 4.0 < abs(fr['m'][12]) < 5.0: fr['m'][12] = (1 if fr['m'][12] > 0 else -1) * (4.5 - 0.33)
rep['torches_x'] = [round(fr['m'][12], 2) for fr in de.get('file_refs', []) if 'torch' in fr.get('file', '')]
rep['platform_vertices_added'] = TC.stitch(d); rep['partial_platform_links'] = TC.partial_links(d)
b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
open(f'{OUT}/jerusalem_fort_gateway_tech.cs2.parsed', 'wb').write(b); rep['eflines'] = len(de['eflines'])
json.dump(rep, open(f'{OUT}/tech_report.json', 'w'), indent=1); print('TECH_GATEWAY', rep)

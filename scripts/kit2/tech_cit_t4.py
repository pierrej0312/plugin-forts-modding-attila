# -*- coding: utf-8 -*-
"""Tech file of the citadel tower t4 with its minaret, fourth version (6 Dec, 14:44: the author's own sketch, see cit_t4.py). Starts from the DRAFT tech of
t4_minaret (one piece, same frame, no rotation). Nothing is playable (the stair of the sketch is decor): no platform, no EF line, no teleport passage
(the draft had a court at 19 m, wall tops at 24 m, 263 EF lines and 4 passages);
- one arrow emitter behind every darkened loop (list written by cit_t4.py), 0.1 m behind the face;
- collision from boxes: tower (25 m), the three red walls (25 m), the gallery (24 m), the stair (wedge), the minaret (base, shaft, drum), the six machicolations, the battered base;
- hard outline and no-go ring redrawn on the new footprint: base + 0.1 m on the outer sides, flush on the bastion side; bbox, flag, smoke.
A building with no platform at all has never been tried in game with these files.
usage: python3 tech_cit_t4.py <output folder>"""
import sys, os, copy, json, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
K = 'jerusalem_citadel_fort_t4_minaret'; O = sys.argv[1]
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
assert [p['name'] for p in d['pieces']] == ['piece01']; de = d['pieces'][0]['destructs'][0]
FOUND = -18.0; GO, GH = 0.6, 2.5; PF, WT = 25.0, 25.0          # fourth version (6 Dec, 14:44): the author's sketch, see cit_t4.py
TX0, TX1, TZ0, TZ1 = -14.05, 3.3, -10.8, 6.0                    # tower: west, east, south, north (open side). 18 Dec: south face 4 m in (cit_t4.py)
MX, MZ = -10.35, 2.3; MO = 2.1; TOP = WT
de['platforms']['polys'] = []; de['eflines'] = []; de['pipes'] = []
old = de['arrow_emitters'][0]; L = json.load(open('/root/w/geo/kit2/citadel_t4m_loops.json')); E = []
for i, (x, y, z, n) in enumerate(L):
    e = copy.deepcopy(old); e['name'] = f'piece01_destruct01_arrow_emitter{i + 1:02d}'
    e['m'] = [float(-n[2]), 0.0, float(n[0]), 0.0, float(n[0]), 0.0, float(n[2]), 0.0, 0.0, 1.0, 0.0, 0.0, float(x - 0.1 * n[0]), float(y), float(z - 0.1 * n[2]), 1.0]; E.append(e)
de['arrow_emitters'] = E
def bx(x0, x1, z0, z1, y0, y1): return [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]
def pr(q, y0, y1, q1=None): q1 = q1 or q; return [[x, y0, z] for x, z in q] + [[x, y1, z] for x, z in q1]
def sq(r, y0, y1): return bx(MX - r, MX + r, MZ - r, MZ + r, y0, y1)
def talus(axis, f, sg, a0, a1):          # battered base along one face: a box below the ground and a wedge up to GH
    lo, hi = sorted((f, f + sg * GO)); t = sorted((f, f + sg * 0.05))
    if axis == 'x': return [bx(lo, hi, a0, a1, FOUND, 0.0), pr([(lo, a0), (hi, a0), (hi, a1), (lo, a1)], 0.0, GH, [(t[0], a0), (t[1], a0), (t[1], a1), (t[0], a1)])]
    return [bx(a0, a1, lo, hi, FOUND, 0.0), pr([(a0, lo), (a1, lo), (a1, hi), (a0, hi)], 0.0, GH, [(a0, t[0]), (a1, t[0]), (a1, t[1]), (a0, t[1])])]
SOL = [bx(TX0, TX1, TZ0, TZ1, FOUND, WT), bx(0.4, 3.3, 6.0, 15.0, FOUND, WT), bx(0.4, 12.0, 11.0, 15.0, FOUND, WT), bx(9.1, 12.0, 15.0, 22.55, FOUND, WT),
       bx(-2.6, 0.4, 6.0, 15.0, FOUND, PF), bx(-2.6, 9.1, 15.0, 18.0, FOUND, PF), bx(5.5, 9.1, 18.0, 22.55, FOUND, PF),
       bx(-6.5, -2.6, 6.0, 18.1, FOUND, 15.0), [[-6.5, 15.0, 6.0], [-2.6, 15.0, 6.0], [-2.6, 15.0, 18.1], [-6.5, 15.0, 18.1], [-6.5, PF, 6.0], [-2.6, PF, 6.0], [-2.6, 15.02, 18.1], [-6.5, 15.02, 18.1]],
       bx(TX0, -6.65, -1.4, TZ1, WT, 27.5), sq(2.55, 27.5, 41.5), sq(1.7, 41.5, 44.3),
       bx(TX0 - MO, TX0, -3.4, 1.85, 19.0, 22.5), bx(TX1, TX1 + MO, -3.4, 1.85, 19.0, 22.5), bx(TX0 - MO, -7.7, TZ0 - MO, TZ0, 19.0, 22.5), bx(TX0 - MO, TX0, TZ0 - MO, TZ0 + 4.0, 19.0, 22.5),
       bx(-3.05, TX1 + MO, TZ0 - MO, TZ0, 19.0, 22.5), bx(TX1, TX1 + MO, TZ0 - MO, TZ0 + 4.0, 19.0, 22.5)]
SOL += talus('x', TX0, -1, TZ0, -0.5) + talus('z', TZ0, -1, TX0, TX1) + talus('x', TX1, 1, TZ0, 11.0) + talus('z', 11.0, -1, TX1, 12.0) + talus('x', 12.0, 1, 11.0, 22.55)
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]; e = GO + 0.1
new_h = [(TX0 - e, -0.5), (TX0 - e, TZ0 - e), (TX1 + e, TZ0 - e), (TX1 + e, 11.0 - e), (12.0 + e, 11.0 - e), (12.0 + e, 22.55), (5.5, 22.55), (5.5, 18.0), (-6.5, 18.1), (-6.5, TZ1), (TX0, TZ1), (TX0, -0.5)]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.smoke(de, [(-5.0, PF, -6.0), (-2.0, PF, -10.0), (TX1, 14.0, -3.0), (-5.0, 14.0, TZ0), (3.0, PF, 16.5)])
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs) - 1.0, FOUND, min(zs), max(xs), 49.0, max(zs)]
d['bbox'][:] = BB; de['bbox'][:] = BB if len(de['bbox']) == 6 else de['bbox']
d['flag']['m'][12:15] = [-2.0, 27.8, -9.4]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
print('TECH t4_minaret hard outline', len(old_h), '->', len(new_h), '| emitters', len(r1['arrow_emitters']), 'pipes', len(r1['pipes']), 'platform polys', len(r1['platforms']['polys']), 'stitched', st, 'partial links', pl,
      'collision verts', len(r1['collision']['verts']), 'ef', len(r1['eflines']), 'draft flag', 'other', {k: len(v) for k, v in de.items() if hasattr(v, '__len__') and not isinstance(v, (str, bytes, dict)) and len(v) and k not in ('lines', 'nogo', 'bbox', 'arrow_emitters')})

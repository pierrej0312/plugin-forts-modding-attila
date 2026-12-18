# -*- coding: utf-8 -*-
"""Tech file of the fixed filling blocks at the ends of m7 (cit_coin.py, 18 Dec 2026, doc 32). Starts from piece01 of the m3b tech (lot_18dec):
one piece, one state; one platform polygon = the walkway top of the block (15 m), stitched to nothing else (the neighbours' platforms meet it at its edges);
no EF line, no pipe, no emitter, no smoke; collision = the prism; hard outline = the polygon (+0.1 m on the free court face only would need the neighbours:
here the polygon itself), no-go ring on it; bbox. usage: KIT=citadel_coin7s python3 tech_cit_coin.py <output folder>"""
import sys, os, copy, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit2_cfg as CF
NAME = os.environ['KIT'].split('_', 1)[1]; K = CF.KEY; O = sys.argv[1]; WY, FOUND = 15.0, -18.0
GEO = json.load(open(f'{CF.W}/citadel_{NAME}_geo.json')); PG = [tuple(p) for p in GEO['poly_game']]
d = cs2rw.read(open('/root/w/geo/kit2/lot_18dec/jerusalem_citadel_fort_m3b/jerusalem_citadel_fort_m3b_tech.cs2.parsed', 'rb').read())
d['pieces'] = [p for p in d['pieces'] if p['name'] == 'piece01']; de = d['pieces'][0]['destructs'][0]; d['pieces'][0]['destructs'] = [de]
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
tpl = copy.deepcopy(de['platforms']['polys'][0]); SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
q = PG if area(PG) * SGN > 0 else PG[::-1]; tpl['verts'] = [[float(x), WY, float(z)] for x, z in q]; de['platforms']['polys'] = [tpl]
for k in ('eflines', 'pipes', 'arrow_emitters', 'vfx', 'vfx_att', 'vfx2', 'vfx2_att', 'file_refs', 'docking_lines', 'gates', 'soft', 'vfx_emitters'):
    if isinstance(de.get(k), list): de[k] = []
def prism_tris(qq, y0, y1):
    n = len(qq); B = [[x, y0, z] for x, z in qq]; T = [[x, y1, z] for x, z in qq]; g = [sum(p[0] for p in B) / n, (y0 + y1) / 2, sum(p[2] for p in B) / n]; out = []
    raw = [(B[0], B[i], B[i + 1]) for i in range(1, n - 1)] + [(T[0], T[i], T[i + 1]) for i in range(1, n - 1)]
    for i in range(n): j = (i + 1) % n; raw += [(B[i], B[j], T[j]), (B[i], T[j], T[i])]
    for a, b, c_ in raw:
        u = [b[k] - a[k] for k in range(3)]; v = [c_[k] - a[k] for k in range(3)]; nn = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        out.append([a, b, c_] if sum(nn[k] * (a[k] - g[k]) for k in range(3)) > 0 else [a, c_, b])
    return out
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for t in prism_tris(PG, FOUND, WY)])
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]
h = PG if area(PG) * area(old_h) > 0 else PG[::-1]; hl['verts'] = [[float(x), 0.0, float(z)] for x, z in h]
de['lines'] = [hl]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in h]]
xs = [p[0] for p in PG]; zs = [p[1] for p in PG]; BB = [min(xs), FOUND, min(zs), max(xs), WY + 0.5, max(zs)]
d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
d['flag']['m'][12:15] = [sum(xs) / len(xs), WY + 1.0, sum(zs) / len(zs)]
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
print('TECH', NAME, 'platform', len(r1['platforms']['polys']), 'pts', len(r1['platforms']['polys'][0]['verts']), 'collision verts', len(r1['collision']['verts']), 'lines', [l['type'] for l in r1['lines']], 'partial links', pl)

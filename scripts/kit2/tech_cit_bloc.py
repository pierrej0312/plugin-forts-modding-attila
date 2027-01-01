# -*- coding: utf-8 -*-
"""Tech file of the two solid blocks of the citadel rebuilt on 13 Dec, m12 and massif (see cit_bloc.py). One state per piece (author, 13 Dec: indestructible).
Starts from the DRAFT tech and keeps its frame (world - pose, no rotation; game x = -Blender X, z = -Blender Y), so everything the draft got right stays as it is:
- platforms: the polygons of the draft (terrace at 15 m, landing at 11.4 m, sloping flight). m12 only: the south-east corner is cut where the north tower of
  gate p1 now stands (world x 77.05 to 78.25, z -14.85 to -12.85);
- EF lines: those of the draft, attached again to the polygon they stand on (the draft drew them along the parapets that the new model keeps);
- teleport pipes of the door: lateral positions and exits of the draft; the entries are moved to 1.0 m in front of the porch, outside the hard outline, as on
  the doors of t1 and t2 (the draft had them 0.4 m inside its outline);
- hard outline and no-go ring: the footprint of the new model (faces, foot of the battered base, porch);
- collision: the block up to 15 m (triangles of its polygon), the parapets up to 16 m, the porch; joint tiles: their box;
- smoke points: those of the draft.
usage: python3 tech_cit_bloc.py <m12|massif> <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC
NAME, O = sys.argv[1], sys.argv[2]; K = 'jerusalem_citadel_fort_' + NAME; WY = 15.0; FOUND = -18.0; PT = 0.7
GEO = json.load(open(f'/root/w/geo/kit2/citadel_{NAME}_geo.json')); N = len(GEO['poly'])
def g(p): return (-p[0], -p[1])                       # Blender (X, Y) -> game (x, z) of the draft frame
POLY = [g(p) for p in GEO['poly']]; T = [g(t) for t in GEO['T']]; INN = [g(t) for t in GEO['INN']]; LEN = GEO['LEN']; DO = GEO['door']
def pan(i, x, y): return (POLY[i][0] + T[i][0] * x + INN[i][0] * y, POLY[i][1] + T[i][1] * x + INN[i][1] * y)
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
def inside(pt, pts, tol=0.0):
    c = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > pt[1]) != (b[1] > pt[1]) and pt[0] < a[0] + (pt[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]): c = not c
    return c or (tol > 0 and dist(pt, pts) < tol)
def dist(pt, pts):
    best = 1e9
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dx, dz = b[0] - a[0], b[1] - a[1]; L = dx * dx + dz * dz; t = max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dz) / L)) if L else 0.0
        best = min(best, math.hypot(pt[0] - a[0] - t * dx, pt[1] - a[1] - t * dz))
    return best
d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read())
names = [p['name'] for p in d['pieces']]; assert names == ['piece01'] + [t['name'] for t in GEO['tiles']], names
for p in d['pieces']: p['destructs'] = p['destructs'][:1]
de = d['pieces'][0]['destructs'][0]; polys = de['platforms']['polys']; tpl = copy.deepcopy(polys[0])
SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
def poly(pts, y=WY):
    pts = pts if area(pts) * SGN > 0 else pts[::-1]; q = copy.deepcopy(tpl); q['verts'] = [[float(x), y, float(z)] for x, z in pts]; q['normal'] = [0.0, 1.0, 0.0]; return q
if False:          # 13 Dec 23:27: the corner of m12 is back on the west face of p1 (the hard outline of p1 was not its face), the draft polygons are kept
    # the two polygons of the draft that reached the corner (10.75, -2.35): the corner is now at x 9.55 for z < -0.35 (p1)
    hit = [i for i, q in enumerate(polys) if any(abs(v[0] - 10.75) < 0.01 and abs(v[2] + 2.35) < 0.01 for v in q['verts'])]
    assert len(hit) == 2, hit
    for i in hit:
        vs = [(v[0], v[2]) for v in polys[i]['verts']]
        if any(abs(x - 10.75) < 0.01 and abs(z + 0.35) < 0.01 for x, z in vs):          # the one that also holds (10.75, -0.35): it becomes two convex polygons
            rest = [p for p in vs if not (abs(p[0] - 10.75) < 0.01 and abs(p[1] + 2.35) < 0.01) and not (abs(p[0] - 10.75) < 0.01 and abs(p[1] + 0.35) < 0.01)]
            far = max(rest, key=lambda p: p[1]); near = min(rest, key=lambda p: p[1])
            polys[i] = poly([(10.75, -0.35), (9.55, -0.35), near, far]); polys.append(poly([(9.55, -0.35), (9.55, -2.35), near])); print('m12: polygon', i, 'split at the corner of p1, new polygon', len(polys) - 1)
        else:
            polys[i] = poly([(9.55, -2.35) if abs(x - 10.75) < 0.01 else (x, z) for x, z in vs]); print('m12: polygon', i, 'corner moved to x 9.55')
KIT = DO.get('style') == 'kit'
GATE = GEO.get('gate')
if GATE:
    # 15 Dec evening: open gate through the massif (cit_bloc.py). What the tech of gate p2 has for its passage is done here the same way: the hard outline and
    # the no-go ring in TWO polygons, one each side of the passage (9 m), a ground_ad line (type 26) of 13 m across its middle, a collision open under a stepped vault.
    from shapely.geometry import Polygon as SP
    GP = g(GATE['p0']); GU = g(GATE['u']); GXA = (GU[1], -GU[0]); GL = GATE['length']; GHW = GATE['half']; GSPR = GATE['spring']
    def gpt(a, l): return (GP[0] + GXA[0] * a + GU[0] * l, GP[1] + GXA[1] * a + GU[1] * l)
    def gband(a0, a1): return SP([gpt(a0, -10.0), gpt(a1, -10.0), gpt(a1, GL + 10.0), gpt(a0, GL + 10.0)])
    def gparts(sh): return [list(q.exterior.coords)[:-1] for q in (sh.geoms if hasattr(sh, 'geoms') else [sh]) if q.area > 0.3]
    # the south-west face was lengthened by 3.0 m (corner H moved): the draft terrace does not reach the new corner; one triangle is added between the two
    # corners of the draft (G and the old H) and the new H
    kH = GEO['order'].index('H'); HIN = POLY[kH]          # the draft terrace runs to the face lines (under the parapets), so the new corner itself is taken
    near = sorted({(round(v[0], 3), round(v[2], 3)) for q in polys for v in q['verts'] if abs(v[1] - WY) < 0.01}, key=lambda p: math.hypot(p[0] - HIN[0], p[1] - HIN[1]))[:2]
    print('gate: new inner corner H', [round(c, 2) for c in HIN], 'joined to the draft vertices', near, 'triangle m2', round(abs(area([HIN] + near)), 2)); polys.append(poly([HIN] + near))
if KIT:
    # doors and wells of the kit wall jerusalem_fort_straight_stairs_door (author, 13 Dec 23:01). The landing at 11.4 m and the flight of the draft go:
    # the landing polygon is removed, the sloping one becomes a flat polygon at 15 m that closes the old well (its two low points are put on the nearest
    # vertices of the terrace); then the rectangle of the two new wells and their kerbs (5.7 m along the face, 2.3 m deep, as on the kit) is cut out.
    low = [k for k, q in enumerate(polys) if all(abs(v[1] - 11.4) < 0.01 for v in q['verts'])]; slope = [k for k, q in enumerate(polys) if len({round(v[1], 2) for v in q['verts']}) > 1]
    assert len(low) == 1 and len(slope) == 1, (low, slope)
    assert not any(e['parent'] == low[0] for e in de['eflines']), 'an EF line stands on the landing'
    flatv = [(v[0], v[2]) for k, q in enumerate(polys) if k not in low + slope for v in q['verts']]; fill = []
    for v in polys[slope[0]]['verts']:
        p = (v[0], v[2])
        if v[1] < 14.9: p = min(flatv, key=lambda t: math.hypot(t[0] - p[0], t[1] - p[1])); assert math.hypot(p[0] - v[0], p[1] - v[2]) < 0.35
        fill.append(p)
    polys[slope[0]] = poly(fill); del polys[low[0]]
    for e in de['eflines']:
        if e['parent'] > low[0]: e['parent'] -= 1
    i_ = DO['face']; u0, u1 = DO['x'] - 2.85, DO['x'] + 2.85; d0_, dn = DO['hole']
    def uv(p): r = (p[0] - POLY[i_][0], p[1] - POLY[i_][1]); return (r[0] * T[i_][0] + r[1] * T[i_][1], r[0] * INN[i_][0] + r[1] * INN[i_][1])
    def clip(pts, f):          # part of a convex polygon where f >= 0
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            fa, fb = f(a), f(b)
            if fa >= 0: out.append(a)
            if (fa > 0 and fb < 0) or (fa < 0 and fb > 0): t = fa / (fa - fb); out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        return out
    RECUL = {'m12': 2.0}.get(NAME, 0.0)          # 15 Dec: the court face of m12 went back 2.0 m (cit_bloc.py). The draft terrace is cut along the new face and the EF lines of the old parapet follow it
    if RECUL:
        kept = [c for c in (clip([(v[0], v[2]) for v in q['verts']], lambda p: uv(p)[1]) for q in polys) if len(c) >= 3 and abs(area(c)) > 0.01]; print('recul: polygons', len(polys), '->', len(kept)); polys[:] = [poly(c) for c in kept]; nm = 0
        for e in de['eflines']:
            if abs(e['dir'][0] * T[i_][0] + e['dir'][2] * T[i_][1]) < 0.05 and e['dir'][0] * INN[i_][0] + e['dir'][2] * INN[i_][1] < -0.2 and all(uv((e[k][0], e[k][2]))[1] <= -RECUL + 3.9 for k in ('start', 'end')):          # the firing rows of the old parapet (draft: 1.7, 2.7 and 3.7 m behind the face, facing out)
                for k in ('start', 'end'): e[k][0] += INN[i_][0] * RECUL; e[k][2] += INN[i_][1] * RECUL
                nm += 1
        print('recul: EF lines moved with the face', nm, 'of', len(de['eflines']))
    ncut = 0
    for k in range(len(polys)):
        pts = [(v[0], v[2]) for v in polys[k]['verts']]
        band = clip(clip(pts, lambda p: dn - uv(p)[1]), lambda p: uv(p)[1] - d0_)
        hit_ = clip(clip(band, lambda p: uv(p)[0] - u0), lambda p: u1 - uv(p)[0])
        if len(hit_) < 3 or abs(area(hit_)) < 1e-4: continue
        parts = [clip(pts, lambda p: uv(p)[1] - dn), clip(pts, lambda p: d0_ - uv(p)[1]), clip(band, lambda p: u0 - uv(p)[0]), clip(band, lambda p: uv(p)[0] - u1)]
        parts = [q for q in parts if len(q) >= 3 and abs(area(q)) > 0.01]; assert parts, 'a polygon lies entirely in the wells'
        polys[k] = poly(parts[0]); polys.extend(poly(q) for q in parts[1:]); ncut += 1
    print('kit doors: landing removed, old well closed, polygons cut by the wells:', ncut, '-> polygons', len(polys))
LP = [[(v[0], v[2]) for v in q['verts']] for q in polys]
conv = [all(((q[(i + 1) % len(q)][0] - q[i][0]) * (q[(i + 2) % len(q)][1] - q[(i + 1) % len(q)][1]) - (q[(i + 1) % len(q)][1] - q[i][1]) * (q[(i + 2) % len(q)][0] - q[(i + 1) % len(q)][0])) * (1 if area(q) > 0 else -1) >= -1e-4 for i in range(len(q))) for q in LP]
# EF lines: parent = the polygon at 15 m that holds both ends
n0 = len(de['eflines']); de['eflines'] = [e for e in de['eflines'] if all(any(inside((p[0], p[2]), q, 0.02) for q in LP) for p in (e['start'], e['end']))]; gone = n0 - len(de['eflines'])          # a line with an end on no platform (m12: in the tower of p1) is dropped
for n_, e in enumerate(de['eflines']): e['name'] = f'EFline_piece01_destruct01_line{n_ + 1:02d}'
flat = [i for i, q in enumerate(polys) if all(abs(v[1] - WY) < 0.01 for v in q['verts'])]; moved = 0; lost = 0
# a line of the draft drawn at 15 m over the stair well (m12: one line, 0.15 to 0.45 m above the steps) is dropped
n1 = len(de['eflines']); de['eflines'] = [e for e in de['eflines'] if all(any(inside((p[0], p[2]), LP[i]) for i in flat) for p in (e['start'], e['end']))]; well = n1 - len(de['eflines'])
for n_, e in enumerate(de['eflines']): e['name'] = f'EFline_piece01_destruct01_line{n_ + 1:02d}'
for e in de['eflines']:
    a, b = (e['start'][0], e['start'][2]), (e['end'][0], e['end'][2])
    ok = [i for i in flat if inside(a, LP[i], 0.02) and inside(b, LP[i], 0.02)]
    if not ok: lost += 1
    elif e['parent'] not in ok: e['parent'] = ok[0]; moved += 1
# pipes
i = DO['face']; ent = []
if KIT:
    # six type-30 pipes in two groups of three, as on the kit wall: entries 0.5 m apart in front of each door, 1.0 m outside the hard outline (ground doors of
    # t1 and t2); second point 0.5 m above the floor, 0.3 m inside the face; the last two points are those of the kit, measured from the common axis and the face
    w_ = DO['w0']; EX = [((-2.39, w_ + 1.0), (-2.89, w_ + 1.0)), ((-2.39, w_ + 0.3), (-2.89, w_ + 0.3)), ((-1.70, w_ + 1.09), (-1.70, w_ + 1.59)), ((1.70, w_ + 1.09), (1.70, w_ + 1.59)), ((2.39, w_ + 0.3), (2.89, w_ + 0.3)), ((2.39, w_ + 1.0), (2.89, w_ + 1.0))]          # kit points, measured from the near edge of the wells (0.75 m on the kit)
    EN = [dx + t for dx in DO['dxs'] for t in (-0.5, 0.0, 0.5)]; tp = copy.deepcopy(de['pipes'][0]); de['pipes'] = []
    for n_, (u, (ea, eb)) in enumerate(zip(EN, EX)):
        p = copy.deepcopy(tp); p['name'] = f'piece01_destruct01_pipe_wall_door{n_ + 1:02d}'; pts = [(pan(i, DO['x'] + u, -1.0), 0.0), (pan(i, DO['x'] + u, 0.3), DO['y0'] + 0.5), (pan(i, DO['x'] + ea[0], ea[1]), WY), (pan(i, DO['x'] + eb[0], eb[1]), WY)]
        p['verts'] = [[float(q[0]), float(y), float(q[1])] for q, y in pts]; de['pipes'].append(p); ent.append(round(u, 2))
else:
    # entry 1.0 m in front of the porch (1.42 m), same lateral position as in the draft
    for p in de['pipes']:
        v = p['verts'][0]; rel = (v[0] - POLY[i][0], v[2] - POLY[i][1]); x = rel[0] * T[i][0] + rel[1] * T[i][1]; q = pan(i, x, -2.42); ent.append((round(x - DO['x'], 2), round(-(rel[0] * INN[i][0] + rel[1] * INN[i][1]), 2)))
        p['verts'][0] = [float(q[0]), 0.0, float(q[1])]
# collision
def tri_prism(a, b, c, y0, y1):
    lo = [[p[0], y0, p[1]] for p in (a, b, c)]; hi = [[p[0], y1, p[1]] for p in (a, b, c)]; gc = [sum(p[k] for p in lo + hi) / 6 for k in range(3)]; out = []
    F = [(lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])] + [t for k in range(3) for t in ((lo[k], lo[(k + 1) % 3], hi[(k + 1) % 3]), (lo[k], hi[(k + 1) % 3], hi[k]))]
    for p, q, r in F:
        u = [q[k] - p[k] for k in range(3)]; v = [r[k] - p[k] for k in range(3)]; n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        out.append([p, q, r] if sum(n[k] * (p[k] - gc[k]) for k in range(3)) > 0 else [p, r, q])
    return out
def ears(pts):
    pts = list(pts) if area(pts) > 0 else list(pts)[::-1]; out = []
    def cr(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(pts) > 3:
        for k in range(len(pts)):
            a, b, c = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
            if cr(a, b, c) <= 1e-9: continue
            if any(cr(a, b, p) > 1e-9 and cr(b, c, p) > 1e-9 and cr(c, a, p) > 1e-9 for p in pts if p not in (a, b, c)): continue
            out.append((a, b, c)); del pts[k]; break
        else: raise RuntimeError('ear clipping failed')
    out.append(tuple(pts)); return out
def quad(i, x0, x1, y0, y1, z0, z1): q = [pan(i, x0, y0), pan(i, x1, y0), pan(i, x1, y1), pan(i, x0, y1)]; return TC.box_tris([[x, z0, z] for x, z in q] + [[x, z1, z] for x, z in q])
if GATE:
    BL = SP(POLY); TR = []
    for q in gparts(BL.difference(gband(-GHW, GHW))): TR += [t for a, b, c in ears(q) for t in tri_prism(a, b, c, FOUND, WY)]
    yv = lambda x: GSPR + math.sqrt((1.2 * GHW) ** 2 - (abs(x) + 0.2 * GHW) ** 2); ST = [0.0, 2.0, 3.2, 4.0, GHW]          # drop arch of the model (radius 0.6 x span): the collision over each strip starts at the height of the vault on its inner edge
    for sg in (1, -1):
        for x0, x1 in zip(ST[:-1], ST[1:]):
            for q in gparts(BL.intersection(gband(*sorted((sg * x0, sg * x1))))): TR += [t for a, b, c in ears(q) for t in tri_prism(a, b, c, yv(x0), WY)]
    print('gate: collision, vault steps at', [round(yv(x), 2) for x in ST[:-1]], 'triangles', len(TR))
else: TR = [t for a, b, c in ears(POLY) for t in tri_prism(a, b, c, FOUND, WY)]
for k in range(N):
    if GEO['par'][k]: x0, x1 = GEO['prange'][k][:2]; TR += quad(k, x0, x1, 0.0, PT, WY, 16.0)
if not KIT: TR += quad(i, DO['x'] - 2.3, DO['x'] + 2.3, -1.3, 0.0, FOUND, 5.7)
def setcol(dd, tris): c = dd['collision']; s = TC.outward_sign(c); dd['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for t in tris])
ncol = len(de['collision']['verts']); setcol(de, TR)
# joint tiles: platforms of the draft kept; collision = their box; distance between the box of the model and the platform of the draft
for pc, t in zip(d['pieces'][1:], GEO['tiles']):
    dd = pc['destructs'][0]; bx_ = [g(p) for p in t['box']]; setcol(dd, TC.box_tris([[x, 11.0, z] for x, z in bx_] + [[x, WY, z] for x, z in bx_])); TC.attach(dd)
    rect = [g(p) for p in t['plat']]
    pv = [(v[0], v[2]) for q in dd['platforms']['polys'] for v in q['verts']]
    print(pc['name'], 'tile of the model vs platform of the draft: max distance', round(max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in rect) for a in pv), 2), 'm; ef', len(dd['eflines']))
    xs = [p[0] for p in rect]; zs = [p[1] for p in rect]
    if len(dd['bbox']) == 6: dd['bbox'][:] = [min(xs) - 0.8, 11.0, min(zs) - 0.8, max(xs) + 0.8, 16.9, max(zs) + 0.8]
hl = next(l for l in de['lines'] if l['type'] == 5); old_h = [(v[0], v[2]) for v in hl['verts']]
new_h = [g(p) for p in GEO['outline']]
if area(new_h) * area(old_h) < 0: new_h = new_h[::-1]
if GATE:
    hp = gparts(SP(new_h).difference(gband(-GHW, GHW))); assert len(hp) == 2, len(hp); sgn = 1 if area(old_h) > 0 else -1; hp = [q if area(q) * sgn > 0 else q[::-1] for q in hp]
    h2 = copy.deepcopy(hl); h2['name'] = hl['name'].replace('hard01', 'hard02'); assert h2['name'] != hl['name'], hl['name']; de['lines'].append(h2)
    for l_, q in zip((hl, h2), hp): l_['verts'] = [[float(x), 0.0, float(z)] for x, z in q]
    de['nogo'] = [[([float(x), float(z)], 2) for x, z in q] for q in hp]
    gt = cs2rw.read(open('/root/w/wm/working_models/crusader_jerusalem_fort_citadelle_p2/compiles/crusader_jerusalem_fort_citadelle_p2_tech.cs2.parsed', 'rb').read())['pieces'][0]['destructs'][0]
    ga = copy.deepcopy(next(l for l in gt['lines'] if l['type'] == 26)); ga['verts'] = [[float(x), 0.0, float(z)] for x, z in (gpt(-6.5, GL / 2), gpt(6.5, GL / 2))]; de['lines'].insert(0, ga)
    print('gate: hard outline in', len(hp), 'polygons of', [len(q) for q in hp], 'points; ground_ad', ga['name'], [[round(c, 2) for c in v] for v in ga['verts']], '| lines', [(l['type'], l['name']) for l in de['lines']])
else: hl['verts'] = [[float(x), 0.0, float(z)] for x, z in new_h]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in new_h]]
TC.attach(de)
xs = [p[0] for p in new_h]; zs = [p[1] for p in new_h]; BB = [min(xs), FOUND, min(zs), max(xs), 16.9, max(zs)]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
st = TC.stitch(d); pl = TC.partial_links(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
pv = [(v[0], v[2]) for q in r1['platforms']['polys'] for v in q['verts']]
print('TECH', NAME, 'states', [len(p['destructs']) for p in r['pieces']], 'platform polys', [len(p['destructs'][0]['platforms']['polys']) for p in r['pieces']], 'all convex', all(conv),
      'area m2', round(sum(abs(area(q)) for q in LP), 1), 'block m2', round(abs(area(POLY)), 1), '| ef', len(r1['eflines']), 'dropped (an end on no platform)', gone, 'dropped (over the stair well)', well, 'moved to another polygon', moved, 'on no polygon', lost,
      '| pipes', len(r1['pipes']), 'entries (from the door axis)', ent, '; distance to the outline', [round(dist((p['verts'][0][0], p['verts'][0][2]), new_h), 2) for p in r1['pipes']],
      'inside it', [inside((p['verts'][0][0], p['verts'][0][2]), new_h) for p in r1['pipes']], '| last point of each pipe on a 15 m polygon', [any(inside((p['verts'][-1][0], p['verts'][-1][2]), q) for q in LP) for p in r1['pipes']])
print('  platform vertices outside the block by more than 0.35 m:', [(round(x, 2), round(z, 2)) for x, z in pv if not inside((x, z), POLY) and dist((x, z), POLY) > 0.35],
      '| collision verts', ncol, '->', len(r1['collision']['verts']), '| stitched', st, 'partial links', pl, '| outline points', len(new_h), 'vfx', len(r1['vfx']), 'bbox', [round(t, 2) for t in r['bbox']])

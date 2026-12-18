# -*- coding: utf-8 -*-
"""Tech file of the L-shaped citadel wall m10b. Run AFTER tech_cit_mur.py (which lays the long pan from the kit wall with arcades, half length 15.494).
What this script changes, all in the kit frame of the long pan (corner at the low x end, return towards +z):
- piece02 (the kit end piece of the low x end) becomes the end piece of the RETURN: same content, moved into the frame of the return;
  its second state is a copy of the first (the return is never broken: author's decision of 6 Dec);
- piece01, intact and damaged: walkway platforms over the corner and the return, unit slots along the two parapets (same rows, same action
  cycle as the kit, in phase with the merlons of the return), long lines of the return, collision of the corner and of the return, hard outline
  and ground line following the L;
- the bridging column of the corner end (the corner and the whole return stay standing when the wall is destroyed) gets their collision and hard outline.
  It gets NO platform: units cannot walk on the return once the wall is destroyed (accepted by the author).
usage: KIT=citadel_m10b python3 tech_cit_L.py <lot folder>"""
import sys, os, copy, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, kit2_cfg as CF, tech_common as TC
LOT = sys.argv[1]; KEY = CF.KEY; HL = CF.CFG['half']; fam, suf = CF.fam_suf(KEY)
F = f'{LOT}/{KEY}/{KEY}_tech.cs2.parsed'; d = cs2rw.read(open(F, 'rb').read())
E_, D_, C_ = (-15.494, 9.3), (-15.047, 19.911), (-26.372, 19.56)           # read in the draft hard outline (see cit_m10b.py)
L2 = math.hypot(D_[0] - E_[0], D_[1] - E_[1]); ex2 = ((E_[0] - D_[0]) / L2, (E_[1] - D_[1]) / L2); ez2 = (-ex2[1], ex2[0]); O2 = (E_[0] - 9.3 * ez2[0], E_[1] - 9.3 * ez2[1])
def g2(xp, zp): return (O2[0] + xp * ex2[0] + zp * ez2[0], O2[1] + xp * ex2[1] + zp * ez2[1])
def xp_at_z(zp, z): return (z - O2[1] - zp * ez2[1]) / ex2[1]            # x' of the point of the line z' = zp that is at building z
def xp_end(zp):                                                            # x' where the line z' = zp meets the face of T1 (line D-C)
    a = g2(0, zp); n = (-(C_[1] - D_[1]), C_[0] - D_[0]); return ((D_[0] - a[0]) * n[0] + (D_[1] - a[1]) * n[1]) / (ex2[0] * n[0] + ex2[1] * n[1])
def P(xz, y=15.0): return [float(xz[0]), float(y), float(xz[1])]
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
_t = [(v[0], v[2]) for v in d['pieces'][2]['destructs'][0]['platforms']['polys'][0]['verts']]; SGN = 1 if area(_t) > 0 else -1          # winding of the kit platforms (x, z)
def wind(pts): pts = list(pts); return pts if area(pts) * SGN > 0 else pts[::-1]
XPC = xp_at_z(-0.1, -0.1)                                                 # outer corner (faces)
XS = -8.7                                                                 # the end piece of the return covers x' from the tower to XS
p1, p3, p2 = d['pieces'][0], d['pieces'][1], d['pieces'][2]; assert (p1['name'], p3['name'], p2['name']) == ('piece01', 'piece03', 'piece02')
rep = {}
# ---- piece02: into the frame of the return
SH = HL - 10.7
def mvp(v): x, z = g2(v[0] + SH, v[2]); v[0], v[2] = x, z
de = p2['destructs'][0]
for v in de['collision']['verts']: mvp(v)
for q in de['platforms']['polys']:
    for v in q['verts']: mvp(v)
for e in de.get('eflines', []):
    mvp(e['start']); mvp(e['end']); k = e['dir'][2]; e['dir'][0], e['dir'][2] = k * ez2[0], k * ez2[1]
for l in de.get('lines', []):
    for v in l['verts']: mvp(v)
for e in de.get('vfx') or []: e['m'][12], e['m'][14] = g2(e['m'][12] + SH, e['m'][14])
# its platform ends on the face of the tower, not beyond
for q in de['platforms']['polys']:
    q['verts'] = [P(p) for p in wind([g2(XS, 0.5), g2(xp_end(0.5), 0.5), g2(xp_end(3.0), 3.0), g2(XS, 3.0)])]
d2 = p2['destructs'][1]; keep = {k: d2[k] for k in ('name', 'index') if k in d2}; nm1, nm2 = de['name'], d2['name']
new2 = copy.deepcopy(de); new2.update(keep)
def ren(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and nm1 in v: o[k] = v.replace(nm1, nm2)
            else: ren(v)
    elif isinstance(o, list):
        for v in o: ren(v)
ren(new2); p2['destructs'][1] = new2
# ---- piece01
g = g2(xp_at_z(0.5, 0.5), 0.5)                # inner corner of the two parapets
pz3 = g2(xp_at_z(0.5, 3.0), 0.5); q9 = g2(xp_at_z(0.5, 9.0), 0.5); r9 = g2(xp_at_z(3.0, 9.0), 3.0); e9 = g2(xp_at_z(9.0, 9.0), 9.0)
RA = [e9, r9, g2(xp_end(3.0), 3.0), g2(xp_end(9.0), 9.0)]; RB = [q9, g2(XS, 0.5), g2(XS, 3.0), r9]
def inside(p, poly):
    x, z = p; c = False; n = len(poly)
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): c = not c
    return c
def solid(pts4, y0, y1): return [[p[0], y0, p[1]] for p in pts4] + [[p[0], y1, p[1]] for p in pts4]
SOL = [solid([g2(xp_end(9.3) , 9.3), g2(XPC, 9.3), g2(XPC, -0.1), g2(xp_end(-0.1), -0.1)], 0.0, 15.0),           # corner and return, body
       solid([g2(XS, 0.5), g2(XPC, 0.5), g2(XPC, -0.1), g2(XS, -0.1)], 15.0, 16.8),                                # parapet of the return
       solid([(-HL, -0.1), (-HL, 0.5), (g[0], 0.5), (g2(XPC, -0.1)[0], -0.1)], 15.0, 16.8)]                         # parapet of the long pan over the corner
z10 = lambda zp: xp_at_z(zp, 10.5)
HARD = [(HL, 10.5), g2(xp_at_z(10.5, 10.5), 10.5), g2(xp_end(10.5), 10.5), g2(xp_end(-2.0), -2.0), g2(xp_at_z(-2.0, -2.0), -2.0), (HL, -2.0)]
for s in (0, 1):
    de = p1['destructs'][s]; polys = de['platforms']['polys']; tpl = copy.deepcopy([q for q in polys if q['flags'] == [0, 0, 0]][0])
    def poly(pts): q = copy.deepcopy(tpl); q['verts'] = [P(p) for p in wind(pts)]; return q
    if s == 0:
        polys[:] = [poly([(HL - 2.0, 0.5), (HL - 2.0, 3.0), pz3, g]), poly([(HL, 3.0), (HL, 9.0), q9, pz3]), poly(RA), poly(RB)]
    else:
        polys += [poly([(-HL, 0.5), (-HL, 9.0), q9, g]), poly(RA), poly(RB)]
    ef = de['eflines']; rows = {}
    for e in ef:
        if abs(e['start'][0] - e['end'][0]) < 1.0: rows.setdefault(round(e['start'][2], 1), []).append(e)
    nof = lambda e: int(round(max(e['start'][0], e['end'][0]) + 0.25)); add = []
    for zr in (1.5, 2.5, 3.5):
        src = rows.get(zr) or ([] if s == 0 else [])
        if not src:                                             # damaged state: the rows near the parapet are gone on the long pan; taken from the intact state for the return
            src = [e for e in p1['destructs'][0]['eflines'] if abs(e['start'][0] - e['end'][0]) < 1.0 and round(e['start'][2], 1) == zr and not e.get('_ret')]
        cyc = {}
        for e in src: cyc.setdefault(nof(e) % 4, e)
        if s == 0:                                              # long pan rows carried on over the corner, up to 0.3 m from the parapet of the return
            nmin = min(nof(e) for e in src); xlim = g2(xp_at_z(0.5, zr), 0.5)[0] + 0.3; n = nmin - 1
            while n - 0.75 >= xlim:
                t = cyc[n % 4]; c = copy.deepcopy(t); dx = n - nof(t); c['start'][0] += dx; c['end'][0] += dx; add.append(c); n -= 1
        # rows of the return, from 0.5 m past the last row of the long pan to its end piece (or to the tower for the rows behind it)
        nhi = math.floor(xp_at_z(zr, 4.3) + 0.25); nlo = math.ceil((XS if zr < 3.0 else xp_end(zr) + 0.2) + 0.75)
        for n in range(nlo, nhi + 1):
            t = cyc[n % 4]; c = copy.deepcopy(t); a = g2(n - 0.25, zr); b = g2(n - 0.75, zr); k = t['dir'][2]
            c['start'] = [a[0], t['start'][1], a[1]]; c['end'] = [b[0], t['end'][1], b[1]]; c['dir'] = [k * ez2[0], t['dir'][1], k * ez2[1]]; c['_ret'] = 1; add.append(c)
    for e in [e for e in ef if abs(e['start'][0] - e['end'][0]) > 1.0]:        # long lines: one copy along the return
        zr = e['start'][2]; c = copy.deepcopy(e); hi = xp_at_z(zr, 9.3) - 0.16; lo = xp_end(zr) + 0.16
        a, b = (g2(hi, zr), g2(lo, zr)) if e['start'][0] > e['end'][0] else (g2(lo, zr), g2(hi, zr)); k = e['dir'][2]
        c['start'] = [a[0], e['start'][1], a[1]]; c['end'] = [b[0], e['end'][1], b[1]]; c['dir'] = [k * ez2[0], e['dir'][1], k * ez2[1]]; add.append(c)
    ef += add; P2 = [[(v[0], v[2]) for v in q['verts']] for q in polys]; off = 0
    for i, e in enumerate(ef):
        m = ((e['start'][0] + e['end'][0]) / 2, (e['start'][2] + e['end'][2]) / 2); hit = [j for j, pp in enumerate(P2) if inside(m, pp)]
        if hit: e['parent'] = hit[0]
        else: off += 1
        stem = e['name'].rsplit('line', 1)[0]; e['name'] = f'{stem}line{i + 1:02d}'
    rep[f's{s + 1}'] = dict(ef=len(ef), added=len(add), ef_off_platform=off, polys=len(polys), collision_tris_added=TC.add_solids(de, SOL))
for de in p1['destructs']:
    for e in de.get('eflines', []): e.pop('_ret', None)
    for l in de['lines']:
        if l['type'] == 5: l['verts'] = [[float(x), 0.0, float(z)] for x, z in HARD]
        if l['type'] == 26: l['verts'] = [[HL, 0.0, 5.0], [float(g2(xp_at_z(5.0, 5.0), 5.0)[0]), 0.0, 5.0]]
xs = [p[0] for p in HARD]; zs = [p[1] for p in HARD]
d['bbox'][0] = min(xs); d['bbox'][3] = max(xs); d['bbox'][2] = min(zs); d['bbox'][5] = max(zs)
for de in p1['destructs']: de['bbox'][0] = min(xs); de['bbox'][2] = min(zs); de['bbox'][5] = max(zs)
rep['winding'] = sorted({(pc['name'], si, area([(v[0], v[2]) for v in q['verts']]) * SGN > 0) for pc in d['pieces'] for si, de in enumerate(pc['destructs']) for q in (de['platforms']['polys'] if de.get('platforms') else []) if q['flags'] == [0, 0, 0]})
rep['stitched'] = TC.stitch(d); rep['partial_links'] = [TC.partial_links(d, s=s) for s in (0, 1, 2)]
open(F, 'wb').write(cs2rw.write(d)); cs2rw.read(open(F, 'rb').read())
# ---- the bridging column of the corner end (the RIGHT one: its call in the wall tech is at x = -HL with no rotation, so x_col = x + HL, z_col = z):
#      collision of the corner and of the return, hard outline around them
col = f'{fam}_bridgingcolumn{suf}_right'; FC = f'{LOT}/{col}/{col}_tech.cs2.parsed'
if os.path.exists(FC):
    c = cs2rw.read(open(FC, 'rb').read()); de = c['pieces'][0]['destructs'][0]; tc = lambda p: [p[0] + HL, p[1], p[2]]
    rep['column_right'] = dict(collision_tris_added=TC.add_solids(de, [[tc(p) for p in s_] for s_ in SOL]), bbox_before=[round(v, 2) for v in c['bbox']])
    for l in de['lines']:
        if l['type'] == 5:
            old = [(v[0], v[2]) for v in l['verts']]; rep['column_right']['hard_before'] = [(round(a, 2), round(b, 2)) for a, b in old]
            assert len(old) == 4 and abs(old[1][0]) < 0.01 and abs(old[2][0]) < 0.01, old            # (x>0, z court), (0, 10.5), (0, -2), (x>0, z outer)
            hc = [old[0]] + [(x + HL, z) for x, z in HARD[1:5]] + [old[3]]; l['verts'] = [[float(x), 0.0, float(z)] for x, z in hc]
            rep['column_right']['hard_after'] = [(round(a, 2), round(b, 2)) for a, b in hc]
    xs = [p[0] for p in hc]; zs = [p[1] for p in hc]
    c['bbox'][0] = min(xs); c['bbox'][3] = max(c['bbox'][3], max(xs)); c['bbox'][2] = min(c['bbox'][2], min(zs)); c['bbox'][5] = max(c['bbox'][5], max(zs)); c['bbox'][4] = max(c['bbox'][4], 16.8)
    if len(de['bbox']) == len(c['bbox']): de['bbox'][:] = c['bbox'][:]
    rep['column_right']['bbox_after'] = [round(v, 2) for v in c['bbox']]
    open(FC, 'wb').write(cs2rw.write(c)); cs2rw.read(open(FC, 'rb').read())
import json; print(json.dumps(rep, indent=1, default=str))

# -*- coding: utf-8 -*-
"""18 Dec 2026: tech file of the terre-plein straight wall (author: same behaviour as the low walls, ground then wall with docking and EF lines,
as high as the straight wall). Starts from the tech made by tech_cit_mur.py (kit straight wall, EF lines and parapet unchanged: same merlons) and changes:
- intact and damaged walkway platforms: flags [0,1,0] (ground platforms, as every platform of eastern_fort_small_wall_straight); court edge 9.0 -> 9.3
  (edge of our ground); plus the ramp down to the court, z 9.3 -> 18.3, y 15 -> 11 (geometry of cit_mur.py), split at x -8 / 8 like the kit polygons;
- hard outline and nogo: like the low wall, a strip over the parapet and the front only (vanilla: hard01 from 0.4 m outside the parapet to 0.62 m
  inside the ground platform); here z -2.0 (foot of the battered face, same value as the kit straight wall) to 1.2; ground_ad moved from z 5.0 (kit straight
  wall) to 0.5, 0.1 m in front of the edge of the ground platform as on the low wall (-2.5 for an edge at -2.4);
- destroyed state: the 23 platforms of the kit mound are replaced by the scree actually modelled: a plane at 40.8 deg from y 14.85 at z 9.3 down to
  y -6 at z -15.0 (floor of the slope outside), in three bands, and the earth bank behind (14.85 at z 9.3 -> 10.85 at z 18.3), x within 9.6 m of the
  centre like m6b; the two columns: the same planes over their 4 m.
Nothing here is tested in game. usage: python3 tech_terreplein.py <lot folder>"""
import sys, os, math, copy
sys.path.insert(0, '/root/w'); import cs2rw
LOT = sys.argv[1]; K = 'jerusalem_fort_straight_terreplein'; T = f'{LOT}/{K}/{K}_tech.cs2.parsed'
d = cs2rw.read(open(T, 'rb').read())
ZT, YT, DEG, FLOOR = 9.3, 14.85, 40.8, -6.0; TG = math.tan(math.radians(DEG)); ZF = ZT - (YT - FLOOR) / TG
def scree_y(z): return max(FLOOR, YT - (ZT - z) * TG) if z <= ZT else YT - (z - ZT) * 4.0 / 9.0
def quad(x0, x1, z0, z1):
    v = [[x0, scree_y(z0), z0], [x1, scree_y(z0), z0], [x1, scree_y(z1), z1], [x0, scree_y(z1), z1]]
    a = [v[1][i] - v[0][i] for i in range(3)]; b = [v[3][i] - v[0][i] for i in range(3)]
    n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; l = math.sqrt(sum(c * c for c in n)); n = [c / l for c in n]
    if n[1] < 0: n = [-c for c in n]; v = v[::-1]
    return dict(normal=n, verts=v, flags=[0, 1, 0])
BANDS = [(ZF, -2.1), (-2.1, 4.0), (4.0, ZT), (ZT, ZT + 9.0)]
def ramp(x0, x1):          # 19 Dec evening: rounded ramp, 4 bands following s(t) = (1 - cos(pi t)) / 2 like cit_mur.py
    out = []; NR = 4; s_ = lambda t: (1 - math.cos(math.pi * t)) / 2
    for xa, xb in x0:
        for i in range(NR):
            t0, t1 = i / NR, (i + 1) / NR; z0, z1 = 9.3 + 9.0 * t0, 9.3 + 9.0 * t1; y0, y1 = 15.0 - 4.0 * s_(t0), 15.0 - 4.0 * s_(t1)
            a = [[xa, y1, z1], [xb, y1, z1], [xb, y0, z0], [xa, y0, z0]]   # 31 Dec: this order winds UP (Newell normal y > 0); the first order wound down and units fell on the ramp in game
            dz, dy = z1 - z0, y0 - y1; l = math.hypot(dz, dy)
            out.append(dict(normal=[0.0, dz / l, dy / l], verts=a, flags=[0, 1, 0]))
    return out

# 19 Dec (v2, author): stone platform at 15 m from the parapet to z ZP (4.6), a short slope ZP -> ZP + 0.4 down MARCHE (0.3, the retaining step and its
# coping), then the ground at 15 - MARCHE to the court face (9.3), then the ramp, also MARCHE lower (14.7 -> 10.7). Platforms are clipped by z planes.
ZP, MARCHE = 4.6, 0.3
def y_sol(z): return 15.0 if z <= ZP else (15.0 - MARCHE * (z - ZP) / 0.4 if z <= ZP + 0.4 else 15.0 - MARCHE)
def clip(vs, z0, z1):
    for zc, keep_above in ((z0, True), (z1, False)):
        out = []
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]; ina = (a[2] >= zc) if keep_above else (a[2] <= zc); inb = (b[2] >= zc) if keep_above else (b[2] <= zc)
            if ina: out.append(a)
            if ina != inb:
                t = (zc - a[2]) / (b[2] - a[2]); out.append([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), zc])
        vs = out
        if len(vs) < 3: return []
    return vs
def mkpoly(vs, flags):
    a = [vs[1][i] - vs[0][i] for i in range(3)]; b = [vs[2][i] - vs[0][i] for i in range(3)]
    n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; l = math.sqrt(sum(c * c for c in n)) or 1.0; n = [c / l for c in n]
    if n[1] < 0: n = [-c for c in n]; vs = vs[::-1]
    return dict(normal=n, verts=vs, flags=list(flags))
def bandes(ds):
    new = []; k = 0
    for q in ds['platforms']['polys']:
        v = q['verts']
        if all(abs(p[1] - 15.0) < 0.01 for p in v) and max(p[2] for p in v) > ZP:
            for z0, z1 in ((-99.0, ZP), (ZP, ZP + 0.4), (ZP + 0.4, 99.0)):
                c = clip([list(p) for p in v], z0, z1)
                if c and abs(max(p[2] for p in c) - min(p[2] for p in c)) > 1e-3:
                    for p in c: p[1] = y_sol(p[2])
                    new.append(mkpoly(c, q['flags'])); k += 1
        elif min(p[2] for p in v) >= 9.29 and all(10.9 < p[1] < 15.01 for p in v):          # ramp
            for p in v: p[1] -= MARCHE
            new.append(q); k += 1
        else: new.append(q)
    ds['platforms']['polys'] = new; return k
rep = []
for pc in d['pieces']:
    for ds in pc['destructs']:
        nm = ds.get('name', '') or ''
        pl = ds.get('platforms')
        if not pl: continue
        if pc['name'] == 'piece01' and len(pc['destructs']) == 3 and ds is pc['destructs'][2]:
            pl['polys'] = [quad(-9.6, 9.6, z0, z1) for z0, z1 in BANDS]; ds['bbox'][1] = FLOOR; ds['bbox'][4] = max(ds['bbox'][4], YT); ds['bbox'][2] = min(ds['bbox'][2], ZF); ds['bbox'][5] = max(ds['bbox'][5], 18.3)
            rep.append(('destroyed', len(pl['polys']))); continue
        n15 = 0
        for q in pl['polys']:
            if all(abs(v[1] - 15.0) < 0.01 for v in q['verts']):
                q['flags'] = [0, 1, 0]; n15 += 1
                for v in q['verts']:
                    if abs(v[2] - 9.0) < 0.01: v[2] = 9.3
        if pc['name'] == 'piece01' and n15:
            pl['polys'] += ramp([(-10.0, -8.0), (-8.0, 8.0), (8.0, 10.0)], None); ds['bbox'][5] = max(ds['bbox'][5], 18.3)
        for q in pl['polys']:                          # damaged state: the kit heap platforms at the foot follow the slope outside (destr2.sol_pente: 0 at z -2.1, 0.4 m down per metre outward, -6 at most)
            if all(v[2] < -2.0 for v in q['verts']) and all(abs(v[1]) < 3.0 for v in q['verts']):
                for v in q['verts']: v[1] += max(-6.0, -0.4 * max(0.0, -2.1 - v[2]))
                a = [q['verts'][1][i] - q['verts'][0][i] for i in range(3)]; b = [q['verts'][2][i] - q['verts'][0][i] for i in range(3)]
                n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; l_ = math.sqrt(sum(c * c for c in n)); n = [c / l_ for c in n]
                q['normal'] = n if n[1] > 0 else [-c for c in n]
                if n[1] < 0: q['verts'] = q['verts'][::-1]
                ds['bbox'][1] = min(ds['bbox'][1], min(v[1] for v in q['verts']))
        for l in ds.get('lines', []):
            if l['name'].endswith('hard01'): l['verts'] = [[10.0, 0.0, 1.2], [-10.0, 0.0, 1.2], [-10.0, 0.0, -2.0], [10.0, 0.0, -2.0]]
            if l['name'].endswith('ground_ad'): l['verts'] = [[-10.0, 0.0, 0.5], [10.0, 0.0, 0.5]]
        for ring in ds.get('nogo', []):
            for q in ring: q[0][1] = 1.2 if q[0][1] > 0 else -2.0
        nb = bandes(ds)
        rep.append((pc['name'], n15, nb, len(pl['polys'])))
d['bbox'][5] = max(d['bbox'][5], 18.3); d['bbox'][1] = min(d['bbox'][1], FLOOR); d['bbox'][2] = min(d['bbox'][2], ZF)
open(T, 'wb').write(cs2rw.write(d)); print('TECH', T, rep)
# columns: destroyed state (piece01_destruct02) = the same scree over the column's 4 m (column x 0..4.02, as the m6b columns)
for side in ('right', 'left'):
    C = f'{LOT}/jerusalem_fort_bridgingcolumn_terreplein_{side}/jerusalem_fort_bridgingcolumn_terreplein_{side}_tech.cs2.parsed'
    c = cs2rw.read(open(C, 'rb').read()); ds = c['pieces'][0]['destructs'][1]
    ds['platforms']['polys'] = [quad(0.0, 4.02, z0, z1) for z0, z1 in BANDS]
    print('colonne', side, 'bandes intact', bandes(c['pieces'][0]['destructs'][0]))
    ds['bbox'][1] = FLOOR; ds['bbox'][4] = max(ds['bbox'][4], YT); ds['bbox'][2] = min(ds['bbox'][2], ZF); ds['bbox'][5] = max(ds['bbox'][5], 18.3)
    open(C, 'wb').write(cs2rw.write(c)); print('TECH', C.split('/')[-1], len(ds['platforms']['polys']))

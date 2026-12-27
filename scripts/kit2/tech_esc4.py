# -*- coding: utf-8 -*-
"""27 Dec 2026. Tech file of a kit stair wall with the 4 m stair along the wall (cfg esc4), three states.
Base: the INSTALLED tech of jerusalem_fort_straight (or straight_toit when cfg toit), read from esc4_27/ref. Changes on piece01:
- states 1 and 2 (the stair is whole in both, measured): walkway polygon split at x 5 and 9.7 on its city edge, landing + five flight polygons with NORMAL flags
  (the test piece climbed in game on 26 Dec), closed hard outline to z 14.8 with the two foot corners, stair solids added to the collision, the action 0 line of the city
  edge stops 0.4 m before the landing, fire lists rebuilt on the new collision mesh;
- ground platforms of state 2 and the platforms of state 3 re-seated on the new models (top height read in the rigid models);
- state 3 calls the two bridging columns of this key.
usage: KIT=<kit> python3 tech_esc4.py <folder of the key's files> <output tech path>"""
import sys, os, copy, math, json, struct, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, tech_common as TC, kit2_cfg as CF, hprobe
K = CF.KEY; SRC, OUT = sys.argv[1], sys.argv[2]; REF = '/root/w/geo/kit2/esc4_27/ref/'
base = 'crusader_jerusalem_fort_straight' + ('_toit' if CF.CFG['toit'] else '')
d = cs2rw.read(open(f'{REF}{base}/{base}_tech.cs2.parsed', 'rb').read()); p1 = d['pieces'][0]; assert p1['name'] == 'piece01'
WY, FOUND, CI, RT, RH, MTOP = 15.0, -2.0, 9.3, 0.3, 1.0, 16.8
XF, XT, XE, Z0, Z1 = -10.0, 5.0, 9.7, 10.5, 14.5; ZF = Z1 + RT
def area(pts): return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
def eq(a, b): return abs(a - b) < 0.02
rep = dict(key=K, base=base)
for si in (0, 1):
    de = p1['destructs'][si]; P = de['platforms']['polys']
    w = next(q for q in P if any(eq(v[0], -10) and eq(v[2], 9) for v in q['verts']) and any(eq(v[0], 10) and eq(v[2], 9) for v in q['verts']))
    tpl = copy.deepcopy(w); SGN = 1 if area([(v[0], v[2]) for v in tpl['verts']]) > 0 else -1
    def poly(pts):
        pts = list(pts)
        if area([(p[0], p[2]) for p in pts]) * SGN < 0: pts = pts[::-1]
        q = copy.deepcopy(tpl); q['flags'] = [0, 0, 0]; q['verts'] = [[float(c) for c in p] for p in pts]; a, b, c = q['verts'][:3]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.sqrt(sum(t * t for t in n)); n = [t / L for t in n]
        if n[1] < 0: n = [-t for t in n]
        q['normal'] = n; return q
    V = w['verts']; n = len(V); ins = None
    for i in range(n):          # the city edge (-10, 9) -> (10, 9), in whichever direction it runs
        a, b = V[i], V[(i + 1) % n]
        if eq(a[2], 9) and eq(b[2], 9) and eq(abs(a[0]), 10) and eq(abs(b[0]), 10):
            mid = [[XT, WY, 9.0], [XE, WY, 9.0]] if a[0] < b[0] else [[XE, WY, 9.0], [XT, WY, 9.0]]; ins = (i, mid)
    assert ins; i, mid = ins; w['verts'] = V[:i + 1] + mid + V[i + 1:]
    PS = poly([(XT, WY, 9.0), (XE, WY, 9.0), (XE, WY, Z1), (XT, WY, Z1), (XT, WY, Z0)]); NF = 5; FL = []
    for j in range(NF):
        x0 = XT + (XF - XT) * j / NF; x1 = XT + (XF - XT) * (j + 1) / NF; y0 = WY * (1 - j / NF); y1 = WY * (1 - (j + 1) / NF); FL.append(poly([(x0, y0, Z0), (x0, y0, Z1), (x1, y1, Z1), (x1, y1, Z0)]))
    gi = next((k for k, q in enumerate(P) if q['flags'] != [0, 0, 0]), len(P)); de['platforms']['polys'] = P[:gi] + [PS] + FL + P[gi:]          # normal platforms first, ground ones after (as the base)
    OUTL = [(-10.0, -2.0), (10.0, -2.0), (10.0, ZF), (-10.0, ZF), (-10.0, Z1), (-10.0, Z0)]
    hl = next(l for l in de['lines'] if l['type'] == 5); old = [(v[0], v[2]) for v in hl['verts']]
    if area(OUTL) * area(old) < 0: OUTL = OUTL[::-1]
    hl['verts'] = [[float(x), 0.0, float(z)] for x, z in OUTL]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in OUTL]]
    def pr(q, y0, y1): y1 = y1 if isinstance(y1, (list, tuple)) else [y1] * 4; return [[x, y0, z] for x, z in q] + [[x, y1[k], z] for k, (x, z) in enumerate(q)]
    def R(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    SOL = [pr(R(XF, XT, CI, Z1), FOUND, [0.0, WY, WY, 0.0]), pr(R(XT, 10, CI, Z1), FOUND, WY), pr(R(XF, XT, Z1, ZF), FOUND, [RH, WY + RH, WY + RH, RH]), pr(R(XT, 10, Z1, ZF), FOUND, WY + RH), pr(R(XE, 10, CI, Z1), WY, WY + RH)]
    nb = len(de['collision']['faces']); TC.add_solids(de, SOL)
    for e in de['eflines']:
        if e['action'] == 0 and eq(e['start'][2], 8.5) and eq(e['end'][2], 8.5):
            for q in (e['start'], e['end']):
                if q[0] > XT - 0.4: q[0] = XT - 0.4
            rep.setdefault('ef_action0', []).append([round(v, 2) for v in e['start'] + e['end']])
    col = de['collision']; Vc = col['verts']
    for key in ('vfx', 'vfx2'):
        ems = de.get(key) or []
        if not ems: de[key + '_att'] = []; continue
        Ls = [[] for _ in ems]
        for fi, fc in enumerate(col['faces']):
            a, b, cc = struct.unpack_from('<3I', fc, 5); cx = [(Vc[a][j] + Vc[b][j] + Vc[cc][j]) / 3 for j in range(3)]
            Ls[min(range(len(ems)), key=lambda e_: sum((ems[e_]['m'][12 + j] - cx[j]) ** 2 for j in range(3)))].append(fi)
        de[key + '_att'] = Ls
    if len(de['bbox']) == 6: de['bbox'][5] = max(de['bbox'][5], ZF); de['bbox'][3] = max(de['bbox'][3], 10.0)
    rep['s%d' % (si + 1)] = dict(platforms=len(de['platforms']['polys']), collision_faces=(nb, len(col['faces'])), ef=len(de['eflines']))
# ground platforms of state 2 and all platforms of state 3: seated on the models of this wall
def seat(de, path, only_ground):
    H = hprobe.Top(path); out = []; far = []
    for q in de['platforms']['polys']:
        if only_ground and q['flags'] == [0, 0, 0]: continue
        for v in q['verts']:
            h = H(v[0], v[2])
            if h is None: h = H(v[0] * 0.98, v[2] * 0.98)
            if h is not None and abs(h - v[1]) <= 2.5: out.append(abs(v[1] - h)); v[1] = float(h)          # a standing block or a wall face next to the point is not the floor
            elif h is not None: far.append((round(v[0], 1), round(v[2], 1), round(v[1], 2), round(h, 2)))
        a, b, c = q['verts'][:3]; u = [b[i] - a[i] for i in range(3)]; w_ = [c[i] - a[i] for i in range(3)]; n = [u[1] * w_[2] - u[2] * w_[1], u[2] * w_[0] - u[0] * w_[2], u[0] * w_[1] - u[1] * w_[0]]; L = math.sqrt(sum(t * t for t in n)) or 1.0; n = [t / L for t in n]
        if n[1] < 0: n = [-t for t in n]
        q['normal'] = n
    return dict(kept_as_base=far, points=len(out), moved_max=round(max(out), 2) if out else 0, moved_mean=round(sum(out) / len(out), 2) if out else 0)
rep['seat_s2'] = seat(p1['destructs'][1], f'{SRC}/{K}_piece01_destruct02.rigid_model_v2', True)
rep['seat_s3'] = seat(p1['destructs'][2], f'{SRC}/{K}_piece01_destruct03.rigid_model_v2', False)
fam, suf = CF.fam_suf(K); refs = []
for pc in d['pieces']:
    for ds in pc['destructs']:
        for fr in ds.get('file_refs') or []:
            side = 'right' if fr['file'].endswith('right') else 'left'; new = f'{fam}_bridgingcolumn{suf}_{side}'; fr['key'] = fr['key'].replace(fr['file'], new); fr['file'] = new; refs.append(new)
rep['file_refs'] = refs; d['bbox'][5] = max(d['bbox'][5], ZF)
open(OUT, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(OUT, 'rb').read()); assert cs2rw.write(r) == open(OUT, 'rb').read()
# ---- checks on the file as re-read
def edges(q): v = q['verts']; return [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
def shared(q1, q2): return sum(1 for a, b_ in edges(q1) for c_, e_ in edges(q2) if max(abs(a[i] - e_[i]) for i in range(3)) < 0.0141 and max(abs(b_[i] - c_[i]) for i in range(3)) < 0.0141)
for si in (0, 1):
    de = r['pieces'][0]['destructs'][si]; P = [q for q in de['platforms']['polys'] if q['flags'] == [0, 0, 0]]; OL = [(v[0], v[2]) for v in next(l for l in de['lines'] if l['type'] == 5)['verts']]; n = len(OL)
    w = next(q for q in P if any(eq(v[0], XT) and eq(v[2], 9) for v in q['verts']) and len(q['verts']) >= 6); st = [q for q in P if max(v[2] for v in q['verts']) > 9.5]
    ch = [w] + st; sh = [shared(ch[i], ch[i + 1]) for i in range(len(ch) - 1)]
    foot = [(a, b_) for a, b_ in edges(st[-1]) if abs(a[1]) < 1e-6 and abs(b_[1]) < 1e-6]
    def on_outline(e0, e1): return any((math.hypot(OL[j][0] - a[0], OL[j][1] - a[1]) <= 0.0141 and math.hypot(OL[(j + 1) % n][0] - b_[0], OL[(j + 1) % n][1] - b_[1]) <= 0.0141) for j in range(n) for a, b_ in ((e0, e1), (e1, e0)))
    planar = sum(all(abs(sum(q['normal'][i] * (v[i] - q['verts'][0][i]) for i in range(3))) < 1e-3 for v in q['verts']) for q in de['platforms']['polys'])
    nf = len(de['collision']['faces']); bad = sum(1 for key in ('vfx_att', 'vfx2_att') for l in (de.get(key) or []) for x in l if x >= nf)
    H = hprobe.Top(f'{SRC}/{K}_piece01_destruct0{si + 1}.rigid_model_v2', skip=('BOIS', 'bois')) if os.path.exists(f'{SRC}/{K}_piece01_destruct0{si + 1}.rigid_model_v2') else None
    gap = []
    if H:
        for q in st:
            vs = q['verts']; cx = [sum(v[i] for v in vs) / len(vs) for i in range(3)]; nrm = q['normal']
            for t in (0.25, 0.5, 0.75):
                for v in vs:
                    x = cx[0] + (v[0] - cx[0]) * t; z = cx[2] + (v[2] - cx[2]) * t; y = vs[0][1] - (nrm[0] * (x - vs[0][0]) + nrm[2] * (z - vs[0][2])) / nrm[1]; h = H(x, z)
                    if h is not None: gap.append(h - y)
    rep['check_s%d' % (si + 1)] = dict(shared_chain=sh, foot_on_outline=[on_outline((a[0], a[2]), (b_[0], b_[2])) for a, b_ in foot], planar='%d/%d' % (planar, len(de['platforms']['polys'])), fire_outside=bad, fire_lists=[len(l) for l in de.get('vfx_att') or []],
                                    stair_floor_minus_platform=(round(min(gap), 2), round(max(gap), 2)) if gap else None, slopes=[round(math.degrees(math.acos(q['normal'][1])), 1) for q in st[1:]])
    assert all(x == 1 for x in sh) and len(foot) == 1 and all(rep['check_s%d' % (si + 1)]['foot_on_outline']) and bad == 0 and planar == len(de['platforms']['polys'])
print('TECH_ESC4', json.dumps(rep)); json.dump(rep, open(OUT.replace('_tech.cs2.parsed', '_tech_rapport.json'), 'w'), indent=1)

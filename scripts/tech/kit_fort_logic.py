# -*- coding: utf-8 -*-
"""Logique (.cs2.parsed v13) de la tour traversante, de la tour-porte et de la porte de Damas du kit de l'enceinte.
Repere du kit = repere vanilla : x le long du mur, exterieur vers -z, chemin de ronde y 15 (z 0,5..9), bouts 2 x 2,5 m.
Sources : gabarit d'eastern_fort_straight (lignes de tir, contour, ground_ad, bouts) et d'eastern_fort_gateway_e (vantaux piece02,
huile piece05) relus dans nos fichiers ; dimensions des modeles mesurees (kit_fort_mesures dans le doc 18).
Niveaux : destruct01 (intact). Les niveaux endommage / detruit sont ajoutes par l'etape destruction."""
import sys, os, json, math, copy, struct
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/cit')
import cs2rw
exec(open('/root/w/cit/citadel_fort_geom.py').read())
SRC = '/mnt/user-data/uploads/attila modding/jerusalem_remparts/'
OUT = '/root/w/kit_logic'; os.makedirs(OUT, exist_ok=True)
NONE = 4294967295; IDENT = [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0]
ST = cs2rw.read(open(SRC + 'jerusalem_wall_straight/jerusalem_wall_straight_tech.cs2.parsed', 'rb').read())
GW = cs2rw.read(open(SRC + 'jerusalem_wall_gateway/jerusalem_wall_gateway_tech.cs2.parsed', 'rb').read())
SD = cs2rw.read(open(SRC + 'jerusalem_wall_straight_stairs_door/jerusalem_wall_straight_stairs_door_tech.cs2.parsed', 'rb').read())
L3 = lambda p, y: [float(p[0]), float(y), float(p[1])]
WY = 15.0

def poly_normal(vs):
    nx = ny = nz = 0.0
    for i in range(len(vs)):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0; n = [nx / l, ny / l, nz / l]
    return n if n[1] >= 0 else [-n[0], -n[1], -n[2]]

def platform(ring2, y=WY):
    r = cw(ring2); v = [L3(p, y) for p in r]
    return {'normal': poly_normal(v), 'verts': v, 'flags': [0, 0, 0]}

def inside(p, ring, eps=0.02):
    x, z = p; r = ring; ins = False
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        ab = (b[0] - a[0], b[1] - a[1]); L2_ = ab[0] ** 2 + ab[1] ** 2
        if L2_ > 1e-12:
            t = max(0, min(1, ((x - a[0]) * ab[0] + (z - a[1]) * ab[1]) / L2_))
            if math.dist(p, (a[0] + ab[0] * t, a[1] + ab[1] * t)) < eps: return True
        if (a[1] > z) != (b[1] > z):
            xi = a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < xi: ins = not ins
    return ins

def parent(p3, rings):
    for i, r in enumerate(rings):
        if inside((p3[0], p3[2]), r) and abs(p3[1] - WY) < 0.6: return i
    return None

def efl_tile(half, rings, keep=lambda e: True):
    """lignes de tir de piece01 d'eastern_fort_straight repetees tous les 20 m sur [-half, half] ; gardees si sur une plateforme"""
    src = ST['pieces'][0]['destructs'][0]['eflines']; out = []
    n = int(round(half * 2 / 20))
    for k in range(n):
        dx = -half + 10 + 20 * k
        for e in src:
            s = [e['start'][0] + dx, e['start'][1], e['start'][2]]; t = [e['end'][0] + dx, e['end'][1], e['end'][2]]
            if e['action'] == 0:                      # LowWall : decoupee sur les plateformes ensuite
                out.append((0, s, t, e['dir'])); continue
            if not keep(e): continue
            out.append((e['action'], s, t, e['dir']))
    res = []
    for a, s, t, d in out:
        if a == 0:   # LowWall z 8,5 : un morceau par plateforme traversee
            for r in rings:
                xs = [p[0] for p in r]; zs = [p[1] for p in r]
                if min(zs) - 1e-3 <= s[2] <= max(zs) + 1e-3:
                    x0, x1 = max(min(s[0], t[0]), min(xs)), min(max(s[0], t[0]), max(xs))
                    if x1 - x0 > 1.0:
                        aa, bb = [x0 + 0.16, WY, s[2]], [x1 - 0.16, WY, s[2]]
                        if parent(aa, rings) is not None and parent(bb, rings) is not None: res.append((0, aa, bb, d))
            continue
        mid = [(s[i] + t[i]) / 2 for i in range(3)]
        if all(parent(q, rings) is not None for q in (s, t, mid)): res.append((a, s, t, d))
    return res

def efls(lines, rings, dn):
    return [{'name': f'EFline_{dn}_line{i + 1:02d}', 'action': a, 'start': s, 'end': t, 'dir': list(d), 'parent': parent([(s[0] + t[0]) / 2, WY, (s[2] + t[2]) / 2], rings)}
            for i, (a, s, t, d) in enumerate(lines)]

NODE = [0]
def coll(boxes, name):
    """boites (x0, x1, z0, z1, y0, y1) ou prismes ('poly', [(x, z)...] convexe, y0, y1)"""
    h = Hull()
    for e in boxes:
        if e[0] == 'poly': h.prism(cw(e[1]), e[2], e[3], L3)
        else:
            (x0, x1, z0, z1, y0, y1) = e; h.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, L3)
    NODE[0] += 1; c, opened = h.encode(name, NODE[0]); return c

def level(name, idx, collision, lines, nogo, rings, bbox, eflines, pipes=(), emitters=(), gates=(), frefs=()):
    return {'name': name, 'index': idx, 'collision': collision, 'windows': 0, 'doors': 0, 'gates': list(gates), 'lines': lines,
            'pipes': list(pipes), 'nogo': nogo, 'platforms': {'polys': [platform(r) for r in rings], 'parent': NONE}, 'bbox': bbox,
            'cannons': 0, 'arrow_emitters': list(emitters), 'docking': 0, 'soft': [], 'vfx_emitters': [], 'file_refs': list(frefs),
            'eflines': eflines, 'docking_lines': [], 'vfx': [], 'vfx2': [], 'vfx_att': [], 'vfx2_att': []}

def hard_line(name, ring): return {'name': name, 'verts': [[float(x), 0.0, float(z)] for x, z in cw(ring)], 'type': 5}
def nogo_of(ring): return [([float(x), float(z)], 2) for x, z in cw(ring)]

def emitter(name, x, y, z, ox, oz):
    """matrice comme eastern_fort_tower_c : X = (-oY, 0, oX)... axe Y du noeud = direction de tir horizontale (ox, oz), Z = haut"""
    return {'name': name, 'm': [-oz, 0.0, ox, 0.0, ox, 0.0, oz, 0.0, 0.0, 1.0, 0.0, 0.0, x, y, z, 1.0]}

def cap_piece(name, x0, x1, efl_src_piece):
    """bout 2 x 2,5 m (z 0,5..3) comme piece02/03 d'eastern_fort_straight, decale en x"""
    src = next(p for p in ST['pieces'] if p['name'] == efl_src_piece)
    vx = [v[0] for v in src['destructs'][0]['platforms']['polys'][0]['verts']]; sx0, sx1 = min(vx), max(vx)
    lo, hi = min(x0, x1), max(x0, x1); dx = (lo + hi) / 2 - (sx0 + sx1) / 2
    pc = copy.deepcopy(src); pc['name'] = name
    for de in pc['destructs']:
        de['name'] = de['name'].replace(efl_src_piece, name)
        for p in de['platforms']['polys']:
            for v in p['verts']: v[0] = lo if abs(v[0] - sx0) < abs(v[0] - sx1) else hi   # sommets exacts sur la grille du kit
        for e in de['eflines']:
            e['name'] = e['name'].replace(efl_src_piece, name); e['start'][0] += dx; e['end'][0] += dx
        de['collision']['name'] = de['collision']['name'].replace(efl_src_piece, name)
        for v in de['collision']['verts']: v[0] += dx
        de['bbox'][0] += dx; de['bbox'][3] += dx
    pc['parent'] = 0
    return pc

def walls_profile_boxes(x0, x1, zin=9.3):
    """mur de l'enceinte (gabarit vanilla) entre x0 et x1 : talus, courtine, parapet"""
    return [(x0, x1, -2.0, -0.1, 0.0, 2.5), (x0, x1, -0.1, zin, 0.0, WY), (x0, x1, -0.1, 0.6, WY, 16.8)]

def build(key, B):
    NODE[0] = 0
    rings = B['rings']; dn = 'piece01_destruct01'
    lines = [hard_line(f'{dn}_{n}', r) for n, r in B['hard']] + [{'name': f'{dn}_ground_ad', 'verts': [L3(p, 0.0) for p in B['ground_ad']], 'type': 26}]
    nogo = [nogo_of(r) for _, r in B['hard']]
    raw = efl_tile(B['half'], rings)
    if 'efl_keep' in B: raw = [l for l in raw if B['efl_keep'](*l)]
    E = efls(raw, rings, dn)
    pts = [v for r in rings for v in [L3(p, WY) for p in r]]
    bb = [-B['half'], 0.0, B['zmin'], B['half'], B['ymax'], B['zmax']]
    emit = [emitter(f'{dn}_arrow_emitter{i + 1:02d}', *e) for i, e in enumerate(B.get('emitters', []))]
    pipes = [{'name': f'{dn}_pipe_wall_door{i + 1:02d}', 'verts': [list(v) for v in pv], 'type': 30} for i, pv in enumerate(B.get('pipes', []))]
    p1 = {'name': 'piece01', 'placement': {'name': '', 'm': IDENT[:]}, 'parent': NONE, 'reserved': 0,
          'destructs': [level(dn, 0, coll(B['coll'], f'{dn}_collision3d'), lines, nogo, rings, bb, E, pipes, emit)]}
    pieces = [p1]
    for pn, (a, b, srcp) in B['caps'].items(): pieces.append(cap_piece(pn, a, b, srcp))
    for extra in B.get('extra', []): pieces.append(extra)
    for pc in pieces:          # niveau intact seulement (destruction : etape suivante)
        pc['destructs'] = [d for d in pc['destructs'] if d['index'] == 0]
    allbb = bb[:]
    for pc in pieces[1:]:
        for d in pc['destructs']:
            allbb = [min(allbb[0], d['bbox'][0]), min(allbb[1], d['bbox'][1]), min(allbb[2], d['bbox'][2]), max(allbb[3], d['bbox'][3]), max(allbb[4], d['bbox'][4]), max(allbb[5], d['bbox'][5])]
    fx, fy, fz = B['flag']
    d = {'version': 13, 'bbox': allbb, 'flag': {'name': 'flag', 'm': IDENT[:12] + [fx, fy, fz, 1.0]}, 'reserved': 0, 'pieces': pieces}
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
    os.makedirs(f'{OUT}/{key}', exist_ok=True)
    open(f'{OUT}/{key}/{key}_tech.cs2.parsed', 'wb').write(b)
    zx = ['<?xml version="1.0" encoding="utf-8"?>', '<regions>', '    <zone_regions>']
    for i, (_, r) in enumerate(B['hard']):
        zx.append(f'        <region name="region_zone{i + 1:02d}">')
        for x, z in cw(r): zx.append(f'            <point x="{x:.4f}" y="0.0" z="{z:.4f}"/>')
        zx.append('        </region>')
    zx += ['    </zone_regions>', '    <go_regions/>', '    <no_go_regions/>', '</regions>']
    open(f'{OUT}/{key}/{key}_zone_tech.xml', 'w').write('\n'.join(zx) + '\n')
    return d, E

# ---------------------------------------------------------------- tour traversante (20 m)
def ring(*p): return list(p)
T_RINGS = [ring((-10, 3), (-8, 3), (-8, 9), (-10, 9)),
           ring((-8, 0.5), (-6, 0.5), (-6, 2), (-6, 7), (-6, 9), (-8, 9), (-8, 3)),
           ring((-6, 2), (6, 2), (6, 7), (-6, 7)),
           ring((6, 0.5), (8, 0.5), (8, 3), (8, 9), (6, 9), (6, 7), (6, 2)),
           ring((8, 3), (10, 3), (10, 9), (8, 9))]
pipe_src = SD['pieces'][0]['destructs'][0]['pipes']
def tower_pipes():
    """6 tuyaux WallDoorTeleport (forme vanilla _with_doors_a, reprise de notre escalier a porte) : du sol derriere la tour
    (z 14,9, porte au pied) vers le passage (y 15, z 6,5)"""
    out = []
    for i, p in enumerate(pipe_src):
        v = p['verts']; dx = -1.25 + 0.5 * i          # departs x -1,25..1,25 tous les 0,5 m
        out.append([[dx, 0.0, 14.9], [dx, 0.5, 14.4], [v[2][0] - 5.25, WY, 6.5], [v[3][0] - 5.25, WY, 6.5]])
    return out
TOWER = dict(half=10.0, rings=T_RINGS, zmin=-5.72, zmax=14.4, ymax=26.5,
    hard=[('hard01', ring((-10, -2.0), (-6.6, -2.0), (-6.6, -5.1), (6.6, -5.1), (6.6, -2.0), (10, -2.0), (10, 10.5), (6.6, 10.5), (6.6, 14.4), (-6.6, 14.4), (-6.6, 10.5), (-10, 10.5)))],
    ground_ad=[(-10, 5.0), (10, 5.0)],
    coll=walls_profile_boxes(-8, -6) + walls_profile_boxes(6, 8) + [(-10, -8, -2.0, 9.3, 0.0, 11.0), (8, 10, -2.0, 9.3, 0.0, 11.0), (-10, -8, 3.0, 9.3, 11.0, WY), (8, 10, 3.0, 9.3, 11.0, WY),
          (-6.6, 6.6, -5.1, 14.4, 0.0, 2.5), (-6, 6, -4.5, 13.8, 2.5, WY), (-6, 6, -4.5, 2.0, WY, 24.0), (-6, 6, 7.0, 13.8, WY, 24.0), (-6, 6, 2.0, 7.0, 21.0, 24.0)],
    caps={'piece02': (-10, -8, 'piece02'), 'piece03': (8, 10, 'piece03')},
    emitters=[(-3.5, 19.2, -4.5, 0, -1), (0, 19.2, -4.5, 0, -1), (3.5, 19.2, -4.5, 0, -1), (-6, 19.2, -2.0, -1, 0), (6, 19.2, -2.0, 1, 0),
              (-6, 19.2, 10.5, -1, 0), (6, 19.2, 10.5, 1, 0), (0, 19.2, 13.8, 0, 1)],
    pipes=tower_pipes(), flag=(0.0, 26.5 + 1.3, 4.65))

# ---------------------------------------------------------------- portes : pieces vanilla (vantaux piece02, huile piece05)
def gate_extra(): return [copy.deepcopy(p) for p in GW['pieces'] if p['name'] in ('piece02', 'piece05')]

def gate_rings(half, tx, back=5.4):
    """bouts z 3..9 + bande derriere le massif z back..9 ; courtines de raccord z 0,5..9 si tx < half - 2"""
    e = half - 2.0; R_ = [ring((-half, 3), (-e, 3), (-e, 9), (-half, 9)), ring((e, 3), (half, 3), (half, 9), (e, 9))]
    if tx < e - 1e-6:
        R_ += [ring((-e, 0.5), (-tx, 0.5), (-tx, back), (-tx, 9), (-e, 9), (-e, 3)), ring((tx, 0.5), (e, 0.5), (e, 3), (e, 9), (tx, 9), (tx, back))]
        R_.append(ring((-tx, back), (tx, back), (tx, 9), (-tx, 9)))
    else:
        R_[0] = ring((-half, 3), (-e, 3), (-e, back), (-e, 9), (-half, 9)); R_[1] = ring((e, 3), (half, 3), (half, 9), (e, 9), (e, back))
        R_.append(ring((-e, back), (e, back), (e, 9), (-e, 9)))
    return R_

# Tour-porte traversante (30/11) : la tour deborde devant (z -6) et derriere (z 15,2), symetrique autour du milieu du mur (z 4,6) ;
# le chemin de ronde la traverse dans un passage voute z 2..7 (comme la tour traversante) ; passage de la porte libre sur toute la
# profondeur ; faces avant et arriere identiques (jerusalem_wall_kit.py, TH / build_gatehouse).
def through_rings(half, tx, z0=2.0, z1=7.0):
    """bouts z 3..9, courtines z 0,5..9, passage de la tour z z0..z1 (meme decoupe que T_RINGS de la tour traversante)"""
    e = half - 2.0
    return [ring((-half, 3), (-e, 3), (-e, 9), (-half, 9)),
            ring((-e, 0.5), (-tx, 0.5), (-tx, z0), (-tx, z1), (-tx, 9), (-e, 9), (-e, 3)),
            ring((-tx, z0), (tx, z0), (tx, z1), (-tx, z1)),
            ring((tx, 0.5), (e, 0.5), (e, 3), (e, 9), (tx, 9), (tx, z1), (tx, z0)),
            ring((e, 3), (half, 3), (half, 9), (e, 9))]
GH_FZ, GH_BZ = -6.0, 15.2                              # faces avant / arriere de la tour (talus +0,6)
GH_RINGS = through_rings(20.0, 11.0)
def _gh_tower_boxes(x0, x1, y_low):
    """massif de la tour entre x0 et x1, au-dessus de y_low, passage du chemin de ronde (z 2..7, y 15..21) libre"""
    return [(x0, x1, GH_FZ, 2.0, y_low, 23.0), (x0, x1, 2.0, 7.0, y_low, WY), (x0, x1, 2.0, 7.0, 21.0, 23.0), (x0, x1, 7.0, GH_BZ, y_low, 23.0)]
GATEHOUSE = dict(half=20.0, rings=GH_RINGS, zmin=-7.42, zmax=16.62, ymax=27.0,
    hard=[('outline01_hard', ring((-20, -2.0), (-11.6, -2.0), (-11.6, GH_FZ - 0.6), (-4.5, GH_FZ - 0.6), (-4.5, GH_BZ + 0.6), (-11.6, GH_BZ + 0.6), (-11.6, 10.5), (-20, 10.5))),
          ('outline02_hard', ring((4.5, GH_FZ - 0.6), (11.6, GH_FZ - 0.6), (11.6, -2.0), (20, -2.0), (20, 10.5), (11.6, 10.5), (11.6, GH_BZ + 0.6), (4.5, GH_BZ + 0.6)))],
    ground_ad=[(-20, 1.75), (20, 1.75)],
    coll=walls_profile_boxes(-18, -11) + walls_profile_boxes(11, 18) + [(-20, -18, -2.0, 9.3, 0.0, 11.0), (18, 20, -2.0, 9.3, 0.0, 11.0), (-20, -18, 3.0, 9.3, 11.0, WY), (18, 20, 3.0, 9.3, 11.0, WY),
          (-11.6, -4.5, GH_FZ - 0.6, GH_BZ + 0.6, 0.0, 2.5), (4.5, 11.6, GH_FZ - 0.6, GH_BZ + 0.6, 0.0, 2.5)]                      # talus
         + _gh_tower_boxes(-11.0, -4.5, 2.5) + _gh_tower_boxes(4.5, 11.0, 2.5) + _gh_tower_boxes(-4.5, 4.5, 8.5),               # piles, massif au-dessus du passage
    caps={'piece04': (-20, -18, 'piece02'), 'piece03': (18, 20, 'piece03')},
    emitters=[(-7.5, 18.2, GH_FZ, 0, -1), (-2.5, 18.2, GH_FZ, 0, -1), (2.5, 18.2, GH_FZ, 0, -1), (7.5, 18.2, GH_FZ, 0, -1),
              (-11, 18.2, -4.0, -1, 0), (-11, 18.2, -1.0, -1, 0), (11, 18.2, -4.0, 1, 0), (11, 18.2, -1.0, 1, 0),
              (-11, 18.2, 10.2, -1, 0), (-11, 18.2, 13.2, -1, 0), (11, 18.2, 10.2, 1, 0), (11, 18.2, 13.2, 1, 0),
              (-5.0, 18.2, GH_BZ, 0, 1), (5.0, 18.2, GH_BZ, 0, 1)],
    # dans le passage de la tour (|x| < 11) : pas de creneaux ni de lignes vers l'exterieur, seulement z > 5 (comme avant)
    efl_keep=lambda a, s_, t_, d_: abs((s_[0] + t_[0]) / 2) > 11.0 or s_[2] > 5.0,
    extra=gate_extra(), flag=(0.0, 27.0 + 1.3, 4.6))

# Porte de Damas (retours du 29/11) : tours x +-(10..28) avancees jusqu'a z -15, face avant x +-(15..28), flanc oblique de (+-15, -15)
# a (+-10, -2,5) ; talus de 0,5 m ; breteche d'angle (face avant 3,3 m + flanc 4,2 m, saillie 1,6 m, y 13,8..16,6).
# Valeurs reprises de jerusalem_wall_kit.py (DM, dm_tower, offset_poly) et recalculees ici.
def _dm_geom(s):
    u = (5.0 / math.hypot(5, 12.5), 12.5 / math.hypot(5, 12.5)); nf = (u[1], -u[0])          # flanc : direction et normale exterieure (cote gauche)
    T = [(-28, 0.6), (-28, -15), (-15, -15), (-10, -2.5), (-10, 0.6)]          # face arriere z 0,6 (29/11 au soir)
    def off_flank(d, z):                                                                     # point du flanc decale de d a la cote z
        p = (-15 + nf[0] * d, -15 + nf[1] * d); t = (z - p[1]) / u[1]; return (p[0] + u[0] * t, z)
    def off_flank_x(d, x):
        p = (-15 + nf[0] * d, -15 + nf[1] * d); t = (x - p[0]) / u[0]; return (x, p[1] + u[1] * t)
    talus = [(-28.5, 0.6), (-28.5, -15.5), off_flank(0.5, -15.5), off_flank_x(0.5, -10.0), (-10, 0.6)]
    A, C_, B = (-18.3, -15.0), (-15.0, -15.0), (-15 + u[0] * 4.2, -15 + u[1] * 4.2)
    Ao, Co, Bo = (-18.3, -16.6), off_flank(1.6, -16.6), (B[0] + nf[0] * 1.6, B[1] + nf[1] * 1.6)
    hard_corner, hard_end = off_flank(0.5, -15.5), off_flank(0.5, -3.0)
    flank_mid = (-12.5, -8.75)
    M = lambda pts: [(s * -x if s > 0 else x, z) for x, z in pts]                            # s = +1 : miroir
    TT = M(T); zc = DC_ZC; UB = clip_half(TT, 0, -1, zc); x0c, x1c = sorted((s * DC_XM - DC_W, s * DC_XM + DC_W))
    upper = [(clip_half(TT, 0, 1, -zc), WY), (clip_half(UB, 1, 0, -x0c), WY), (clip_half(UB, -1, 0, x1c), WY), ([(x0c, zc), (x1c, zc), (x1c, 0.6), (x0c, 0.6)], WY + 3.0)]
    return dict(upper=upper, T=M(T), talus=M(talus), mach=[M([A, Ao, Co, C_]), M([C_, Co, Bo, B])], hard=M([hard_corner, hard_end]),
                flank_mid=M([flank_mid])[0], nf=(-s * nf[0], nf[1]))   # normale du flanc vers l'axe de la porte

def clip_half(poly, a, b, c):
    """polygone convexe (x, z) coupe par le demi-plan a*x + b*z + c <= 0"""
    out = []
    for i in range(len(poly)):
        P, Q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * P[0] + b * P[1] + c, a * Q[0] + b * Q[1] + c
        if fp <= 1e-9: out.append(P)
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            t = fp / (fp - fq); out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out

# couloirs de teleportation de la porte de Damas (29/11, nuit), cotes de jerusalem_wall_kit.py (DM door_corr / ground_corr) :
# porte ouverte de chaque tour au chemin de ronde x +-19 (largeur 2,4, hauteur 3, couloir en impasse z -3,4..0,6) ;
# entree au sol cote ville x +-7,6 (largeur 2,4, hauteur 3, impasse z 4,3..9,3).
DC_XM, DC_W, DC_ZC, GC_XM, GC_W, GC_ZE = 19.0, 1.2, 0.6 - 4.0, 7.6, 1.2, 4.3
def dm_pipes():
    """6 tuyaux WallDoorTeleport par cote (forme vanilla _straight_with_doors_a : rassemblement, porte, segment de sortie de 0,4 m) :
    rassemblement devant l'entree au sol (z 9,9), disparition au fond de l'impasse (z 4,9), sortie au fond du couloir de la tour"""
    out = []
    for s in (-1, 1):
        xg, xm = s * GC_XM, s * DC_XM
        exits = [(xm + a, xm + b, z) for z in (-2.6, -1.5) for a, b in ((-0.85, -0.45), (-0.2, 0.2), (0.45, 0.85))]
        for i in range(6):
            off = -0.75 + 0.3 * i
            out.append([[xg + off, 0.0, 9.9], [xg + off, 0.5, GC_ZE + 0.6], [exits[i][0], WY, exits[i][2]], [exits[i][1], WY, exits[i][2]]])
    return out
DL, DR = _dm_geom(-1), _dm_geom(1)
_cx = lambda s: (s * DC_XM - 1.1, s * DC_XM + 1.1)
DM_RINGS = [ring((-30, 3), (-28, 3), (-28, 9), (-30, 9)), ring((28, 3), (30, 3), (30, 9), (28, 9)),
            ring((-28, 0.5), (_cx(-1)[0], 0.5), (_cx(-1)[1], 0.5), (_cx(1)[0], 0.5), (_cx(1)[1], 0.5), (28, 0.5), (28, 3), (28, 9), (-28, 9), (-28, 3)),
            ring((_cx(-1)[0], DC_ZC + 0.1), (_cx(-1)[1], DC_ZC + 0.1), (_cx(-1)[1], 0.5), (_cx(-1)[0], 0.5)),      # couloirs des tours (sortie des tuyaux)
            ring((_cx(1)[0], DC_ZC + 0.1), (_cx(1)[1], DC_ZC + 0.1), (_cx(1)[1], 0.5), (_cx(1)[0], 0.5))]
def dm_rings_damaged(back=0.9):
    return [ring((-30, 3), (-28, 3), (-28, 9), (-30, 9)), ring((28, 3), (30, 3), (30, 9), (28, 9)),
            ring((-28, back), (28, back), (28, 3), (28, 9), (-28, 9), (-28, 3))]
DAMASCUS = dict(half=30.0, rings=DM_RINGS, zmin=-16.75, zmax=12.15, ymax=25.25,
    hard=[('outline01_hard', ring((-30, -2.0), (-28.5, -2.0), (-28.5, -15.5), DL['hard'][0], DL['hard'][1], (-4.5, -3.0), (-4.5, 12.15), (-5.6, 12.15), (-5.6, 10.5),
                                 (-GC_XM + 1.0, 10.5), (-GC_XM + 1.0, GC_ZE + 0.3), (-GC_XM - 1.0, GC_ZE + 0.3), (-GC_XM - 1.0, 10.5), (-30, 10.5))),     # entree du couloir au sol
          ('outline02_hard', ring((4.5, -3.0), DR['hard'][1], DR['hard'][0], (28.5, -15.5), (28.5, -2.0), (30, -2.0), (30, 10.5),
                                 (GC_XM + 1.0, 10.5), (GC_XM + 1.0, GC_ZE + 0.3), (GC_XM - 1.0, GC_ZE + 0.3), (GC_XM - 1.0, 10.5), (5.6, 10.5), (5.6, 12.15), (4.5, 12.15)))],
    ground_ad=[(-30, 1.75), (30, 1.75)],
    coll=[(-30, -28, -2.0, 9.3, 0.0, 11.0), (28, 30, -2.0, 9.3, 0.0, 11.0), (-30, -28, 3.0, 9.3, 11.0, WY), (28, 30, 3.0, 9.3, 11.0, WY),
          ('poly', DL['talus'], 0.0, 2.5), ('poly', DR['talus'], 0.0, 2.5), ('poly', DL['T'], 2.5, WY), ('poly', DR['T'], 2.5, WY),
          *[('poly', P, y0, 23.3) for D_ in (DL, DR) for P, y0 in D_['upper']],                       # au-dessus du chemin de ronde : couloir libre
          ('poly', DL['mach'][0], 16.4, 18.6), ('poly', DL['mach'][1], 16.4, 18.6), ('poly', DR['mach'][0], 16.4, 18.6), ('poly', DR['mach'][1], 16.4, 18.6),
          (-10, -4.5, -3.0, 0.6, 0.0, 19.5), (4.5, 10, -3.0, 0.6, 0.0, 19.5), (-4.5, 4.5, -2.5, 0.6, 8.5, 19.5),
          (-28, -GC_XM - GC_W, 0.6, 9.3, 0.0, WY), (-GC_XM + GC_W, -4.5, 0.6, 9.3, 0.0, WY), (-GC_XM - GC_W, -GC_XM + GC_W, 0.6, GC_ZE, 0.0, WY), (-GC_XM - GC_W, -GC_XM + GC_W, GC_ZE, 9.3, 3.0, WY),
          (GC_XM + GC_W, 28, 0.6, 9.3, 0.0, WY), (4.5, GC_XM - GC_W, 0.6, 9.3, 0.0, WY), (GC_XM - GC_W, GC_XM + GC_W, 0.6, GC_ZE, 0.0, WY), (GC_XM - GC_W, GC_XM + GC_W, GC_ZE, 9.3, 3.0, WY),
          (-4.5, 4.5, 0.6, 9.3, 13.8, WY),                    # bande arriere : passage et couloirs au sol libres
          (-5.6, -4.5, 9.3, 12.15, 0.0, 14.6), (4.5, 5.6, 9.3, 12.15, 0.0, 14.6), (-4.5, 4.5, 9.3, 12.15, 13.8, 14.6)],      # portail arriere voute
    caps={'piece04': (-30, -28, 'piece02'), 'piece03': (28, 30, 'piece03')},
    emitters=[(-24.5, 17.7, -15.0, 0, -1), (-19.5, 17.7, -15.0, 0, -1), (DL['flank_mid'][0], 17.7, DL['flank_mid'][1], DL['nf'][0], DL['nf'][1]), (-28, 17.7, -8.0, -1, 0),
              (24.5, 17.7, -15.0, 0, -1), (19.5, 17.7, -15.0, 0, -1), (DR['flank_mid'][0], 17.7, DR['flank_mid'][1], DR['nf'][0], DR['nf'][1]), (28, 17.7, -8.0, 1, 0)],
    pipes=dm_pipes(),
    efl_keep=lambda a, s_, t_, d_: s_[2] > 5.0,          # tours et bloc central devant tout le chemin de ronde : rangees cote ville seulement
    extra=gate_extra(), flag=(0.0, 25.25 + 1.3, -1.0))

if __name__ == '__main__':
    rep = {}
    for key, B in (('jerusalem_fort_tower', TOWER), ('jerusalem_fort_gatehouse', GATEHOUSE), ('jerusalem_fort_gate_damascus', DAMASCUS)):
        d, E = build(key, B)
        de = d['pieces'][0]['destructs'][0]
        import collections
        rep[key] = dict(pieces=[p['name'] for p in d['pieces']], plateformes=len(de['platforms']['polys']), efl=dict(collections.Counter(e['action'] for e in E)),
                        efl_sans_parent=sum(1 for e in E if e['parent'] is None), collision_tri=len(de['collision']['faces']), emetteurs=len(de['arrow_emitters']), tuyaux=len(de['pipes']))
        print(key, rep[key])
    json.dump(rep, open(f'{OUT}/rapport.json', 'w'), indent=1)

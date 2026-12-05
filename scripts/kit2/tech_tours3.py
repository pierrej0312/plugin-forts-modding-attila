# -*- coding: utf-8 -*-
"""v3 (05/12, apres l'audit des tours et les decisions de l'auteur) : un emetteur par meurtriere modelisee, plus de ligne EF dans le tunnel,
collision jusqu'au sommet (couronne, merlons, breteches, bouts pleins), fumees et torches comme le vanilla, tour courante regeneree ici,
plateformes de la tour d'angle arretees au rebord (z 9,0 et x -11,0), sorties des passages orientees vers le mur. v2 : tech_tours2.py.
Fichiers tech de TEST des 4 tours (rien n'est installe, le kit n'est pas touche) :
  jerusalem_fort_tower_end_left / _end_right  : tour courante sans le mur d'un cote, passage du chemin de ronde en impasse ;
  jerusalem_fort_tower_b_corner_with_extension : tour d'angle, murs A (joint x = 0) et B (joint z = 20), extension a pan coupe.
Generateur : kit_fort_logic (celui de jerusalem_fort_tower). Les lignes de tir du mur B sont celles d'un mur droit, tournees d'un quart."""
import sys, os, json, math, copy, collections
sys.path.insert(0, '/root/w'); import cs2rw, kit_fort_logic as KL
sys.path.insert(0, '/root/w/geo/kit2'); import tech_common as TC
_coll0 = KL.coll; KL.coll = lambda boxes, name: _coll0(TC.batter(boxes), name)      # 5 Dec (tech review v7): wall ends follow the batter (the plain box stood 1.9 m in front of the wall)
from kit_fort_logic import ring, WY, NONE, IDENT
W = '/root/w/geo/kit2'; REP = {}
ENT = (-3.6, -2.55, -1.5, 1.5, 2.55, 3.6); SOR = ((-4.05, -3.55), (-3.05, -2.55), (-2.05, -1.55), (1.55, 2.05), (2.55, 3.05), (3.55, 4.05))
PIPES = [[[xe, 0.0, 15.4], [xe, 0.5, 13.4], [xa, WY, 6.5], [xb, WY, 6.5]] for xe, (xa, xb) in zip(ENT, SOR)]
def huit(p):
    """05/12 (decision de l'auteur) : passage a 8 points comme le vanilla (lu sur eastern_fort_tower_c_straight_with_extension) :
    dehors au sol, seuil, fond du couloir au sol ; 3 points caches a l'etage (y + 0,28) ; 2 points de sortie. Nos passages n'en avaient que 4."""
    P0, P1, PA, PB = [list(v) for v in p[:4]]; dx, dz = P1[0] - P0[0], P1[2] - P0[2]; n = math.hypot(dx, dz) or 1.0
    P2 = [P1[0] + dx / n * 1.9, P1[1], P1[2] + dz / n * 1.9]; yh = PA[1] + 0.28
    P3 = [P2[0], yh, P2[2]]; P4 = [(P2[0] + PA[0]) / 2, yh, (P2[2] + PA[2]) / 2]
    ex, ez = PA[0] - P4[0], PA[2] - P4[2]; m = math.hypot(ex, ez) or 1.0; P5 = [PA[0] - ex / m * min(1.5, 0.6 * m), yh, PA[2] - ez / m * min(1.5, 0.6 * m)]
    return [P0, P1, P2, P3, P4, P5, PA, PB]
def save(key, d):
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
    o = f'{W}/jeu_test_{key.replace("jerusalem_fort_", "")}/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
    de = d['pieces'][0]['destructs'][0]
    REP[key] = dict(pieces=[p['name'] for p in d['pieces']], bbox=[round(v, 2) for v in d['bbox']], plateformes=len(de['platforms']['polys']), tuyaux=len(de['pipes']), emetteurs=len(de['arrow_emitters']),
                    lignes_de_tir=dict(collections.Counter(e['action'] for e in de['eflines'])), lignes_sans_plateforme=sum(e['parent'] is None for e in de['eflines']), collision_tri=len(de['collision']['faces']))
    print(key, REP[key])

def dist2(a, b): return sum((a[i] - b[i]) ** 2 for i in range(3))
def faces_of(c):
    import struct
    return [struct.unpack('<3I', f[5:17]) for f in c['faces']]
def set_coll(de, boxes):
    """remplace la collision d'un etat en gardant son nom, son noeud et u2"""
    old = de['collision']; c = KL.coll(boxes, old['name']); c['node_index'] = old['node_index']; c['u2'] = old['u2']; de['collision'] = c
def smoke(de, pts):
    """fumees comme le vanilla (action_vfx_fire_smoke_small_loop) ; chaque face de collision est rattachee a la fumee la plus proche (mesure sur les 4 tours vanilla)"""
    c = de['collision']; de['vfx'] = [{'name': 'action_vfx_fire_smoke_small_loop', 'm': IDENT[:12] + [float(p[0]), float(p[1]), float(p[2]), 1.0]} for p in pts]
    att = [[] for _ in pts]
    for i, f in enumerate(faces_of(c)):
        g = [sum(c['verts'][v][k] for v in f) / 3 for k in range(3)]; att[min(range(len(pts)), key=lambda j: dist2(g, pts[j]))].append(i)
    de['vfx_att'] = att
def torch(dn, x, y, z, nx, nz, u):
    """torche murale : axe X local = normale sortante, Y = haut, Z = normale x haut (lu sur eastern_fort_tower_c). Le champ u (296..303 en vanilla) n'est pas compris : numerote a la suite."""
    return {'key': f'{dn}_file:torch_sconce', 'file': 'torch_sconce', 'm': [float(nx), 0.0, float(nz), 0.0, 0.0, 1.0, 0.0, 0.0, float(-nz), 0.0, float(nx), 0.0, float(x), float(y), float(z), 1.0], 'u': u}
def caps_fix(d, boxes_of):
    """bouts de raccord : collision pleine (elle n'etait qu'une peau de 6,4 a 6,9 m3 pour 31,6 m3 en vanilla), fumee replacee sur la piece, indices de faces refaits"""
    for pc in d['pieces'][1:]:
        for de in pc['destructs']:
            bx = boxes_of(pc, de)
            if bx: set_coll(de, bx)
            n = len(de['collision']['faces'])
            if de['vfx']:
                vs = de['collision']['verts']; de['vfx'] = de['vfx'][:1]
                de['vfx'][0]['m'][12:15] = [sum(v[0] for v in vs) / len(vs), max(v[1] for v in vs), min(v[2] for v in vs) + 0.6]
            de['vfx_att'] = [list(range(n))] if de['vfx'] else []
def renum(de, dn='piece01_destruct01'):
    for i, e in enumerate(de['eflines']): e['name'] = f'EFline_{dn}_line{i + 1:02d}'
TOPB = lambda x0, x1, z0, z1: [(x0 - 0.35, x1 + 0.35, z0 - 0.35, z1 + 0.35, 24.0, 25.0),                                  # couronne
                               (x0 - 0.35, x1 + 0.35, z0 - 0.35, z0 + 0.25, 25.0, 26.5), (x0 - 0.35, x1 + 0.35, z1 - 0.25, z1 + 0.35, 25.0, 26.5),   # merlons : 4 bandes
                               (x0 - 0.35, x0 + 0.25, z0 + 0.25, z1 - 0.25, 25.0, 26.5), (x1 - 0.25, x1 + 0.35, z0 + 0.25, z1 - 0.25, 25.0, 26.5)]
# meurtrieres de la tour courante et des tours de fin (tower2.py) : 2 de front, 2 dans la breteche, 3 cote ville, 1 basse par face, 2 par flanc
SLITS = [(-3.5, 19.2, -4.5, 0, -1), (3.5, 19.2, -4.5, 0, -1), (-0.4333, 20.85, -5.6, 0, -1), (0.4333, 20.85, -5.6, 0, -1), (0.0, 7.75, -4.5, 0, -1),
         (-6, 19.2, -2.0, -1, 0), (6, 19.2, -2.0, 1, 0), (-6, 19.2, 10.5, -1, 0), (6, 19.2, 10.5, 1, 0),
         (-3.5, 19.2, 13.8, 0, 1), (0, 19.2, 13.8, 0, 1), (3.5, 19.2, 13.8, 0, 1), (0.0, 7.75, 13.8, 0, 1)]
PIPES_M = [[[xe, 0.0, 15.4], [xe, 0.5, 13.4]] + ([[xb, WY, 6.5], [xa, WY, 6.5]] if xe < 0 else [[xa, WY, 6.5], [xb, WY, 6.5]]) for xe, (xa, xb) in zip(ENT, SOR)]   # groupes en miroir, comme le vanilla
def cap_boxes(pc, de):
    b = de['bbox']; x0, x1 = b[0], b[3]
    return [(x0, x1, -0.1, 3.0, 11.0, WY), (x0, x1, -0.1, 0.6, WY, 16.8)]
# ------------------------------------------------ tour courante (regeneree : son fichier de test venait du kit, boite englobante fausse, ground_ad en trop)
def courante():
    key = 'jerusalem_fort_tower'; B = dict(KL.TOWER)
    B['coll'] = list(KL.TOWER['coll']) + TOPB(-6, 6, -4.5, 13.8) + [(-1.3, 1.3, -5.6, -4.5, 19.6, 22.0)]
    B['zmax'] = 14.75      # v9 review N6: the crown reaches z 14.75
    B['emitters'] = SLITS; B['pipes'] = [huit(p) for p in PIPES_M]; B['efl_keep'] = lambda a, s_, t_, d_: not (a == 3 and (abs((s_[0] + t_[0]) / 2) < 6.0 or abs(s_[0] - t_[0]) > 5.0))
    KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B); de = d['pieces'][0]['destructs'][0]
    de['lines'] = [l for l in de['lines'] if l['type'] == 5]; renum(de)
    smoke(de, [(0.0, 26.5, 4.65), (3.4, 18.0, -4.6), (10.0, 12.8, 3.9), (6.1, 1.2, 5.5), (-5.3, 24.8, -2.2)])
    dn = 'piece01_destruct01'
    de['file_refs'] = [torch(dn, 4.65, 0.69, 14.3, 0, 1, 300), torch(dn, 0.0, 0.69, 14.3, 0, 1, 301), torch(dn, -4.65, 0.69, 14.3, 0, 1, 302), torch(dn, 6.05, 14.85, 1.3, 1, 0, 303), torch(dn, -6.05, 14.85, 1.3, -1, 0, 304)]
    caps_fix(d, cap_boxes); save(key, d)
courante()
# ------------------------------------------------ tours de fin de rempart
def fin(key, s):
    """s = +1 : mur du cote x positif (end_left du vanilla) ; s = -1 : mur du cote x negatif (end_right)"""
    m = (lambda r: r) if s > 0 else (lambda r: [(-x, z) for x, z in r])
    mb = lambda b: b if s > 0 else (-b[1], -b[0]) + tuple(b[2:])
    rings = [m(ring((-4.8, 2), (6, 2), (6, 7), (-4.8, 7))), m(ring((6, 0.5), (8, 0.5), (8, 3), (8, 9), (6, 9), (6, 7), (6, 2))), m(ring((8, 3), (10, 3), (10, 9), (8, 9)))]
    hard = m(ring((-6.6, -5.1), (6.6, -5.1), (6.6, -2.0), (10, -2.0), (10, 10.5), (6.6, 10.5), (6.6, 14.4), (-6.6, 14.4)))
    coll = [mb(b) for b in KL.walls_profile_boxes(6, 8) + [(8, 10, -2.0, 9.3, 0.0, 11.0), (8, 10, 3.0, 9.3, 11.0, WY), (-6.6, 6.6, -5.1, 14.4, 0.0, 2.5), (-6, 6, -4.5, 13.8, 2.5, WY),
            (-6, 6, -4.5, 2.0, WY, 24.0), (-6, 6, 7.0, 13.8, WY, 24.0), (-6, 6, 2.0, 7.0, 21.0, 24.0), (-6, -4.8, 2.0, 7.0, WY, 21.0)] + TOPB(-6, 6, -4.5, 13.8) + [(-1.3, 1.3, -5.6, -4.5, 19.6, 22.0)]]
    B = dict(half=10.0, rings=rings, zmin=-5.72, zmax=14.75, ymax=26.5, hard=[('hard01', hard)], ground_ad=[(-10, 5.0), (10, 5.0)], coll=coll,
             caps={'piece02': ((8, 10) if s > 0 else (-10, -8)) + ('piece03' if s > 0 else 'piece02',)},
             emitters=SLITS, pipes=[huit([p[0], p[1]] + sorted(p[2:], key=lambda v: -s * v[0])[::-1]) for p in PIPES],      # sorties orientees vers le mur, pas vers le cote ferme
             efl_keep=lambda a, s_, t_, d_: not (a == 3 and abs((s_[0] + t_[0]) / 2) < 6.0), flag=(0.0, 27.8, 4.65))
    KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
    de = d['pieces'][0]['destructs'][0]
    de['lines'] = [l for l in de['lines'] if l['type'] == 5]                 # comme les tours de fin vanilla : pas de ligne ground_ad
    x0, x1 = (-6.95, 10.0) if s > 0 else (-10.0, 6.95)      # v9 review N6: the crown reaches 6.95; de['bbox'][0], de['bbox'][3] = x0, x1; d['bbox'][0], d['bbox'][3] = x0, x1
    renum(de); dn = 'piece01_destruct01'
    smoke(de, [(0.0, 26.5, 4.65), (s * 3.4, 18.0, -4.6), (s * 10.0, 12.8, 3.9), (s * 6.1, 1.2, 5.5), (-s * 5.3, 24.8, -2.2)])
    de['file_refs'] = [torch(dn, 4.65, 0.69, 14.3, 0, 1, 300), torch(dn, 0.0, 0.69, 14.3, 0, 1, 301), torch(dn, -4.65, 0.69, 14.3, 0, 1, 302), torch(dn, s * 6.05, 14.85, 1.3, s, 0, 303)]
    caps_fix(d, cap_boxes)
    save(key, d)
fin('jerusalem_fort_tower_end_left', +1); fin('jerusalem_fort_tower_end_right', -1)
# ------------------------------------------------ tour d'angle avec extension
key = 'jerusalem_fort_tower_b_corner_with_extension'; dn = 'piece01_destruct01'; KL.NODE[0] = 0
RB = lambda p: (p[1] - 20.0, 10.0 - p[0])                                   # mur droit local (x le long, z en profondeur) -> mur B
R3 = lambda v: [v[2] - 20.0, v[1], 10.0 - v[0]]; D3 = lambda v: [v[2], v[1], -v[0]]
S0 = (0.0, 11.3); LD = math.hypot(8.7, 8.7); U = (-8.7 / LD, 8.7 / LD); NIN = (-U[1] * -1, U[0] * -1)      # pan coupe (jeu) ; NIN = vers l'interieur du massif
NIN = (-1 / math.sqrt(2), -1 / math.sqrt(2))
WD = lambda a, d: (S0[0] + a * U[0] + d * NIN[0], S0[1] + a * U[1] + d * NIN[1])
# v2 : tour de 18,3 x 18,3 m (x -24,5..-6,2 ; z -4,5..13,8), tunnel coude, extension rabaissee (pas de plateforme dessus)
rings = [ring((-2, 3), (0, 3), (0, 9.0), (-2, 9.0)),            # v3 : bord au rebord (z 9,0 et x -11,0) comme les murs et le vanilla, plus sur le rebord de 20 cm
         ring((-6.2, 0.5), (-2, 0.5), (-2, 3), (-2, 9.0), (-6.2, 9.0), (-6.2, 7), (-6.2, 2)),
         ring((-18.1, 2), (-6.2, 2), (-6.2, 7), (-13.1, 7), (-18.1, 7)),
         ring((-18.1, 7), (-13.1, 7), (-13.1, 13.8), (-18.1, 13.8)),
         ring((-19.5, 13.8), (-18.1, 13.8), (-13.1, 13.8), (-11.0, 13.8), (-11.0, 18), (-17, 18), (-19.5, 18)),
         ring((-17, 18), (-11.0, 18), (-11.0, 20), (-17, 20))]      # v4 : plus de plateforme sur l'extension (plus de plancher en bois)
hard = ring((0, -2.0), (0, 11.3), (-8.7, 20), (-22, 20), (-22, 14.4), (-25.1, 14.4), (-25.1, -5.1), (-5.6, -5.1), (-5.6, -2.0))
boxes = KL.walls_profile_boxes(-6.2, -2) + [(-2, 0, -2.0, 9.3, 0.0, 11.0), (-2, 0, 3.0, 9.3, 11.0, WY),
        (-22, -20.1, 13.8, 18, 0.0, 2.5), (-20.1, -10.7, 13.8, 18, 0.0, WY), (-20.1, -19.4, 13.8, 18, WY, 16.8), (-22, -10.7, 18, 20, 0.0, 0.6), (-21.3, -10.7, 18, 20, 0.6, 1.5), (-20.6, -10.7, 18, 20, 1.5, 2.5), (-20.1, -10.7, 18, 20, 0.0, 11.0),      # v9 review N1: end of wall B follows the batter (was a plane at x -22 up to 11 m)
         (-17, -10.7, 18, 20, 11.0, WY),
        ('poly', [(0, 9.3), (0, 11.3), (-8.7, 20), (-10.7, 20), (-10.7, 9.3)], 0.0, 11.5),
        (-25.1, -5.6, -5.1, 14.4, 0.0, 2.5), (-24.5, -6.2, -4.5, 13.8, 2.5, WY),
        (-24.5, -6.2, -4.5, 2.0, WY, 24.0), (-24.5, -18.1, 2.0, 13.8, WY, 24.0), (-13.1, -6.2, 7.0, 13.8, WY, 24.0), (-18.1, -6.2, 2.0, 7.0, 21.0, 24.0), (-18.1, -13.1, 7.0, 13.8, 21.0, 24.0)
        ] + TOPB(-24.5, -6.2, -4.5, 13.8) + [(-16.65, -14.05, -5.6, -4.5, 19.6, 22.0), (-25.6, -24.5, 3.35, 5.95, 19.6, 22.0)]       # couronne, merlons, 2 breteches
la = [ring((3.8, 0.5), (8, 0.5), (8, 9.0), (3.8, 9.0)), ring((8, 3), (10, 3), (10, 9.0), (8, 9.0))]              # mur A en repere de mur droit (x local = x + 10)
lb = [ring((-8, 0.5), (-3.8, 0.5), (-3.8, 9.0), (-8, 9.0)), ring((-10, 3), (-8, 3), (-8, 9.0), (-10, 9.0))]      # mur B en repere de mur droit
raw = [(a, [s[0] - 10, s[1], s[2]], [t[0] - 10, t[1], t[2]], list(d)) for a, s, t, d in KL.efl_tile(10.0, la)] + [(a, R3(s), R3(t), D3(d)) for a, s, t, d in KL.efl_tile(10.0, lb)]
# v4 : rebord cote ville retabli -> les lignes LowWall sont gardees
E = [e for e in KL.efls(raw, rings, dn) if e['parent'] is not None]
for i, e in enumerate(E): e['name'] = f'EFline_{dn}_line{i + 1:02d}'
pipes = []
for (a0, a1), ex in zip(((1.6, 4.7), (7.6, 10.7)), ('A', 'B')):
    for k, a in enumerate((a0 + 0.5, (a0 + a1) / 2, a1 - 0.5)):
        e0 = WD(a, -1.0); e1 = WD(a, 1.0)          # 1 m outside and 1 m inside the hard outline, like vanilla (v9 review N7: was 1.6 / 0.4, WD measures from the outline itself)
        if ex == 'A': xx = (-12.05, -11.3, -10.55)[k]; out = [[xx, WY, 6.5], [xx + 0.5, WY, 6.5]]        # devant la baie de la branche A du tunnel
        else: zz = (7.9, 8.75, 9.6)[k]; out = [[-13.6, WY, zz], [-13.6, WY, zz + 0.5]]                  # devant la baie de la branche B
        pipes.append({'name': f'{dn}_pipe_wall_door{len(pipes) + 1:02d}', 'verts': huit([[e0[0], 0.0, e0[1]], [e1[0], 0.5, e1[1]]] + out), 'type': 30})
emit = [KL.emitter(f'{dn}_arrow_emitter{i + 1:02d}', *e) for i, e in enumerate([(-20.35, 19.2, -4.5, 0, -1), (-10.35, 19.2, -4.5, 0, -1), (-24.5, 19.2, -0.35, -1, 0), (-24.5, 19.2, 9.65, -1, 0),
                                                                                (-6.2, 19.2, -2.0, 1, 0), (-6.2, 19.2, 11.5, 1, 0), (-22.5, 19.2, 13.8, 0, 1), (-8.5, 19.2, 13.8, 0, 1),
                                                                                # v3 : breteches (2 fentes chacune) et meurtrieres basses
                                                                                (-14.9167, 20.85, -5.6, 0, -1), (-15.7833, 20.85, -5.6, 0, -1), (-25.6, 20.85, 4.2167, -1, 0), (-25.6, 20.85, 5.0833, -1, 0),
                                                                                (-15.35, 7.75, -4.5, 0, -1), (-24.5, 7.75, 4.65, -1, 0)])]
bb = [-25.72, 0.0, -5.72, 0.0, 26.5, 20.0]
p1 = {'name': 'piece01', 'placement': {'name': '', 'm': IDENT[:]}, 'parent': NONE, 'reserved': 0,
      'destructs': [KL.level(dn, 0, KL.coll(boxes, f'{dn}_collision3d'), [KL.hard_line(f'{dn}_hard01', hard)], [KL.nogo_of(hard)], rings, bb, E, pipes, emit)]}
p3 = KL.cap_piece('piece03', -2, 0, 'piece03'); p3['destructs'] = [x for x in p3['destructs'] if x['index'] == 0]
p2 = KL.cap_piece('piece02', -10, -8, 'piece02'); p2['destructs'] = [x for x in p2['destructs'] if x['index'] == 0]      # bout gauche d'un mur droit, tourne sur le mur B
for de in p2['destructs']:
    for p in de['platforms']['polys']:
        p['verts'] = [R3(v) for v in p['verts']]; p['normal'] = KL.poly_normal(p['verts'])
        if p['normal'][1] < 0: p['verts'].reverse(); p['normal'] = KL.poly_normal(p['verts'])
    for e in de['eflines']: e['start'] = R3(e['start']); e['end'] = R3(e['end']); e['dir'] = D3(e['dir'])
    b = de['bbox']; c = [R3([b[0], b[1], b[2]]), R3([b[3], b[4], b[5]])]; de['bbox'] = [min(c[0][0], c[1][0]), b[1], min(c[0][2], c[1][2]), max(c[0][0], c[1][0]), b[4], max(c[0][2], c[1][2])]
    oc = de['collision']; de['collision'] = KL.coll([(-20.1, -17.0, 18.0, 20.0, 11.0, WY), (-20.1, -19.4, 18.0, 20.0, WY, 16.8)], oc['name']); de['collision']['u2'] = oc['u2']
pieces = [p1, p3, p2]                                                      # meme ordre que le vanilla : piece01, piece03, piece02
d = {'version': 13, 'bbox': bb[:], 'flag': {'name': 'flag', 'm': IDENT[:12] + [-15.35, 27.8, 4.65, 1.0]}, 'reserved': 0, 'pieces': pieces}
de1 = p1['destructs'][0]
smoke(de1, [(-15.35, 26.5, 4.65), (-24.6, 18.0, 6.5), (-10.8, 15.0, 5.0), (-6.0, 1.2, 17.0), (-24.0, 1.0, -4.6)])
SQ = 1 / math.sqrt(2); tw = lambda a: WD(a, -0.05)
de1['file_refs'] = [torch(dn, tw(a)[0], 0.69, tw(a)[1], SQ, SQ, 250 + i) for i, a in enumerate((0.9, 6.15, 11.4))] + [torch(dn, -6.15, 14.85, 1.3, 1, 0, 253), torch(dn, -19.3, 14.85, 13.75, 0, 1, 254)]
for k, pc in enumerate(pieces): pc['destructs'][0]['collision']['node_index'] = k + 1      # v2 : piece02 et piece03 avaient le meme noeud
caps_fix(d, lambda pc, de: [(-2.0, 0.0, -0.1, 3.0, 11.0, WY), (-2.0, 0.0, -0.1, 0.6, WY, 16.8)] if pc['name'] == 'piece03' else None)
save(key, d)
json.dump(REP, open(f'{W}/rapport_tech_tours3.json', 'w'), indent=1)

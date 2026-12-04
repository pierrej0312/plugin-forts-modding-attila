# -*- coding: utf-8 -*-
"""Fichiers tech de TEST des 3 nouvelles tours (rien n'est installe, le kit n'est pas touche) :
  jerusalem_fort_tower_end_left / _end_right  : tour courante sans le mur d'un cote, passage du chemin de ronde en impasse ;
  jerusalem_fort_tower_b_corner_with_extension : tour d'angle, murs A (joint x = 0) et B (joint z = 20), extension a pan coupe.
Generateur : kit_fort_logic (celui de jerusalem_fort_tower). Les lignes de tir du mur B sont celles d'un mur droit, tournees d'un quart."""
import sys, os, json, math, copy, collections
sys.path.insert(0, '/root/w'); import cs2rw, kit_fort_logic as KL
from kit_fort_logic import ring, WY, NONE, IDENT
W = '/root/w/geo/kit2'; REP = {}
ENT = (-3.6, -2.55, -1.5, 1.5, 2.55, 3.6); SOR = ((-4.05, -3.55), (-3.05, -2.55), (-2.05, -1.55), (1.55, 2.05), (2.55, 3.05), (3.55, 4.05))
PIPES = [[[xe, 0.0, 14.9], [xe, 0.5, 14.4], [xa, WY, 6.5], [xb, WY, 6.5]] for xe, (xa, xb) in zip(ENT, SOR)]
def save(key, d):
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
    o = f'{W}/jeu_test_{key.replace("jerusalem_fort_", "")}/{key}'; os.makedirs(o, exist_ok=True); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
    de = d['pieces'][0]['destructs'][0]
    REP[key] = dict(pieces=[p['name'] for p in d['pieces']], bbox=[round(v, 2) for v in d['bbox']], plateformes=len(de['platforms']['polys']), tuyaux=len(de['pipes']), emetteurs=len(de['arrow_emitters']),
                    lignes_de_tir=dict(collections.Counter(e['action'] for e in de['eflines'])), lignes_sans_plateforme=sum(e['parent'] is None for e in de['eflines']), collision_tri=len(de['collision']['faces']))
    print(key, REP[key])
# ------------------------------------------------ tours de fin de rempart
def fin(key, s):
    """s = +1 : mur du cote x positif (end_left du vanilla) ; s = -1 : mur du cote x negatif (end_right)"""
    m = (lambda r: r) if s > 0 else (lambda r: [(-x, z) for x, z in r])
    mb = lambda b: b if s > 0 else (-b[1], -b[0]) + tuple(b[2:])
    rings = [m(ring((-4.8, 2), (6, 2), (6, 7), (-4.8, 7))), m(ring((6, 0.5), (8, 0.5), (8, 3), (8, 9), (6, 9), (6, 7), (6, 2))), m(ring((8, 3), (10, 3), (10, 9), (8, 9)))]
    hard = m(ring((-6.6, -5.1), (6.6, -5.1), (6.6, -2.0), (10, -2.0), (10, 10.5), (6.6, 10.5), (6.6, 14.4), (-6.6, 14.4)))
    coll = [mb(b) for b in KL.walls_profile_boxes(6, 8) + [(8, 10, -2.0, 9.3, 0.0, 11.0), (8, 10, 3.0, 9.3, 11.0, WY), (-6.6, 6.6, -5.1, 14.4, 0.0, 2.5), (-6, 6, -4.5, 13.8, 2.5, WY),
            (-6, 6, -4.5, 2.0, WY, 24.0), (-6, 6, 7.0, 13.8, WY, 24.0), (-6, 6, 2.0, 7.0, 21.0, 24.0), (-6, -4.8, 2.0, 7.0, WY, 21.0)]]
    B = dict(half=10.0, rings=rings, zmin=-5.72, zmax=14.4, ymax=26.5, hard=[('hard01', hard)], ground_ad=[(-10, 5.0), (10, 5.0)], coll=coll,
             caps={'piece02': ((8, 10) if s > 0 else (-10, -8)) + ('piece03' if s > 0 else 'piece02',)},
             emitters=[(-3.5, 19.2, -4.5, 0, -1), (0, 19.2, -4.5, 0, -1), (3.5, 19.2, -4.5, 0, -1), (-6, 19.2, -2.0, -1, 0), (6, 19.2, -2.0, 1, 0), (-6, 19.2, 10.5, -1, 0), (6, 19.2, 10.5, 1, 0), (0, 19.2, 13.8, 0, 1)],
             pipes=PIPES, flag=(0.0, 27.8, 4.65))
    KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
    de = d['pieces'][0]['destructs'][0]
    de['lines'] = [l for l in de['lines'] if l['type'] == 5]                 # comme les tours de fin vanilla : pas de ligne ground_ad
    x0, x1 = (-6.6, 10.0) if s > 0 else (-10.0, 6.6); de['bbox'][0], de['bbox'][3] = x0, x1; d['bbox'][0], d['bbox'][3] = x0, x1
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
rings = [ring((-2, 3), (0, 3), (0, 9.3), (-2, 9.3)),
         ring((-6.2, 0.5), (-2, 0.5), (-2, 3), (-2, 9.3), (-6.2, 9.3), (-6.2, 7), (-6.2, 2)),
         ring((-18.1, 2), (-6.2, 2), (-6.2, 7), (-13.1, 7), (-18.1, 7)),
         ring((-18.1, 7), (-13.1, 7), (-13.1, 13.8), (-18.1, 13.8)),
         ring((-19.5, 13.8), (-18.1, 13.8), (-13.1, 13.8), (-10.7, 13.8), (-10.7, 18), (-17, 18), (-19.5, 18)),
         ring((-17, 18), (-10.7, 18), (-10.7, 20), (-17, 20)),
         # v3 : plancher en bois de l'extension, a 15 m (2 polygones convexes, en retrait de 0,25 m des rambardes)
         ring((-0.25, 9.3), (-0.25, 11.2), (-6.2, 17.15), (-6.2, 9.3)),
         ring((-6.2, 13.8), (-6.2, 17.15), (-8.8, 19.75), (-10.7, 19.75), (-10.7, 13.8))]
hard = ring((0, -2.0), (0, 11.3), (-8.7, 20), (-22, 20), (-22, 14.4), (-25.1, 14.4), (-25.1, -5.1), (-5.6, -5.1), (-5.6, -2.0))
boxes = KL.walls_profile_boxes(-6.2, -2) + [(-2, 0, -2.0, 9.3, 0.0, 11.0), (-2, 0, 3.0, 9.3, 11.0, WY),
        (-22, -20.1, 13.8, 18, 0.0, 2.5), (-20.1, -10.7, 13.8, 18, 0.0, WY), (-20.1, -19.4, 13.8, 18, WY, 16.8), (-22, -10.7, 18, 20, 0.0, 11.0), (-17, -10.7, 18, 20, 11.0, WY),
        ('poly', [(0, 9.3), (0, 11.3), (-8.7, 20), (-10.7, 20), (-10.7, 9.3)], 0.0, 10.0),
        ('poly', [(0, 9.3), (0, 11.3), (-6.2, 17.5), (-6.2, 9.3)], 14.7, WY), ('poly', [(-6.2, 13.8), (-6.2, 17.5), (-8.7, 20), (-10.7, 20), (-10.7, 13.8)], 14.7, WY),
        (-25.1, -5.6, -5.1, 14.4, 0.0, 2.5), (-24.5, -6.2, -4.5, 13.8, 2.5, WY),
        (-24.5, -6.2, -4.5, 2.0, WY, 24.0), (-24.5, -18.1, 2.0, 13.8, WY, 24.0), (-13.1, -6.2, 7.0, 13.8, WY, 24.0), (-18.1, -6.2, 2.0, 7.0, 21.0, 24.0), (-18.1, -13.1, 7.0, 13.8, 21.0, 24.0)]
la = [ring((3.8, 0.5), (8, 0.5), (8, 9.3), (3.8, 9.3)), ring((8, 3), (10, 3), (10, 9.3), (8, 9.3))]              # mur A en repere de mur droit (x local = x + 10)
lb = [ring((-8, 0.5), (-3.8, 0.5), (-3.8, 9.3), (-8, 9.3)), ring((-10, 3), (-8, 3), (-8, 9.3), (-10, 9.3))]      # mur B en repere de mur droit
raw = [(a, [s[0] - 10, s[1], s[2]], [t[0] - 10, t[1], t[2]], list(d)) for a, s, t, d in KL.efl_tile(10.0, la)] + [(a, R3(s), R3(t), D3(d)) for a, s, t, d in KL.efl_tile(10.0, lb)]
raw = [l for l in raw if l[0] != 0]            # v3 : plus de rebord cote ville dans ce module (le plancher de l'extension prolonge le chemin de ronde) -> pas de ligne LowWall
E = [e for e in KL.efls(raw, rings, dn) if e['parent'] is not None]
for i, e in enumerate(E): e['name'] = f'EFline_{dn}_line{i + 1:02d}'
pipes = []
for (a0, a1), ex in zip(((1.6, 4.7), (7.6, 10.7)), ('A', 'B')):
    for k, a in enumerate((a0 + 0.5, (a0 + a1) / 2, a1 - 0.5)):
        e0 = WD(a, -1.1); e1 = WD(a, -0.6)
        if ex == 'A': xx = (-12.05, -11.3, -10.55)[k]; out = [[xx, WY, 6.5], [xx + 0.5, WY, 6.5]]        # devant la baie de la branche A du tunnel
        else: zz = (7.9, 8.75, 9.6)[k]; out = [[-13.6, WY, zz], [-13.6, WY, zz + 0.5]]                  # devant la baie de la branche B
        pipes.append({'name': f'{dn}_pipe_wall_door{len(pipes) + 1:02d}', 'verts': [[e0[0], 0.0, e0[1]], [e1[0], 0.5, e1[1]]] + out, 'type': 30})
emit = [KL.emitter(f'{dn}_arrow_emitter{i + 1:02d}', *e) for i, e in enumerate([(-20.35, 19.2, -4.5, 0, -1), (-10.35, 19.2, -4.5, 0, -1), (-24.5, 19.2, -0.35, -1, 0), (-24.5, 19.2, 9.65, -1, 0),
                                                                                (-6.2, 19.2, -2.0, 1, 0), (-6.2, 19.2, 11.5, 1, 0), (-22.5, 19.2, 13.8, 0, 1), (-8.5, 19.2, 13.8, 0, 1)])]
bb = [-25.1, 0.0, -5.72, 0.0, 26.5, 20.0]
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
    de['collision'] = KL.coll([(-20.1, -17.0, 18.0, 20.0, 11.0, WY), (-20.1, -19.4, 18.0, 20.0, WY, 16.8)], de['collision']['name'])
pieces = [p1, p3, p2]                                                      # meme ordre que le vanilla : piece01, piece03, piece02
d = {'version': 13, 'bbox': bb[:], 'flag': {'name': 'flag', 'm': IDENT[:12] + [-15.35, 27.8, 4.65, 1.0]}, 'reserved': 0, 'pieces': pieces}
save(key, d)
json.dump(REP, open(f'{W}/rapport_tech_tours2.json', 'w'), indent=1)

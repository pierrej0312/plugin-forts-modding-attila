# -*- coding: utf-8 -*-
"""Fichier tech de TEST de jerusalem_fort_gate_damascus v2 (rien n'est installe) : les tours depassent a l'arriere (z 13,8), le chemin de ronde
les traverse par un tunnel (z 2..7), 2 portes en contrebas et 2 sorties par tour (12 passages logiques). Generateur : kit_fort_logic."""
import sys, os, json, math, collections
sys.path.insert(0, '/root/w'); import cs2rw, kit_fort_logic as KL
from kit_fort_logic import ring, WY
W = '/root/w/geo/kit2'; key = 'jerusalem_fort_gate_damascus'; B = dict(KL.DAMASCUS)
ENT = (-3.6, -2.55, -1.5, 1.5, 2.55, 3.6); SOR = ((-4.05, -3.55), (-3.05, -2.55), (-2.05, -1.55), (1.55, 2.05), (2.55, 3.05), (3.55, 4.05))
B['rings'] = [ring((-30, 3), (-28, 3), (-28, 9), (-30, 9)), ring((28, 3), (30, 3), (30, 9), (28, 9)),
              ring((-28, 2), (-10, 2), (-10, 7), (-28, 7)), ring((10, 2), (28, 2), (28, 7), (10, 7)), ring((-10, 0.6), (10, 0.6), (10, 2), (10, 7), (10, 9), (-10, 9), (-10, 7), (-10, 2))]
DL, DR = KL.DL, KL.DR
B['hard'] = [('outline01_hard', ring((-30, -2.0), (-28.6, -2.0), (-28.6, -15.5), DL['hard'][0], DL['hard'][1], (-4.5, -3.0), (-4.5, 12.15), (-5.6, 12.15), (-5.6, 10.5), (-9.4, 10.5), (-9.4, 14.4), (-28.6, 14.4), (-28.6, 10.5), (-30, 10.5))),
             ('outline02_hard', ring((4.5, -3.0), DR['hard'][1], DR['hard'][0], (28.6, -15.5), (28.6, -2.0), (30, -2.0), (30, 10.5), (28.6, 10.5), (28.6, 14.4), (9.4, 14.4), (9.4, 10.5), (5.6, 10.5), (5.6, 12.15), (4.5, 12.15)))]
coll = [(-30, -28, -2.0, 9.3, 0.0, 11.0), (28, 30, -2.0, 9.3, 0.0, 11.0), (-30, -28, 3.0, 9.3, 11.0, WY), (28, 30, 3.0, 9.3, 11.0, WY),
        (-10, -4.5, -2.5, 9.3, 0.0, WY), (4.5, 10, -2.5, 9.3, 0.0, WY), (-4.5, 4.5, -2.5, 9.3, 13.8, WY), (-10, 10, -2.5, 0.6, WY, 20.3),
        (-5.6, -4.5, 9.3, 12.15, 0.0, 14.6), (4.5, 5.6, 9.3, 12.15, 0.0, 14.6), (-4.5, 4.5, 9.3, 12.15, 13.8, 14.6)]
for s in (-1, 1):
    T = [(s * 28, 13.8), (s * 28, -15), (s * 15, -15), (s * 10, -2.5), (s * 10, 13.8)]; D_ = DL if s < 0 else DR
    coll += [('poly', D_['talus'], 0.0, 2.5), ('poly', T, 0.0, WY), ('poly', KL.clip_half(T, 0, 1, -2.0), WY, 23.3), ('poly', KL.clip_half(T, 0, -1, 7.0), WY, 23.3),
             (min(s * 10, s * 28), max(s * 10, s * 28), 2.0, 7.0, 21.0, 23.3), ('poly', D_['mach'][0], 16.4, 18.6), ('poly', D_['mach'][1], 16.4, 18.6)]
B['coll'] = coll
B['pipes'] = [[[s * 19 + xe, 0.0, 14.9], [s * 19 + xe, 0.5, 14.4], [s * 19 + xa, WY, 6.5], [s * 19 + xb, WY, 6.5]] for s in (-1, 1) for xe, (xa, xb) in zip(ENT, SOR)]
u = (5.0 / math.hypot(5, 12.5), 12.5 / math.hypot(5, 12.5)); em = []
LFL = math.hypot(5, 12.5); RG = (10.4, 16.4)                                                  # archeres v2 : 2 registres (centres), une paire superposee au milieu de chaque face
for s in (-1, 1):
    fm = (s * (15 - u[0] * LFL / 2), -15 + u[1] * LFL / 2); nf = (-s * u[1], -u[0])          # milieu du flanc oblique, tir vers l'axe de la porte
    for h in RG: em += [(s * 21.5, h, -15.0, 0, -1), (fm[0], h, fm[1], nf[0], nf[1]), (s * 28, h, -8.5, s, 0)]
B['emitters'] = em; B['zmax'] = 14.4
KL.OUT = f'{W}/_tmp_logic'; d, E = KL.build(key, B)
d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece05']      # pas de piece05 (coffre a huile) sur cette porte, comme dans le tech du kit
o = f'{W}/jeu_test_gate_damascus/{key}'; os.makedirs(o, exist_ok=True); b = cs2rw.write(d); open(f'{o}/{key}_tech.cs2.parsed', 'wb').write(b)
de = d['pieces'][0]['destructs'][0]
rep = dict(pieces=[p['name'] for p in d['pieces']], bbox=[round(v, 2) for v in d['bbox']], plateformes=len(de['platforms']['polys']), tuyaux=len(de['pipes']), emetteurs=len(de['arrow_emitters']),
           lignes_de_tir=dict(collections.Counter(e['action'] for e in de['eflines'])), lignes_sans_plateforme=sum(e['parent'] is None for e in de['eflines']), collision_tri=len(de['collision']['faces']))
json.dump(rep, open(f'{W}/rapport_tech_damas2.json', 'w'), indent=1); print(rep)

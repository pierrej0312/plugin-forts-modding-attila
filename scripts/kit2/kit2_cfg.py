import os
KIT = os.environ.get('KIT', 'straight')
ALL = {'straight': dict(key='jerusalem_fort_straight', old='jerusalem_wall_straight'),
       'tower': dict(key='jerusalem_fort_tower', old='jerusalem_wall_tower'),
       'straight_toit': dict(key='jerusalem_fort_straight_toit', old='jerusalem_wall_straight_toit', toit=True),
       'straight_hourds': dict(key='jerusalem_fort_straight_hourds', old='jerusalem_wall_straight_hourds', hourds=True),
       'straight_stairs_door': dict(key='jerusalem_fort_straight_stairs_door', old='jerusalem_wall_straight_stairs_door', esc4='pierre'),      # 27 Dec (author, after the in-game tests): the 4 m stair along the wall replaces the door + ramp (was porte=True)
       'straight_stairs_door_toit': dict(key='jerusalem_fort_straight_stairs_door_toit', old='jerusalem_wall_straight_stairs_door_toit', esc4='pierre', toit=True),      # was porte=True, toit=True
       'straight_stairs_stone': dict(key='jerusalem_fort_straight_stairs_stone', old='jerusalem_wall_straight_stairs_stone', esc4='pierre'),      # was esc='pierre' (two flights)
       'straight_stairs_wood': dict(key='jerusalem_fort_straight_stairs_wood', old='jerusalem_wall_straight_stairs_wood', esc4='bois'),      # was esc='bois' (two flights)
       'tower_end_left': dict(key='jerusalem_fort_tower_end_left', old=None, tour='fin_g'),
       'tower_end_right': dict(key='jerusalem_fort_tower_end_right', old=None, tour='fin_d'),
       'tower_corner': dict(key='jerusalem_fort_tower_b_corner_with_extension', old=None, tour='angle'),
       'gateway': dict(key='jerusalem_fort_gateway', old=None),
       'gate_damascus': dict(key='jerusalem_fort_gate_damascus', old=None),
       'gatehouse': dict(key='jerusalem_fort_gatehouse', old=None),      # built by geo/gh2 (older chain), normalised by gatehouse_kit.py
       'straight_narrow': dict(key='jerusalem_fort_straight_narrow', old='jerusalem_wall_straight_narrow', narrow=True),
       # 6 Dec: wall with open arcades on the city side (two bays of 5.5 m, piers of 4.5 m, curtain of 3.25 m) and the citadel wall. In the first generator
       # (jerusalem_wall_kit.py) both are the SAME model (build_piece01 with arcades) and their kit tech files are identical to the straight wall.
       'straight_arches': dict(key='jerusalem_fort_straight_arches', old='jerusalem_wall_straight_arches', arches=True),
       'citadel_straight': dict(key='jerusalem_citadel_fort_straight', old='jerusalem_citadel_straight', arches=True),
       # 6 Dec: citadel towers rebuilt with the kit rules (builders cit_*.py)
       'citadel_t3': dict(key='jerusalem_citadel_fort_t3', old=None, tour='cit_t3'),
       'citadel_t2': dict(key='jerusalem_citadel_fort_t2', old=None, tour='cit_t2'),
       'citadel_t1': dict(key='jerusalem_citadel_fort_t1', old=None, tour='cit_t1'),
       'citadel_t6': dict(key='jerusalem_citadel_fort_t6', old=None, tour='cit_t6'),
       'citadel_t4m': dict(key='jerusalem_citadel_fort_t4_minaret', old=None, tour='cit_t4'),
       'citadel_p1': dict(key='jerusalem_citadel_fort_p1', old=None),          # the kit gateway (gateway2.py) with foundations to -18 m and no leaves; p2 is a copy
       # citadel straight walls with arcades (builder cit_mur.py): xr = x range of the whole building (game), dz = shift of the kit profile along z (game)
       'citadel_m4': dict(key='jerusalem_citadel_fort_m4', old='jerusalem_wall_straight_arches', arches=True, xr=(-12.85, 12.85), dz=0.0, half=12.85, cit_mur=True),      # 18 Dec (author): 11 m shorter (36.7 -> 25.7 m), the south-west block moves 11 m east; east end (t3) fixed, origin 44.0 -> 49.5 (doc 32)
       # L-shaped citadel wall (builder cit_m10b.py): long pan along x (court face from x -15.494 to 15.494), return of 10.6 m at the low x end
       'citadel_m10b': dict(key='jerusalem_citadel_fort_m10b', old='jerusalem_wall_straight_arches', arches=True, half=15.494, cit_L=True)}
ALL['citadel_m10'] = dict(key='jerusalem_citadel_fort_m10', old='jerusalem_wall_straight_arches', arches=True, xr=(-10.146, 10.146), dz=0.0, half=10.146, cit_mur=True)      # straight wall between m10b and the massif, in line with the long pan of m10b (9 Dec): in the kit frame of m10b it runs from x 15.494 to 35.785
ALL['citadel_m7'] = dict(key='jerusalem_citadel_fort_m7', old='jerusalem_wall_straight_arches', arches=True, xr=(-14.0, 14.0), dz=0.0, half=14.0, cit_mur=True)      # 19 Dec (author's sketch): straight north-south, 28 m from p2 (z -40) to the stub of m6c (z -68); half 14 = crenels astride both joints (kit phase 2 + 4k)
#      # 18 Dec (author, doc 32): the m6c end follows the south-west block 11 m east; then (author: 'straight arches et m7 moins inclines') p2 and m7 on ONE line from the massif to m6c, 280.224 degrees: m7 27.86 m (first try that day: 28.83 m at 289.10) (was 27.29 m at 266.71, ci_taper (1.050, 0.0)); the wedges at both ends are filled by two fixed blocks
ALL['citadel_m1'] = dict(key='jerusalem_citadel_fort_m1', old='jerusalem_wall_straight', half=4.855, cit_m1=True)      # short wall between gate p1 and tower t1, oblique end against t1 (builder cit_m1.py)
ALL['citadel_m3a'] = dict(key='jerusalem_citadel_fort_m3a', old='jerusalem_wall_straight', half=6.575, cit_m1=True)     # short wall between tower t2 and wall m3b, square ends (builder cit_m3a.py)
ALL['citadel_m3b'] = dict(key='jerusalem_citadel_fort_m3b', old='jerusalem_wall_straight', half=16.25, cit_m1=True)     # wall in three pans between m3a and tower t3 (builder cit_m3b.py)
ALL['citadel_e1'] = dict(key='jerusalem_citadel_fort_e1', old='jerusalem_wall_straight', half=10.4, cit_m1=True)     # stair from the court up to the bastion block (builder cit_e1.py, 13 Dec)
ALL['citadel_massif'] = dict(key='jerusalem_citadel_fort_massif', old='jerusalem_wall_straight', half=22.0, cit_m1=True)     # solid block between t6, m10 and p2 (builder cit_bloc.py, 13 Dec)
ALL['citadel_m12'] = dict(key='jerusalem_citadel_fort_m12', old='jerusalem_wall_straight', half=15.0, cit_m1=True)     # solid block with a half-hexagon end, against t1 and m1 (builder cit_bloc.py, 13 Dec)
ALL['citadel_e2'] = dict(key='jerusalem_citadel_fort_e2', old='jerusalem_wall_straight', half=10.0, cit_m1=True)     # stair on the court side of m3a and m3b (builder cit_e2.py)
ALL['citadel_m6a'] = dict(key='jerusalem_citadel_fort_m6a', old='jerusalem_wall_straight', half=11.45, cit_m1=True)     # south-west corner wall of the bastion, two pans (builder cit_m6a.py)
ALL['citadel_m6b'] = dict(key='jerusalem_citadel_fort_m6b', old='jerusalem_wall_straight', arches=False, bloc=True, talus_h=10.0, talus_v=7.0, talus_o=1.1, xr=(-11.0, 11.0), dz=0.0, half=11.0, cit_mur=True, rampe=dict(z_top=9.0, y_top=15.15, z_block=9.6, deg=47.0, side=50.0, rise=17.0, glisse=8.0, glisse_images=(8, 90)),
                          physique=dict(boites=[(-40.0, 40.0, -6.0, 15.0, 9.3, 40.0), (11.0, 40.0, -6.0, 15.0, 0.0, 9.3), (-40.0, -11.0, -6.0, 15.0, 0.0, 9.3)], pousse=(0.6, 1.8), depart=(2, 55), sol=-0.25, retrait=0.8, bloc1=2.7, bloc2=3.0, nz_max=4, blocs_max=400, boites_bouts=[(-11.0, 11.0, -6.0, 9.0, 0.0, 9.3)]))     # west wall of the bastion, 22 m, against the bastion block (builder cit_mur.py)
ALL['citadel_m6c'] = dict(key='jerusalem_citadel_fort_m6c', old='jerusalem_wall_straight', half=10.25, cit_m1=True)     # north-west corner wall of the bastion, three pans (builder cit_m6c.py)
ALL['citadel_bastion'] = dict(key='jerusalem_citadel_fort_bastion', old='jerusalem_wall_straight', half=18.0, cit_m1=True)     # the solid block behind m6a, m6b, m6c (builder cit_bastion.py)
# 14 Dec (author: "fais les 7, murs pleins cote ville"): the seven angled / corner walls of the vanilla eastern_fort family, with the kit section (builder kit_biais.py).
# Plan read in the vanilla tech (ground_ad line = axis of the wall, 5 m behind the outer face line); 'half' is only used by the renders.
for _n in ('angled_joiner', 'external_angled_to_grid_joiner', 'external_grid_to_angled_joiner', 'internal_angled_to_grid_joiner', 'internal_grid_to_angled_joiner', 'external_corner', 'internal_corner'):
    ALL['biais_' + _n] = dict(key='jerusalem_fort_' + _n, old=None, half=20.0, cit_m1=True, biais='eastern_fort_' + _n)
# 14 Dec (author: the vanilla stepped bastion suits as a pilot): wall with a square bastion and a stair between a walkway at 15 m and a walkway at 25 m (builder kit_marche.py)
ALL['marche_up'] = dict(key='jerusalem_fort_straight_stepped_up_10m_square_bastion_a', old=None, half=10.0, cit_m1=True, marche=+1)
ALL['marche_down'] = dict(key='jerusalem_fort_straight_stepped_down_10m_square_bastion_a', old=None, half=10.0, cit_m1=True, marche=-1)
# 26 Dec (author: vanilla has bastions for engines, vanilla dimensions): straight wall with a solid square bastion, platform 12 x 8 m at walkway level (builder kit_plein.py)
ALL['plein'] = dict(key='jerusalem_fort_straight_with_solid_squared_bastion', old=None, half=10.0, cit_m1=True, marche=+1)
# 26 Dec: TEST piece for circulation: kit wall of 20 m with a WIDE straight stair (7.5 m, 20 m run, 37 degrees) on the city side, one state (builder kit_essai_esc.py)
ALL['essai_esc'] = dict(key='jerusalem_fort_straight_wide_stairs_test', old=None, half=10.0, cit_m1=True, marche=+1)
ALL['essai_esc4'] = dict(key='jerusalem_fort_straight_stairs_test_4m', old=None, half=10.0, cit_m1=True, marche=+1, esc_w=4.0)          # 26 Dec: the 7.5 m stair works in game, too wide for the author: narrower variants
ALL['essai_esc5'] = dict(key='jerusalem_fort_straight_stairs_test_5m', old=None, half=10.0, cit_m1=True, marche=+1, esc_w=5.0)
ALL['citadel_coin7s'] = dict(key='jerusalem_citadel_fort_coin_m7_sud', old='jerusalem_wall_straight', half=5.0, cit_m1=True)      # 18 Dec: fixed filling block, court side of the south end of m7 (cit_coin.py, doc 32)
ALL['citadel_coin7n'] = dict(key='jerusalem_citadel_fort_coin_m7_nord', old='jerusalem_wall_straight', half=5.0, cit_m1=True)      # 18 Dec: fixed filling block, court side of the north end of m7 (cit_coin.py, doc 32)
ALL['terreplein'] = dict(key='jerusalem_fort_straight_terreplein', old='jerusalem_wall_straight', half=10.0, xr=(-10.0, 10.0), dz=0.0, cit_mur=True, arches=False, bloc=True, terre=dict(talus=2.0, z_rampe=9.0, chute=4.0, plateau=4.0, marche=0.3), rampe=dict(z_top=9.3, y_top=15.0, z_block=9.9, deg=40.8, side=50.0, rise=17.0, glisse=8.0, glisse_images=(8, 90), plancher=-6.0, terre=dict(z_rampe=9.0, chute=4.0), mound_zc=1.5, mound_half=19.0), pente=dict(z0=-2.1, pente=0.4, plancher=-6.0), physique=dict(sol=-6.25, pousse=(1.8, 3.2), friction=0.5, friction_sol=1.0, coques=[[(x_, y_, z_) for x_ in (-60.0, 60.0) for (y_, z_) in ((-0.25, 60.0), (-0.25, -2.1), (-6.25, -17.1), (-6.25, -60.0), (-40.0, -60.0), (-40.0, 60.0))]], boites=[(-40.0, 40.0, -20.0, 14.85, 9.3, 40.0)]))      # 18 Dec evening (author): wall as high as the straight, no walkway platform: the ground (TEd terrain texture, terrain_blend) at rampart level on the court side, flat then a ramp down 4 m over 9 m like eastern_fort_small_wall scaled; battered foundation over the whole height up to the cornice, foot 2.0 m forward
# 20 Dec (author): terre-plein salient corner, footprint of eastern_fort_external_corner (ends (0;0) and (-20;20)), section of the terre-plein straight, corner chain only, mitred ramps (builder kit_biais_terre.py)
ALL['terreplein_corner'] = dict(key='jerusalem_fort_external_corner_terreplein', old=None, half=20.0, cit_m1=True, biais='eastern_fort_external_corner', terre=dict(ALL['terreplein']['terre']))
# 21 Dec (author: "et si on faisait nos propres ponts ?"): stone bridges with real platforms, footprint of the vanilla bridge_stone_1 (29.46 x 16.2 m of deck), one state (builder kit_pont.py, doc 44)
ALL['coude'] = dict(key='jerusalem_fort_gate_elbow', old='jerusalem_wall_straight', half=15.0, cit_m1=True)          # 23 Dec (author): one indestructible piece near the citadel, wall + elbow in line with the turned gateway (121.2 deg) + a walked stair on the city side (builder cit_coude.py)
ALL['pont'] = dict(key='jerusalem_fort_bridge_stone', old=None, half=15.0, cit_m1=True, pont=dict(deg=0.0))
ALL['pont_demi'] = dict(key='jerusalem_fort_bridge_stone_half', old=None, half=15.0, cit_m1=True, pont=dict(deg=0.0, hl=7.365, arches=1))          # 22 Dec: half-length module (14.73 m), one arch
ALL['pont_demi_r12'] = dict(key='jerusalem_fort_bridge_stone_half_ramp_12', old=None, half=15.0, cit_m1=True, pont=dict(deg=12.0, hl=7.365, arches=1))
ALL['pont_demi_r15'] = dict(key='jerusalem_fort_bridge_stone_half_ramp_15', old=None, half=15.0, cit_m1=True, pont=dict(deg=15.0, hl=7.365, arches=1))
ALL['pont_r12'] = dict(key='jerusalem_fort_bridge_stone_ramp_12', old=None, half=15.0, cit_m1=True, pont=dict(deg=12.0))
ALL['pont_r15'] = dict(key='jerusalem_fort_bridge_stone_ramp_15', old=None, half=15.0, cit_m1=True, pont=dict(deg=15.0))
# 29 Dec (author: 'on peut creer des ponts (larges) ne pas remplacer ceux qui existent deja'): passage of 24 m for siege engines (in game: a ram needs 22 m of flat relief; one relief cell of margin)
ALL['pont_large'] = dict(key='jerusalem_fort_bridge_stone_wide', old=None, half=15.0, cit_m1=True, pont=dict(deg=0.0, hw=12.0, claveaux=True, details=True, ressaut=(1.5, 0.45)))
# 28 Dec (author: "pour damascus gate 2 petites pieces indestructibles"): the two links of the Damascus gate, kit section, ONE piece, one state (builder kit_biais.py with 'lien').
# The gate ends at x +-28 of its own frame; the kit pieces left it 48.28 m. NE: external_grid_to_angled_joiner with its angled pan 3.858 m shorter; SW: 4.426 m of wall
# at 45 degrees in place of angled_joiner (8.284 m). Same origin and rotation as the piece each one replaces. axe = axis of the wall (game x, z); porte = the axis end at the gate.
import math as _m
_d = (28.0 - (10.0 + 10.0 * _m.sqrt(2))) / _m.sqrt(2)
ALL['damas_ne'] = dict(key='jerusalem_fort_gate_damascus_link_grid', old=None, half=20.0, cit_m1=True, biais='eastern_fort_external_grid_to_angled_joiner',
                       lien=dict(axe=[(5.0, 0.0), (5.0, -17.928932188134524), (20 - 2.5 * _m.sqrt(2) - _d, -(40 - 7.5 * _m.sqrt(2)) + _d)], porte=-1, dock=[6.562, -10.877, 6.562, -10.625, -1.0, 0.0]))          # dock: the vanilla segment of the grid pan (biais_cfg.VAN_DOCK)
_l = (30.0 * _m.sqrt(2) - 10.0 - 28.0) / _m.sqrt(2)
ALL['damas_sw'] = dict(key='jerusalem_fort_gate_damascus_link_short', old=None, half=20.0, cit_m1=True, biais='eastern_fort_angled_joiner',
                       lien=dict(axe=[(-2.5 * _m.sqrt(2), 7.5 * _m.sqrt(2)), (-2.5 * _m.sqrt(2) - _l, 7.5 * _m.sqrt(2) + _l)], porte=-1))
for _v in ALL.values():
    for _f in ('toit', 'hourds', 'narrow', 'porte', 'arches'): _v.setdefault(_f, False)
    _v.setdefault('half', 10.0)            # half length of a wall (x): 10 m for the kit, longer for the citadel walls
    _v.setdefault('esc4', None)            # 27 Dec: one flight of 15 m at 45 degrees along the wall, 4 m lane, landing of 4.7 m ('pierre' or 'bois')
    _v.setdefault('esc', None)             # escalier a deux volees cote ville : 'pierre' ou 'bois'
CFG = ALL[KIT]
W = '/root/w/geo/kit2'
def blend(kit): return f'{W}/straight2.blend' if kit == 'straight' else f'{W}/{kit}2.blend'
def test(kit): return f'{W}/jeu_test' if kit == 'straight' else f'{W}/jeu_test_{kit}'
BLEND = blend(KIT); SALE = BLEND.replace('.blend', '_sale.blend'); COLL = (CFG['key'] + '_reconstruction')[:63]; KEY = CFG['key']          # Blender cuts a name at 63 characters (the two stepped bastions are longer)
TEST = test(KIT); TECH0 = f"/root/w/kit_final/{KEY}/{KEY}_tech.cs2.parsed"
TECH = f"{TEST}/{KEY}/{KEY}_tech.cs2.parsed" if os.path.exists(f"{TEST}/{KEY}/{KEY}_tech.cs2.parsed") else TECH0     # copie de test du tech si elle existe
R = '' if KIT == 'straight' else KIT + '_'      # prefixe des rendus
# murs reconstruits : cle du jeu -> prefixe de leurs fichiers intacts de test
NEW = {v['key']: f"{test(k)}/{v['key']}/{v['key']}_" for k, v in ALL.items() if not k.startswith('tower') and os.path.exists(f"{test(k)}/{v['key']}/{v['key']}_piece01_destruct01.rigid_model_v2")}
HALF = {v['key']: v['half'] for v in ALL.values()}
def fam_suf(key):
    """family and suffix of a wall key, for the names of its bridging columns: <fam>_bridgingcolumn<suf>_left / _right"""
    if '_straight' in key: fam = key.split('_straight')[0]; return fam, key.replace(fam + '_straight', '')
    fam = 'jerusalem_citadel_fort'; return fam, key[len(fam):]

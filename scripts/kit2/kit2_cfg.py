import os
KIT = os.environ.get('KIT', 'straight')
ALL = {'straight': dict(key='jerusalem_fort_straight', old='jerusalem_wall_straight'),
       'tower': dict(key='jerusalem_fort_tower', old='jerusalem_wall_tower'),
       'straight_toit': dict(key='jerusalem_fort_straight_toit', old='jerusalem_wall_straight_toit', toit=True),
       'straight_hourds': dict(key='jerusalem_fort_straight_hourds', old='jerusalem_wall_straight_hourds', hourds=True),
       'straight_stairs_door': dict(key='jerusalem_fort_straight_stairs_door', old='jerusalem_wall_straight_stairs_door', porte=True),
       'straight_stairs_door_toit': dict(key='jerusalem_fort_straight_stairs_door_toit', old='jerusalem_wall_straight_stairs_door_toit', porte=True, toit=True),
       'straight_stairs_stone': dict(key='jerusalem_fort_straight_stairs_stone', old='jerusalem_wall_straight_stairs_stone', esc='pierre'),
       'straight_stairs_wood': dict(key='jerusalem_fort_straight_stairs_wood', old='jerusalem_wall_straight_stairs_wood', esc='bois'),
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
       'citadel_straight': dict(key='jerusalem_citadel_fort_straight', old='jerusalem_citadel_straight', arches=True)}
for _v in ALL.values():
    for _f in ('toit', 'hourds', 'narrow', 'porte', 'arches'): _v.setdefault(_f, False)
    _v.setdefault('esc', None)             # escalier a deux volees cote ville : 'pierre' ou 'bois'
CFG = ALL[KIT]
W = '/root/w/geo/kit2'
def blend(kit): return f'{W}/straight2.blend' if kit == 'straight' else f'{W}/{kit}2.blend'
def test(kit): return f'{W}/jeu_test' if kit == 'straight' else f'{W}/jeu_test_{kit}'
BLEND = blend(KIT); SALE = BLEND.replace('.blend', '_sale.blend'); COLL = CFG['key'] + '_reconstruction'; KEY = CFG['key']
TEST = test(KIT); TECH0 = f"/root/w/kit_final/{KEY}/{KEY}_tech.cs2.parsed"
TECH = f"{TEST}/{KEY}/{KEY}_tech.cs2.parsed" if os.path.exists(f"{TEST}/{KEY}/{KEY}_tech.cs2.parsed") else TECH0     # copie de test du tech si elle existe
R = '' if KIT == 'straight' else KIT + '_'      # prefixe des rendus
# murs reconstruits : cle du jeu -> prefixe de leurs fichiers intacts de test
NEW = {v['key']: f"{test(k)}/{v['key']}/{v['key']}_" for k, v in ALL.items() if not k.startswith('tower') and os.path.exists(f"{test(k)}/{v['key']}/{v['key']}_piece01_destruct01.rigid_model_v2")}

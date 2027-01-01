# -*- coding: utf-8 -*-
"""Jeu final des fichiers logiques du kit, sous les nouvelles cles `_fort_` (collage WCE) :
- murs droits et porte simple : logique existante (gabarit vanilla) ; plateformes d'escalier remises dans le sens horaire
  (vanilla) ; collision des escaliers ajoutee (solides sous chaque plateforme d'escalier, jusqu'au sol) ;
- tour, tour-porte, porte de Damas : kit_fort_logic.py (niveau intact) + niveaux endommage / detruit ajoutes par kit_destruction.
Sortie : /root/w/kit_final/<cle>/<cle>_tech.cs2.parsed et _zone_tech.xml."""
import sys, os, copy, struct, shutil, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/cit')
import cs2rw
exec(open('/root/w/cit/citadel_fort_geom.py').read())
SRC = '/mnt/user-data/uploads/attila modding/jerusalem_remparts/'
OUT = '/root/w/kit_final'; os.makedirs(OUT, exist_ok=True)
VZONE = open('/root/w/eastern_fort_straight/game_files/eastern_fort_straight_zone_tech.xml').read()
RENAME = {
    'jerusalem_wall_straight': 'jerusalem_fort_straight', 'jerusalem_wall_straight_arches': 'jerusalem_fort_straight_arches',
    'jerusalem_wall_straight_hourds': 'jerusalem_fort_straight_hourds', 'jerusalem_wall_straight_narrow': 'jerusalem_fort_straight_narrow',
    'jerusalem_wall_straight_stairs_door': 'jerusalem_fort_straight_stairs_door', 'jerusalem_wall_straight_stairs_door_toit': 'jerusalem_fort_straight_stairs_door_toit',
    'jerusalem_wall_straight_stairs_stone': 'jerusalem_fort_straight_stairs_stone', 'jerusalem_wall_straight_stairs_wood': 'jerusalem_fort_straight_stairs_wood',
    'jerusalem_wall_straight_toit': 'jerusalem_fort_straight_toit', 'jerusalem_citadel_straight': 'jerusalem_citadel_fort_straight',
    'jerusalem_wall_gateway': 'jerusalem_fort_gateway', 'jerusalem_wall_tower': 'jerusalem_fort_tower',
    'jerusalem_wall_gatehouse': 'jerusalem_fort_gatehouse', 'jerusalem_wall_gate_damascus': 'jerusalem_fort_gate_damascus'}

def area_xz(vs): return sum(vs[i][0] * vs[(i + 1) % len(vs)][2] - vs[(i + 1) % len(vs)][0] * vs[i][2] for i in range(len(vs))) / 2

def tris_of(coll):
    V = coll['verts']; out = []
    for fb in coll['faces']:
        i0, i1, i2 = struct.unpack_from('<3I', fb, 5); out.append([tuple(V[i0]), tuple(V[i1]), tuple(V[i2])])
    return out

def solid_under(h, verts3):
    """solide sous une plateforme (escalier, palier) : dessus = la plateforme, dessous au sol, cotes verticaux"""
    top = [tuple(v) for v in verts3]; bot = [(v[0], 0.0, v[2]) for v in verts3]
    if area_xz(top) > 0: top, bot = top[::-1], bot[::-1]          # sens horaire vu de dessus (xz)
    h.poly(top); h.poly(bot[::-1])
    n = len(top)
    for i in range(n):
        a, b = i, (i + 1) % n
        if abs(top[a][1] - bot[a][1]) < 1e-4 and abs(top[b][1] - bot[b][1]) < 1e-4: continue
        h.poly([bot[a], bot[b], top[b], top[a]])

def fix_and_collide(d, stairs):
    rep = {'inverses': 0, 'tri_escalier': 0}
    lvl0 = d['pieces'][0]['destructs'][0]
    stair_sig = [tuple(tuple(round(c, 3) for c in v) for v in p['verts']) for p in lvl0['platforms']['polys'] if max(v[2] for v in p['verts']) > 9.05] if stairs else []
    for pc in d['pieces']:
        for de in pc['destructs']:
            for p in de['platforms']['polys']:
                if area_xz(p['verts']) > 0: p['verts'] = p['verts'][::-1]; rep['inverses'] += 1   # horaire vu de dessus (vanilla)
            if pc['name'] != 'piece01' or not stairs: continue
            h = Hull(); h.tris = tris_of(de['collision'])
            n0 = len(h.tris); add = 0
            for p in de['platforms']['polys']:
                sig = tuple(tuple(round(c, 3) for c in v) for v in p['verts']); sig_r = tuple(reversed(sig))
                if any(set(sig) == set(s) for s in stair_sig):
                    solid_under(h, p['verts']); add += 1
            if add:
                c = de['collision']; nc, opened = h.encode(c['name'], c['node_index'])
                nc['u2'] = c['u2']; de['collision'] = nc; rep['tri_escalier'] += len(nc['faces']) - len(c['faces'])
    return rep

if __name__ == '__main__':
    report = {}
    for old, new in RENAME.items():
        os.makedirs(f'{OUT}/{new}', exist_ok=True)
        f = f'{SRC}{old}/{old}_tech.cs2.parsed'
        if os.path.exists(f):
            d = cs2rw.read(open(f, 'rb').read())
            rep = fix_and_collide(d, stairs='stairs' in old)
            if 'narrow' in old:      # bouts vanilla a x +-7,992 contre la plateforme etroite a x +-8,0 : sommets alignes
                for pc in d['pieces'][1:]:
                    for de in pc['destructs']:
                        for p in de['platforms']['polys']:
                            for v in p['verts']:
                                if abs(abs(v[0]) - 8.0) < 0.02: v[0] = 8.0 if v[0] > 0 else -8.0
            b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
            open(f'{OUT}/{new}/{new}_tech.cs2.parsed', 'wb').write(b)
            z = f'{SRC}{old}/{old}_zone_tech.xml'
            open(f'{OUT}/{new}/{new}_zone_tech.xml', 'w').write(open(z).read() if os.path.exists(z) else VZONE)
            report[new] = dict(rep, source=old, octets=len(b))
        else:
            lg = f'/root/w/kit_logic/{new}'
            for fn in os.listdir(lg): shutil.copy(f'{lg}/{fn}', f'{OUT}/{new}/{fn}')
            report[new] = dict(source='kit_fort_logic.py (nouveau)')
        print(new, report[new])
    json.dump({'renommage': RENAME, 'rapport': report}, open(f'{OUT}/rapport_logique.json', 'w'), indent=1)

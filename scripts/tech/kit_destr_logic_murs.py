# -*- coding: utf-8 -*-
"""Niveaux endommage / detruit de la logique des murs droits (30/11), recalcules sur NOS modeles d'etat (kit_destruction.py),
a la place des niveaux d'eastern_fort_straight qui allaient avec les modeles vanilla.
Regles reprises du vanilla (eastern_fort_straight_tech.cs2.parsed, lu) :
- endommage : contour dur garde, ground_ad retire ; chemin de ronde garde a l'arriere de la breche (anneaux de l'intact coupes a
  z >= zr) la ou le modele a encore son sol sans obstacle (verifie point par point) ; gravats du pied = plateformes (drapeaux 0,1,0) ;
  lignes de tir LowWall au bord casse + Overflow, LowWall z 8,5 / Overflow z 7,5 cote ville ; escaliers et tuyaux gardes s'ils
  sont intacts ; collision = boites rabotees a la hauteur du modele endommage (+ solides sous les escaliers gardes) ;
- detruit : pas de contour dur ni de lignes ; plateformes de gravats (0,1,0) en triangles sur le modele detruit ; colonnes de
  raccord vanilla aux deux bouts ; collision rabotee.
Les bouts (piece02 / piece03) gardent leurs niveaux vanilla. Usage : python3 kit_destr_logic_murs.py [cle ...]"""
import sys, os, json, copy, math, collections
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/cit')
import numpy as np, cs2rw
import kit_fort_logic as K, kit_destr_logic as KD
exec(open('/root/w/cit/citadel_fort_geom.py').read())
FIN = '/root/w/kit_final'; DST = '/root/w/kit_destr'; WY = 15.0
from kit_final_logic import solid_under, area_xz

KEYS = {k: dict(zr=3.0) for k in ['jerusalem_fort_straight', 'jerusalem_fort_straight_arches', 'jerusalem_fort_straight_hourds', 'jerusalem_fort_straight_stairs_door',
                                  'jerusalem_fort_straight_stairs_door_toit', 'jerusalem_fort_straight_stairs_stone', 'jerusalem_fort_straight_stairs_wood',
                                  'jerusalem_fort_straight_toit', 'jerusalem_citadel_fort_straight']}
KEYS['jerusalem_fort_straight_narrow'] = dict(zr=1.6)
OLD = {'jerusalem_citadel_fort_straight': 'jerusalem_citadel_straight'}
def intact_model(key):
    old = OLD.get(key, key.replace('jerusalem_fort_', 'jerusalem_wall_'))
    return f'/root/w/out/{old}/{old}_piece01_destruct01.rigid_model_v2'
HEAP = (-9.5, 9.5, -10.5, -2.2)

def clip_z(verts, zr):
    """polygone convexe 3D (plateforme) coupe par le demi-espace z >= zr (y interpole)"""
    out = []
    for i in range(len(verts)):
        P, Q = verts[i], verts[(i + 1) % len(verts)]
        fp, fq = P[2] - zr, Q[2] - zr
        if fp >= -1e-9: out.append(list(P))
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            t = fp / (fp - fq); out.append([P[k] + (Q[k] - P[k]) * t for k in range(3)])
    return out

def plane_y(verts):
    """y(x, z) du plan d'une plateforme (moindres carres)"""
    A = np.array([[v[0], v[2], 1.0] for v in verts]); b = np.array([v[1] for v in verts])
    c, *_ = np.linalg.lstsq(A, b, rcond=None); return lambda x, z: c[0] * x + c[1] * z + c[2]

def floor_ok3(M, x, z, yexp, head=1.8):
    y = M.ys(x, z)
    return bool(len(y)) and bool((np.abs(y - yexp) < 0.2).any()) and not bool(((y > yexp + 0.2) & (y < yexp + head)).any())

def check_poly(M, verts):
    ring = [(v[0], v[2]) for v in verts]; f = plane_y(verts)
    pts = KD.grid_in(ring); bad = [p for p in pts if not floor_ok3(M, p[0], p[1], f(*p))]
    return len(pts), bad

def platform3(verts, flags=(0, 0, 0)):
    vv = [list(map(float, v)) for v in verts]
    if area_xz(vv) > 0: vv = vv[::-1]                                    # horaire vu de dessus (vanilla)
    return {'normal': K.poly_normal(vv), 'verts': vv, 'flags': list(flags)}

def efl_broken(rings2, zr, dn, H=10.0):
    """comme KD.efl_damaged, bord casse a z = zr (debut du chemin de ronde garde)"""
    out = []
    for r in rings2:
        zs = [p[1] for p in r]; xs = [p[0] for p in r]
        if abs(min(zs) - zr) > 1e-6: continue
        for k in range(int(math.floor(min(xs))), int(math.ceil(max(xs)))):
            for dz, act in ((0.66, 0), (1.66, 3), (2.66, 3)):
                s = [k + 0.75, WY, zr + dz]; t = [k + 0.25, WY, zr + dz]
                if K.parent(s, [r]) is not None and K.parent(t, [r]) is not None: out.append((act, s, t, (0.0, 0.0, -0.38)))
    for zc, act in ((8.5, 0), (7.5, 3)):
        for r in rings2:
            xs = [p[0] for p in r]; zs = [p[1] for p in r]
            if not (min(zs) - 1e-6 <= zc <= max(zs) + 1e-6): continue
            a, b = [max(min(xs), -H) + 0.16, WY, zc], [min(max(xs), H) - 0.16, WY, zc]
            if b[0] - a[0] > 0.6 and K.parent(a, [r]) is not None and K.parent(b, [r]) is not None: out.append((act, a, b, (0.0, 0.0, 0.38)))
    return out

def boxes_wall(zr):
    return [(-10, 10, -2.0, -0.1, 0.0, 2.5), (-10, 10, -0.1, zr, 0.0, WY), (-10, 10, zr, 9.3, 0.0, WY), (-10, 10, -0.1, 0.6, WY, 16.8)]

def collision(boxes, stair_polys, name, node):
    h = K.Hull()
    for (x0, x1, z0, z1, y0, y1) in boxes: h.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, K.L3)
    for v in stair_polys: solid_under(h, v)
    c, opened = h.encode(name, node); return c

def build(key, P):
    path = f'{FIN}/{key}/{key}_tech.cs2.parsed'; d = cs2rw.read(open(path, 'rb').read())
    p1 = d['pieces'][0]; intact = p1['destructs'][0]; H = 10.0; zr = P['zr']; rep = {}
    # intact des variantes a escaliers : faces de collision ajoutees sous les escaliers (kit_final_logic) sans fumee rattachee ;
    # on refait la partition vanilla (chaque face -> emetteur le plus proche)
    if intact['vfx'] and sorted(i for l in intact['vfx_att'] for i in l) != list(range(len(intact['collision']['faces']))):
        intact['vfx_att'] = KD.vfx_attach(intact['collision'], intact['vfx']); rep['intact_fumees_rattachees'] = True
    M2 = KD.Model(f'{DST}/{key}/{key}_piece01_destruct02.rigid_model_v2'); M3 = KD.Model(f'{DST}/{key}/{key}_piece01_destruct03.rigid_model_v2')
    M1 = KD.Model(intact_model(key))      # reference : points deja « sans sol / obstrues » dans l'intact (garde-corps d'escalier...)
    # ---- endommage
    dn = 'piece01_destruct02'; kept = []; dropped = []; stairs = []
    for p in intact['platforms']['polys']:
        v = clip_z(p['verts'], zr)
        if len(v) < 3 or abs(area_xz(v)) < 0.5: dropped.append('breche'); continue
        n, bad = check_poly(M2, v); n1, bad1 = check_poly(M1, v)
        if n and len(bad) <= len(bad1) + max(1, 0.03 * n): kept.append((v, tuple(p['flags'])))
        else: dropped.append(f'sol {len(bad)}/{n} (intact {len(bad1)})')
        if p['flags'][1] == 1 and kept and kept[-1][0] is v: stairs.append(v)
    heap = KD.rubble_platforms(M2, H, HEAP[2], HEAP[3], step=5.0)                # densite vanilla (4 triangles de gravats)
    heap = [q for q in heap if all(HEAP[0] <= vv[0] <= HEAP[1] for vv in q['verts'])]
    polys = [platform3(v, f) for v, f in kept] + heap
    rings2 = [[(vv[0], vv[2]) for vv in v] for v, f in kept if f[1] == 0]
    E = K.efls(efl_broken(rings2, zr, dn), rings2, dn)
    lines = [dict(copy.deepcopy(l), name=l['name'].replace('piece01_destruct01', dn)) for l in intact['lines'] if l['type'] == 5]
    pipes = []
    for pp in intact['pipes']:
        ex = pp['verts'][2:]
        if all(K.parent(v, rings2) is not None for v in ex): pipes.append(dict(copy.deepcopy(pp), name=pp['name'].replace('piece01_destruct01', dn)))
    b2 = KD.clip_boxes(M2, boxes_wall(zr))
    lv2 = K.level(dn, 1, collision(b2, stairs, f'{dn}_collision3d', 60), lines, copy.deepcopy(intact['nogo']), [], KD.bbox_of(M2, H), E, pipes, [])
    lv2['platforms'] = {'polys': polys, 'parent': K.NONE}
    lv2['vfx'] = KD.fire_vfx(M2, KD.VFX_DMG); lv2['vfx_att'] = KD.vfx_attach(lv2['collision'], lv2['vfx'])
    rep['endommage'] = dict(plateformes=len(polys), chemin_de_ronde=len(kept), gravats_pied=len(heap), retirees=dropped,
                            lignes=dict(collections.Counter(e['action'] for e in E)), sans_parent=sum(1 for e in E if e['parent'] is None),
                            tuyaux=f"{len(pipes)}/{len(intact['pipes'])}", escaliers=len(stairs), collision_tri=len(lv2['collision']['faces']))
    # ---- detruit
    dn = 'piece01_destruct03'
    vref = next(de for de in p1['destructs'] if de['index'] == 2)            # niveau vanilla actuel : colonnes de raccord
    plats = KD.rubble_platforms(M3, H, float(M3.lo[2]), float(M3.hi[2]), step=6.0)    # densite vanilla (24 triangles)
    b3 = KD.clip_boxes(M3, boxes_wall(zr))
    lv3 = K.level(dn, 2, collision(b3, [], f'{dn}_collision3d', 61), [], [], [], KD.bbox_of(M3, H), [], [], [], frefs=copy.deepcopy(vref['file_refs']))
    lv3['platforms'] = {'polys': plats, 'parent': K.NONE}
    lv3['vfx'] = KD.fire_vfx(M3, KD.VFX_DES, ground=True); lv3['vfx_att'] = KD.vfx_attach(lv3['collision'], lv3['vfx'])
    ys = [v[1] for p in plats for v in p['verts']]
    rep['detruit'] = dict(plateformes_gravats=len(plats), y=[round(min(ys), 2), round(max(ys), 2)] if ys else None, collision_tri=len(lv3['collision']['faces']),
                          colonnes=[f['file'] for f in lv3['file_refs']], fumees=len(lv3['vfx']))
    rep['endommage']['fumees'] = len(lv2['vfx'])
    # ---- assemblage : intact inchange, nouveaux niveaux 2 et 3, noeuds de collision uniques
    old2 = next(de for de in p1['destructs'] if de['index'] == 1); old3 = vref
    lv2['collision']['node_index'] = old2['collision']['node_index']; lv3['collision']['node_index'] = old3['collision']['node_index']
    for k_ in ('vfx2', 'vfx2_att'): lv2[k_] = []; lv3[k_] = []
    p1['destructs'] = [intact, lv2, lv3]
    allbb = None
    for pc in d['pieces']:
        for de in pc['destructs']:
            b = de['bbox']; allbb = b[:] if allbb is None else [min(allbb[0], b[0]), min(allbb[1], b[1]), min(allbb[2], b[2]), max(allbb[3], b[3]), max(allbb[4], b[4]), max(allbb[5], b[5])]
    d['bbox'] = allbb
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
    open(path, 'wb').write(b)
    nodes = [de['collision']['node_index'] for pc in d['pieces'] for de in pc['destructs'] if de['collision']['node_index'] != K.NONE]
    rep['noeuds_uniques'] = len(nodes) == len(set(nodes)); rep['octets'] = len(b)
    return rep

if __name__ == '__main__':
    keys = sys.argv[1:] or list(KEYS)
    R = {}
    for k in keys:
        R[k] = build(k, KEYS[k]); print(k, json.dumps(R[k], ensure_ascii=False))
    old = json.load(open(f'{FIN}/rapport_destruction_logique.json')) if os.path.exists(f'{FIN}/rapport_destruction_logique.json') else {}
    old.update(R); json.dump(old, open(f'{FIN}/rapport_destruction_logique.json', 'w'), indent=1, ensure_ascii=False)

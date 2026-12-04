# -*- coding: utf-8 -*-
"""Logique complete (intact + endommage + detruit) de la tour, de la tour-porte et de la porte de Damas du kit.
Niveau intact : kit_fort_logic.py (inchange, sauf tour-porte : breteche fondue dans piece01 et Damas sans piece05).
Niveaux ajoutes, lus sur les modeles produits par kit_destruction.py (et non devines) :
- piece01_destruct02 (endommage) : comme piece01_destruct02 d'eastern_fort_straight -> contour dur garde, ground_ad retire,
  chemin de ronde garde la ou le modele a encore son sol a y 15 sans obstacle au-dessus (verifie point par point),
  lignes de tir LowWall (0) au bord casse + Overflow (3) a +1 et +2 m, plus LowWall z 8,5 / Overflow z 7,5 cote ville,
  plus de creneaux (18-21), plus d'emetteurs de fleches (etages detruits) ; tuyaux de la tour gardes (pied et passage intacts) ;
  collision = boites de l'intact rabotees a la hauteur reelle du modele endommage.
- piece01_destruct03 (detruit, tour seulement) : comme piece01_destruct03 vanilla -> pas de contour dur ni no-go, pas de lignes,
  plateformes de gravats (drapeaux 0,1,0) en triangles posees sur le modele detruit, colonnes de raccord vanilla aux deux bouts,
  collision rabotee.
- bouts et vantaux : niveaux vanilla complets (destruct02 des bouts d'eastern_fort_straight, vantaux piece02 d'eastern_fort_gateway_e).
Sortie : /root/w/kit_final/<cle>/ (tech.cs2.parsed + zone_tech.xml) et rapport_destruction_logique.json."""
import sys, os, json, copy, math, collections, shutil
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/cit'); sys.path.insert(0, '/root/w/rmv2_anim_blender_import_export-1.22.4/io_scene_rmv2')
import numpy as np
import rmv2_format as rf
import cs2rw
import kit_fort_logic as K

DST = '/root/w/kit_destr'; FIN = '/root/w/kit_final'
NONE = K.NONE; WY = K.WY; L3 = K.L3
ST = K.ST

# ---------------------------------------------------------------- lecture des modeles (LOD0, repere du jeu)
class Model:
    def __init__(s, path):
        m = rf.load(open(path, 'rb').read()); T = []
        for mm in m.lods[0].models:
            p = mm.mesh.positions[:, :3].astype(np.float64) + np.array(mm.material.pivot, np.float64)
            T.append(p[mm.mesh.indices.reshape(-1, 3)])
        s.T = np.concatenate(T)
        s.xmin = s.T[:, :, 0].min(1); s.xmax = s.T[:, :, 0].max(1); s.zmin = s.T[:, :, 2].min(1); s.zmax = s.T[:, :, 2].max(1)
        allp = s.T.reshape(-1, 3); s.lo = allp.min(0); s.hi = allp.max(0)
    def ys(s, x, z):
        """hauteurs de toutes les surfaces du modele a la verticale de (x, z)"""
        m = (s.xmin <= x + 1e-6) & (s.xmax >= x - 1e-6) & (s.zmin <= z + 1e-6) & (s.zmax >= z - 1e-6)
        if not m.any(): return np.zeros(0)
        t = s.T[m]; a, b, c = t[:, 0], t[:, 1], t[:, 2]
        v0x, v0z = b[:, 0] - a[:, 0], b[:, 2] - a[:, 2]; v1x, v1z = c[:, 0] - a[:, 0], c[:, 2] - a[:, 2]
        px, pz = x - a[:, 0], z - a[:, 2]; den = v0x * v1z - v1x * v0z
        ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1.0)
        u = (px * v1z - v1x * pz) / den; v = (v0x * pz - px * v0z) / den
        ins = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        return (a[:, 1] + u * (b[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1]))[ins]
    def top(s, x, z):
        y = s.ys(x, z); return float(y.max()) if len(y) else None

def grid_in(ring, step=0.5, inset=0.15):
    xs = [p[0] for p in ring]; zs = [p[1] for p in ring]; out = []
    x = min(xs) + inset
    while x <= max(xs) - inset + 1e-9:
        z = min(zs) + inset
        while z <= max(zs) - inset + 1e-9:
            if K.inside((x, z), ring, eps=0.0) and all(math.dist((x, z), q) > inset * 0.9 for q in ring): out.append((x, z))
            z += step
        x += step
    return out

def floor_ok(M, x, z, head=1.8):
    y = M.ys(x, z)
    return bool(len(y)) and bool((np.abs(y - WY) < 0.15).any()) and not bool(((y > WY + 0.15) & (y < WY + head)).any())

def check_rings(M, rings):
    res = []
    for r in rings:
        pts = grid_in(r); bad = [p for p in pts if not floor_ok(M, *p)]
        res.append((len(pts), bad))
    return res

def clip_boxes(M, boxes, q=25):
    """boites (x0, x1, z0, z1, y0, y1) ou prismes ('poly', pts, y0, y1) de l'intact, rabotes : dessus = quantile q des hauteurs du
    modele sur l'emprise (jamais plus haut qu'avant) ; retires s'il reste moins de 10 cm"""
    out = []
    for e in boxes:
        if e[0] == 'poly':
            pts, y0, y1 = e[1], e[2], e[3]; xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
            samp = [(x, z) for x in np.linspace(min(xs) + 0.05, max(xs) - 0.05, max(2, int((max(xs) - min(xs)) / 0.5) + 1))
                    for z in np.linspace(min(zs) + 0.05, max(zs) - 0.05, max(2, int((max(zs) - min(zs)) / 0.5) + 1)) if K.inside((x, z), pts, eps=0.0)]
        else:
            (x0, x1, z0, z1, y0, y1) = e
            nx, nz = max(2, int((x1 - x0) / 0.5) + 1), max(2, int((z1 - z0) / 0.5) + 1)
            samp = [(x0 + 0.05 + (x1 - x0 - 0.1) * i / (nx - 1), z0 + 0.05 + (z1 - z0 - 0.1) * j / (nz - 1)) for i in range(nx) for j in range(nz)]
        tops = [(M.top(x, z) or 0.0) for x, z in samp] or [0.0]
        top = min(y1, float(np.percentile(tops, q)))
        if top - y0 >= 0.1: out.append(('poly', pts, y0, round(top, 3)) if e[0] == 'poly' else (x0, x1, z0, z1, y0, round(top, 3)))
    return out

def coll_from(boxes, name, node):
    h = K.Hull()
    for e in boxes:
        if e[0] == 'poly': h.prism(K.cw(e[1]), e[2], e[3], L3)
        else:
            (x0, x1, z0, z1, y0, y1) = e; h.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, L3)
    c, opened = h.encode(name, node); return c

# ---------------------------------------------------------------- lignes de tir de l'etat endommage
def efl_damaged(B, rings, dn):
    """schema de piece01_destruct02 d'eastern_fort_straight : segments de 0,5 m tous les metres (x k+0,75 -> k+0,25),
    LowWall a 0,66 m du bord exterieur casse, Overflow a +1 et +2 m (vers -z) ; LowWall z 8,5 et Overflow z 7,5 vers la ville.
    Bord exterieur casse = anneaux dont le bord exterieur est la face de la courtine (z 0,5) ; les autres sont adosses a un massif."""
    out = []; H = B['half']
    for r in rings:
        zs = [p[1] for p in r]; xs = [p[0] for p in r]; ze = min(zs)
        if abs(ze - 0.5) > 1e-6: continue
        for k in range(int(math.floor(min(xs))), int(math.ceil(max(xs)))):
            for dz, act in ((0.66, 0), (1.66, 3), (2.66, 3)):
                s = [k + 0.75, WY, ze + dz]; t = [k + 0.25, WY, ze + dz]
                if K.parent(s, [r]) is not None and K.parent(t, [r]) is not None: out.append((act, s, t, (0.0, 0.0, -0.38)))
    for zc, act in ((8.5, 0), (7.5, 3)):           # rangees continues cote ville, coupees par anneau traverse
        for r in rings:
            xs = [p[0] for p in r]; zs = [p[1] for p in r]
            if not (min(zs) - 1e-6 <= zc <= max(zs) + 1e-6): continue
            a, b = [max(min(xs), -H) + 0.16, WY, zc], [min(max(xs), H) - 0.16, WY, zc]
            if b[0] - a[0] > 0.6 and K.parent(a, [r]) is not None and K.parent(b, [r]) is not None: out.append((act, a, b, (0.0, 0.0, 0.38)))
    return K.efls(out, rings, dn)

# ---------------------------------------------------------------- plateformes de gravats (etat detruit)
def rubble_platforms(M, H, z0, z1, step=2.5, ymin=0.25, slope=0.9, edge=True):
    """edge=True (30/11) : garde aussi les triangles qui descendent jusqu'au sol (bord de la butte), comme le vanilla dont les
    plateformes de gravats vont de y -2 a 3,5 ; seuls les triangles entierement au ras du sol (< ymin) sont retires"""
    xs = np.arange(-H, H + 1e-6, step); zs = np.arange(z0, z1 + 1e-6, step)
    Y = np.array([[M.top(float(x), float(z)) or 0.0 for z in zs] for x in xs])
    polys = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            P = {(a, b): (float(xs[i + a]), float(Y[i + a, j + b]), float(zs[j + b])) for a in (0, 1) for b in (0, 1)}
            for tri in (((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))):
                v = [P[t] for t in tri]; ys = [p[1] for p in v]
                if (max(ys) if edge else min(ys)) < ymin: continue
                if max(ys) - min(ys) > slope * step: continue
                ring = [(p[0], p[2]) for p in v]
                vv = v if K.area2(ring) < 0 else v[::-1]                  # horaire vu de dessus, comme le vanilla
                polys.append({'normal': K.poly_normal([list(p) for p in vv]), 'verts': [list(p) for p in vv], 'flags': [0, 1, 0]})
    return polys

def bbox_of(M, H):
    lo, hi = M.lo, M.hi
    return [max(-H, float(lo[0])), max(0.0, float(lo[1])), float(lo[2]), min(H, float(hi[0])), float(hi[1]), float(hi[2])]


# ---------------------------------------------------------------- fumees d'incendie (cs2 « vfx » / « vfx_att »)
# eastern_fort_straight (lu) : emetteurs action_vfx_fire_smoke_small_loop ; vfx_att = partition des faces de collision du niveau,
# chaque face rattachee a l'emetteur le plus proche (verifie : 124/124, 32/32, 20/20 faces).
import struct as _st
VFX_DMG = [(-10.0, 15.0, 9.5), (2.43, 15.0, 4.79), (9.76, 15.0, 9.06), (2.57, 7.95, 9.0), (10.0, 11.79, 1.6)]
VFX_DES = [(6.5, 0.0, 16.0), (-9.36, 0.0, 8.93), (-2.18, 0.89, 13.87), (8.61, 0.99, 6.09), (-3.22, 0.0, 1.15), (3.79, 0.0, -2.95), (-9.64, 0.05, -3.65)]
def fire_vfx(M, pts, ground=False, sx=1.0):
    out = []
    for x, y, z in pts:
        x *= sx
        zz = min(max(z, float(M.lo[2]) + 0.1), float(M.hi[2]) - 0.1); t = M.top(x, zz)
        yy = (max(0.0, t) if t is not None else 0.0) if ground else (min(y, t) if t is not None else y)
        out.append({'name': 'action_vfx_fire_smoke_small_loop', 'm': [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0, float(x), float(yy), float(zz), 1.0]})
    return out
def vfx_attach(coll, vfx):
    V = coll['verts']; att = [[] for _ in vfx]
    P = np.array([e['m'][12:15] for e in vfx])
    for fi, fb in enumerate(coll['faces']):
        i0, i1, i2 = _st.unpack_from('<3I', fb, 5); c = (np.array(V[i0]) + np.array(V[i1]) + np.array(V[i2])) / 3
        att[int(np.argmin(((P - c) ** 2).sum(1)))].append(fi)
    return att

# ---------------------------------------------------------------- assemblage
def full_pieces(key, B, d0):
    """reprend le fichier intact de kit_fort_logic et remet tous les niveaux des bouts et vantaux"""
    p1 = d0['pieces'][0]
    pieces = [p1] + [K.cap_piece(pn, a, b, srcp) for pn, (a, b, srcp) in B['caps'].items()] + [copy.deepcopy(p) for p in B.get('extra', [])]
    return pieces

def build(key, B, levels):
    d0, E0 = K.build(key, dict(B, extra=copy.deepcopy(B.get('extra', []))))   # niveau intact (reecrit dans kit_logic) ; K.build filtre ses copies
    pieces = full_pieces(key, B, d0); p1 = pieces[0]; intact = p1['destructs'][0]
    H = B['half']; rep = {'intact': {'plateformes': len(intact['platforms']['polys']), 'lignes_de_tir': len(intact['eflines']),
                                     'emetteurs': len(intact['arrow_emitters']), 'tuyaux': len(intact['pipes']), 'collision_tri': len(intact['collision']['faces'])}}
    # --- endommage
    M2 = Model(f'{DST}/{key}/{key}_piece01_destruct02.rigid_model_v2'); dn = 'piece01_destruct02'
    rings = B.get('rings_damaged', B['rings'])
    chk = check_rings(M2, rings)
    lines = [dict(copy.deepcopy(l), name=l['name'].replace('piece01_destruct01', dn)) for l in intact['lines'] if l['type'] == 5]
    boxes2 = clip_boxes(M2, B['coll'])
    pipes = [dict(copy.deepcopy(p), name=p['name'].replace('piece01_destruct01', dn)) for p in intact['pipes']] if B.get('keep_pipes_damaged') else []
    E2 = efl_damaged(B, rings, dn)
    lv2 = K.level(dn, 1, coll_from(boxes2, f'{dn}_collision3d', 60), lines, copy.deepcopy(intact['nogo']), rings, bbox_of(M2, H), E2, pipes, [])
    if B.get('heap_box'):                     # gravats tombes au pied (30/11) : plateformes de gravats comme eastern_fort_straight endommage
        hx0, hx1, hz0, hz1 = B['heap_box']
        hp = [q for q in rubble_platforms(M2, H, hz0, hz1, step=5.0) if all(hx0 <= v[0] <= hx1 for v in q['verts'])]
        lv2['platforms']['polys'] += hp
    if B.get('fire'):
        lv2['vfx'] = fire_vfx(M2, VFX_DMG); lv2['vfx_att'] = vfx_attach(lv2['collision'], lv2['vfx'])
    p1['destructs'].append(lv2)
    rep['endommage'] = {'plateformes': len(rings), 'points_de_sol_testes': sum(n for n, _ in chk), 'points_sans_sol_ou_obstruees': sum(len(b) for _, b in chk),
                        'detail_par_anneau': [(n, len(b), b[:4]) for n, b in chk], 'lignes_de_tir': dict(collections.Counter(e['action'] for e in E2)),
                        'lignes_sans_parent': sum(1 for e in E2 if e['parent'] is None), 'tuyaux': len(pipes), 'emetteurs': 0,
                        'boites_collision': [len(B['coll']), len(boxes2)], 'collision_tri': len(lv2['collision']['faces']), 'bbox': [round(v, 2) for v in lv2['bbox']]}
    # --- detruit
    if levels == 3:
        M3 = Model(f'{DST}/{key}/{key}_piece01_destruct03.rigid_model_v2'); dn = 'piece01_destruct03'
        boxes3 = clip_boxes(M3, B['coll'])
        plats = rubble_platforms(M3, H, float(M3.lo[2]), float(M3.hi[2]), step=B.get('rubble_step', 2.5))
        vref = next(de for de in ST['pieces'][0]['destructs'] if de['index'] == 2)
        frefs = []
        for f in vref['file_refs']:
            g = copy.deepcopy(f); g['m'][12] = -H if g['m'][12] < 0 else H; frefs.append(g)
        lv3 = K.level(dn, 2, coll_from(boxes3, f'{dn}_collision3d', 61), [], [], [], bbox_of(M3, H), [], [], [], frefs=frefs)
        lv3['platforms'] = {'polys': plats, 'parent': NONE}
        if B.get('fire'):
            lv3['vfx'] = fire_vfx(M3, VFX_DES, ground=True); lv3['vfx_att'] = vfx_attach(lv3['collision'], lv3['vfx'])
        p1['destructs'].append(lv3)
        rep['detruit'] = {'plateformes_gravats': len(plats), 'y_plateformes': [round(min(v[1] for p in plats for v in p['verts']), 2), round(max(v[1] for p in plats for v in p['verts']), 2)] if plats else None,
                          'boites_collision': [len(B['coll']), len(boxes3)], 'collision_tri': len(lv3['collision']['faces']),
                          'colonnes_de_raccord': [(f['file'], f['m'][12]) for f in frefs], 'bbox': [round(v, 2) for v in lv3['bbox']]}
    allbb = None
    for pc in pieces:
        for de in pc['destructs']:
            b = de['bbox']; allbb = b[:] if allbb is None else [min(allbb[0], b[0]), min(allbb[1], b[1]), min(allbb[2], b[2]), max(allbb[3], b[3]), max(allbb[4], b[4]), max(allbb[5], b[5])]
    d = dict(d0, bbox=allbb, pieces=pieces)
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
    os.makedirs(f'{FIN}/{key}', exist_ok=True)
    open(f'{FIN}/{key}/{key}_tech.cs2.parsed', 'wb').write(b)
    shutil.copy(f'{K.OUT}/{key}/{key}_zone_tech.xml', f'{FIN}/{key}/{key}_zone_tech.xml')
    rep['pieces'] = [(p['name'], [de['name'] for de in p['destructs']]) for p in pieces]
    rep['octets'] = len(b)
    nodes = [de['collision']['node_index'] for p in pieces for de in p['destructs'] if de['collision']['node_index'] != NONE] + \
            [n for p in pieces for de in p['destructs'] for g in de['gates'] for n in (g['c1']['node_index'], g['c2']['node_index'])]
    rep['noeuds_collision_uniques'] = len(nodes) == len(set(nodes))
    return d, rep

TOWER = dict(K.TOWER, keep_pipes_damaged=True, heap_box=(-8.0, 8.0, -11.0, -5.6), rubble_step=5.0, fire=True)
GATEHOUSE = dict(K.GATEHOUSE, coll=K.GATEHOUSE['coll'] + [(-1.82, 1.82, -7.42, -6.0, 17.6, 21.9), (-1.82, 1.82, 15.2, 16.62, 17.6, 21.9)],   # breteches avant et arriere (dans piece01)
                 extra=[p for p in K.gate_extra() if p['name'] == 'piece02'])
                 # endommage (30/11) : haut de la tour coupe vers 17,5 m comme la tour traversante -> passage du chemin de ronde garde (memes anneaux)
DAMASCUS = dict(K.DAMASCUS, extra=[p for p in K.gate_extra() if p['name'] == 'piece02'],               # pas de piece05 (pas de modele)
                rings_damaged=K.dm_rings_damaged(0.9))          # tours coupees jusqu'a z 0,7 : bande arriere a partir de z 0,9

if __name__ == '__main__':
    keys = sys.argv[1:] or ['jerusalem_fort_tower', 'jerusalem_fort_gatehouse', 'jerusalem_fort_gate_damascus']
    ALL = {'jerusalem_fort_tower': (TOWER, 3), 'jerusalem_fort_gatehouse': (GATEHOUSE, 2), 'jerusalem_fort_gate_damascus': (DAMASCUS, 2)}
    R = {}
    for k in keys:
        B, lv = ALL[k]; d, rep = build(k, B, lv); R[k] = rep
        print(k, json.dumps(rep, ensure_ascii=False)[:1500])
    old = json.load(open(f'{FIN}/rapport_destruction_logique.json')) if os.path.exists(f'{FIN}/rapport_destruction_logique.json') else {}
    old.update(R); json.dump(old, open(f'{FIN}/rapport_destruction_logique.json', 'w'), indent=1, ensure_ascii=False)

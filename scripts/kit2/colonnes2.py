# -*- coding: utf-8 -*-
"""Etat DETRUIT des murs + colonnes de raccord, comme eastern_fort_straight (retro-ingenierie du 04/12, doc 21 7.6) :
- piece01_destruct03 du mur = butte de gravats + pans couches + gravats du pied ; plus AUCUN reste de mur (ni cubes, ni moignons droits) ;
- les deux bords casses du mur sont des batiments a part, appeles par le fichier tech a l'etat detruit (file_refs a x = +-10) :
  jerusalem_fort_bridgingcolumn_right (x jeu -10) et _left (x jeu +10, demi-tour), 2 etats :
    etat 1 = ce qui reste du mur ENDOMMAGE (piece01 + bouts) sous la surface de cassure de l'etat detruit, memes facettes ;
    etat 2 = tas bas de gravats (deux murs voisins detruits -> un seul grand trou) ;
- animation de piece01 (endommage -> detruit) : les moignons restent en place (ils seront remplaces a l'identique par les colonnes).
usage : python colonnes2.py <cle>      -> /root/w/geo/kit2/colonnes/"""
import sys, os, math, json, shutil
sys.path.insert(0, '/root/w/geo/kit2'); keys = sys.argv[1:]; sys.argv = sys.argv[:1]
import destr2 as D2
KD = D2.KD
import bpy, bmesh
from mathutils import Matrix
OUT = '/root/w/geo/kit2/colonnes'; KD.OUT = OUT; os.makedirs(OUT, exist_ok=True)
VBC = '/root/w/vanilla_bc/eastern_fort_bridgingcolumn_'
HL = 10.0                    # half length of the wall (set per key in the loop at the end)
YB = -4.0                    # bottom of the destroyed cut (citadel walls go down to -18 m for the slope: the cut must go below, or a buried slab as long as the wall stays in one column)
X0, X1 = 5.8, 9.1            # pied de la cassure au sol / abscisse ou elle atteint le haut du mur
ST = {}
def height_destroyed(B):
    n1 = KD.noise2(B['seed'] + 3, 1.6); n2 = KD.noise2(B['seed'] + 9, 0.7); n3 = KD.noise2(B['seed'] + 15, 0.35); nz = KD.noise2(B['seed'] + 17, 3.0)
    def h(x, z):
        ax = abs(x); x0 = X0 + 1.0 * nz(50.0 if x > 0 else -50.0, z); t = (ax - x0) / (X1 - X0)
        if t <= 0: return -4.0
        v = -1.0 + 17.5 * t ** 1.5 + (3.0 * n1(x, z) + 1.5 * n2(x, z) + 0.5 * n3(x, z)) * min(1.0, 2.5 * t)
        return max(v, 17.5) if ax >= HL - 0.45 else v
    return h
KD.height_destroyed = height_destroyed
_cut = KD.cutter
def cutter_cote(name, B, zmin):
    """surface de cassure de l'etat detruit : presque verticale, donc decrite par x = +-g(y, z) (et non par une hauteur y = h(x, z),
    qui donnait de grands pans lisses). Grille (y, z) de 0,7 m deplacee au hasard, triangles de diagonale aleatoire.
    Tout ce qui est entre les deux surfaces (|x| < g) est enleve ; g <= 9,55 : la face de raccord au mur voisin reste entiere."""
    import random
    rnd = random.Random(777); n1 = KD.noise2(B['seed'] + 3, 1.5); n2 = KD.noise2(B['seed'] + 9, 0.6); st = 0.7
    ys = ([YB] if YB < -4.0 else []) + [-4.0 + st * i for i in range(int(23.5 / st) + 1)]; zs = [zmin - 1.0 + st * j for j in range(int((20.5 - zmin) / st) + 2)]          # 19 Dec: up to z >= 20.5 (was 19.0 - st: the terre-plein ramp ends at z 18.3, a 0.7 m strip of it was left uncut and joined both stumps, the column lost its stone faces)
    P = [[(y + (rnd.uniform(-0.25, 0.25) if 0 < i < len(ys) - 1 else 0.0), z + (rnd.uniform(-0.25, 0.25) if 0 < j < len(zs) - 1 else 0.0)) for j, z in enumerate(zs)] for i, y in enumerate(ys)]
    def g(sg, y, z):
        u = min(1.0, max(0.0, y / 15.5)); v = X0 + (X1 - X0) * u ** 0.75 + 0.6 * n1(y + 40 * sg, z) + 0.32 * n2(y + 40 * sg, z)
        return min(v, HL - 0.45)
    bm = bmesh.new(); ni, nj = len(ys), len(zs)            # UN seul volume ferme, entre la surface de gauche et celle de droite
    out = [[bm.verts.new(KD.g2b((g(1.0, y, z), y, z))) for y, z in row] for row in P]; inn = [[bm.verts.new(KD.g2b((-g(-1.0, y, z), y, z))) for y, z in row] for row in P]
    for grid in (out, inn):
        for i in range(ni - 1):
            for j in range(nj - 1):
                a_, b_, c_, d_ = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                if rnd.random() < 0.5: bm.faces.new([a_, b_, c_]); bm.faces.new([a_, c_, d_])
                else: bm.faces.new([a_, b_, d_]); bm.faces.new([b_, c_, d_])
    for i in range(ni - 1):
        bm.faces.new([out[i][0], out[i + 1][0], inn[i + 1][0], inn[i][0]]); bm.faces.new([out[i + 1][-1], out[i][-1], inn[i][-1], inn[i + 1][-1]])
    for j in range(nj - 1):
        bm.faces.new([out[0][j + 1], out[0][j], inn[0][j], inn[0][j + 1]]); bm.faces.new([out[-1][j], out[-1][j + 1], inn[-1][j + 1], inn[-1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cutter(name, H, hfun, **k):
    o = cutter_cote(name, ST['B'], k.get('zmin', -9.0)) if name == 'coupe_detruit' else _cut(name, H, hfun, **k)
    ST[name] = o; return o
KD.cutter = cutter
_imp = KD.import_intact
def import_intact(p): r = _imp(p); ST.setdefault('intact', r); return r
KD.import_intact = import_intact
_lvp = KD.load_vanilla_props
def load_vanilla_props(): r = _lvp(); ST['dmg'], ST['rub'] = r[1], r[2]; return r
KD.load_vanilla_props = load_vanilla_props
_heap = KD.heap_obj
def heap_obj(name, *a, **k): o = _heap(name, *a, **k); ST[name] = o; return o
KD.heap_obj = heap_obj
_wr = KD.walk_rubble_obj
def walk_rubble_obj(name, *a, **k): o = _wr(name, *a, **k); ST[name] = o; return o
KD.walk_rubble_obj = walk_rubble_obj
def blocks_obj(name, box, count, seed, yfun, size=(0.5, 1.4)):          # partout des pans couches, plus de cubes
    o = D2.blocks_obj('blocs_pied', box, count, seed, yfun, size); o.name = name; ST[name] = o; return o
KD.blocks_obj = blocks_obj
def dup(o):
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); return c
def restes(objs):
    """ce qui reste d'objets intacts sous les DEUX surfaces (endommage puis detruit) : [(objet separe pierre, reglages)], cassure a part,
    et les memes en volumes non separes (pour les decouper en blocs qui tombent)"""
    cd, cx = ST['coupe_endommage'], ST['coupe_detruit']; D2.CLOSE[0] = True; P, U = [], []
    for o in objs:
        if not any('stonewall' in (t.path or '') for t in o.rmv2.textures) and D2.nb_ilots(o) >= 3: continue      # 05/12 : aucun bois dans les colonnes de raccord ; tout le bois tombe dans la seconde chute (des chevalets restaient debout seuls, et le bois des bouts etait en double)
        r1 = KD.boolean(o, cd, 'DIFFERENCE'); r2 = KD.boolean(r1, cx, 'DIFFERENCE'); bpy.data.objects.remove(r1)
        if not len(r2.data.polygons): continue
        U.append((dup(r2), o)); d = KD.split_damage(r2)
        if len(r2.data.polygons): P.append((r2, o))
        if d: P.append((d, ST['dmg']))
    return P, U
_exa = KD.export_anim_model
def export_anim_model(path_model, path_anim, parts, troot, dmg_tm, static_parts, seed, specials=(), **kw):
    if 'piece01_destruct02_anim' in path_model and 'col' not in ST:
        ST['col'], ST['colU'] = restes(ST['intact'][1])
        if ST.get('gravats_chemin'):
            w = D2._bool(ST['gravats_chemin'], ST['coupe_detruit'], 'DIFFERENCE')
            if len(w.data.polygons): ST['col'].append((w, ST['rub']))
        n = int(KD.DUR * KD.FPS) + 1; pied = [p for p in specials[1][0] if p[0].name in ('tas_pied', 'blocs_pied')]
        tombes = [p for p in specials[1][0] if p[0].name.endswith('_tombe')]
        specials = [specials[0], (ST['col'] + pied, [0.0] * n)]
        hauts = [p for p in tombes if min(v.co.z for v in p[0].data.vertices) > 5.0]; bas = [p for p in tombes if p not in hauts]
        if bas: specials.append((bas, KD.ease(n, 45, 110, 0.0, -7.0, out=None)))             # blocs de la premiere chute, poses au pied : l'etat detruit ne les a pas, ils s'enfoncent pendant que la butte monte (05/12)
        if hauts and KD.PHYS:
            # 7 Dec (rule 21k: every fall is simulated): the blocks of the first fall that stayed on the walkway join the blocks of the second fall (a stone block, then its faces of break)
            st_ = [p for p in hauts if not p[0].name.split('_tombe')[0].endswith('_cassure')]; parts = list(parts)
            for o_, tm_ in st_:
                parts.append((o_, tm_, 'piece'))
                parts += [(c_, None, 'cassure') for c_, _ in hauts if c_.name.split('_tombe')[0] == o_.name.split('_tombe')[0] + '_cassure']
        elif hauts: specials.append((hauts, [-4.905 * max(0.0, (f - 24) / KD.FPS) ** 2 for f in range(n)]))
    return _exa(path_model, path_anim, parts, troot, dmg_tm, static_parts, seed, specials=specials, **kw)
export_anim_model.hits = []
KD.export_anim_model = export_anim_model
import bois_anim; KD.BOIS = bois_anim.BOIS          # 05/12 : animation propre au bois (toit, hourds)
_exs = KD.export_static
def export_static(path, parts, troot, stem, lods=True):
    if stem == 'piece01_destruct03':
        parts = [p for p in parts if p[0].name in ('butte', 'blocs_butte')] + [(ST['tas_pied'], ST['rub']), (ST['blocs_pied'], ST['dmg'])]
    return _exs(path, parts, troot, stem, lods)
KD.export_static = export_static
_exa_hits = lambda: getattr(_exa, 'hits', [])
def cote(parts, sg):
    """moitie Blender X > 0 (sg = +1 : colonne right, x jeu < 0) ou X < 0 (left), ramenee dans le repere local de la colonne"""
    M = Matrix.Translation((-HL, 0, 0)) if sg > 0 else Matrix.Translation((-HL, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'); out = []
    for o, tm in parts:
        c = dup(o); bm = bmesh.new(); bm.from_mesh(c.data)
        # 05/12 : on enlevait les SOMMETS de l'autre moitie, ce qui coupait les pieces de bois a cheval (20 fragments dans les colonnes de stairs_wood).
        # On enleve maintenant les morceaux entiers dont le centre est de l'autre cote.
        # les sommets sont dedoubles aux aretes vives : on regroupe les faces par position des sommets (sinon chaque face est un "morceau" et une piece a cheval perd des faces)
        par = {}
        def tr(k):
            while par.setdefault(k, k) != k: par[k] = par[par[k]]; k = par[k]
            return k
        ky = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))
        for f in bm.faces:
            ks = [tr(ky(v)) for v in f.verts]
            for q in ks[1:]: par[tr(q)] = tr(ks[0])
        grp = {}
        for f in bm.faces: grp.setdefault(tr(ky(f.verts[0])), []).append(f)
        kill = []
        for isl in grp.values():
            vs = {v for f in isl for v in f.verts}
            if sg * sum(v.co.x for v in vs) / len(vs) < 0.5: kill += isl
        if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); n = len(bm.faces); bm.to_mesh(c.data); bm.free()
        if not n: bpy.data.objects.remove(c); continue
        c.data.transform(M); c.data.update(); out.append((c, tm))
    return out
def colonne(key, B, sg, nom):
    O = f'{OUT}/{nom}'; os.makedirs(O, exist_ok=True); troot = ST['intact'][0]; rub, dmg = ST['rub'], ST['dmg']; md = B['mound']; zc = md['zc']; seed = B['seed'] + (200 if sg > 0 else 300)
    s = -1.0 if sg > 0 else 1.0                    # signe du x jeu de ce cote
    n1 = KD.noise2(seed, 2.0); n2 = KD.noise2(seed + 1, 0.7)
    DH = HL - 10.0                                 # everything below is laid out from the end of the wall, as on the 20 m walls
    def fz(z, hw): return math.cos(min(1.0, abs(z - zc) / hw) * math.pi / 2) ** 1.2
    def talus(x, z):                               # gravats au pied du moignon, qui descendent vers le centre de la breche
        ax = abs(x) - DH; return 5.2 * fz(z, 8.5) * min(1.0, max(0.0, (ax - 2.0) / 5.0)) * (0.85 + 0.15 * n1(x, z)) + 0.3 * n2(x, z) - 1.2
    def tas(x, z, lower=0.0):                      # etat 2 : tas bas, plein contre le mur voisin, qui s'efface vers le centre
        ax = abs(x) - DH; return (3.4 + 2.5) * fz(z, 12.0) * min(1.0, max(0.0, (ax - 3.5) / 4.5)) * (0.85 + 0.15 * n1(x, z)) + 0.35 * n2(x, z) - 2.5 - lower
    xa, xb = (-HL, -1.6 - DH) if s < 0 else (1.6 + DH, HL)
    t1 = KD.field_obj('talus', xa, xb, zc - 8.5, zc + 8.5, talus, step=0.7)
    b1 = blocks_obj('pans_talus', (min(s * (3.0 + DH), s * (7.0 + DH)), max(s * (3.0 + DH), s * (7.0 + DH)), zc - 5.0, zc + 5.0), 9, seed + 5, talus)
    xa, xb = (-HL, -3.0 - DH) if s < 0 else (3.0 + DH, HL)
    RP = D2.RAMP[0]
    if RP:
        # 8 Dec (author: 'on ne doit pas voir de bug de geometrie et l'eboulement qui arrive (pente) doit apparaitre plus naturellement'). Wall with a scree:
        # the state 2 of its column was the low heap of the kit, hidden under the scree; next to the neighbouring wall the scree of the wall falls away sideways
        # and left a slot where the stump had stood. The column now leaves the SAME slope as the scree, at full height up to the neighbour (no sideways fall),
        # and that piece slides out of the masonry during the fall like the scree of the wall, instead of rising from the ground.
        zt_, yt_, tg_ = RP['z_top'], RP['y_top'], math.tan(math.radians(RP['deg']))
        def tas(x, z, lower=0.0):
            if z > RP.get('z_block', zt_ + 0.6): return D2.ramp_h(x if abs(x) < HL - 1.0 else math.copysign(HL - 1.0, x), z)          # 18 Dec: earth bank of a terre-plein wall (-3 behind a block, as before)
            rough = 0.5 * (0.55 * n1(x, z) + 0.45 * n2(x, z)) * min(1.0, max(0.0, (zt_ - z) / 2.0))
            return max(yt_ - 0.15 - max(0.0, zt_ - z) * tg_, RP.get('plancher', -3.0)) + rough
        hz_ = md['half']
        t2 = KD.field_obj('tas', xa, xb, zc - hz_, zc + hz_, tas, step=0.8); t2l = KD.field_obj('tas_bas', xa, xb, zc - hz_, zc + hz_, tas, step=0.8)
        cs_ = math.cos(math.radians(RP['deg']))
        for o_ in (t2, t2l):                           # UV along the slope, as on the scree of the wall
            bm_ = bmesh.new(); bm_.from_mesh(o_.data); uvl_ = bm_.loops.layers.uv['UVMap']
            for f_ in bm_.faces:
                for lp_ in f_.loops:
                    g_ = KD.b2g(tuple(lp_.vert.co)); lp_[uvl_].uv = (g_[0] / 20.48, (zt_ - g_[2]) / cs_ / 20.48 if g_[2] < zt_ else (zt_ - g_[2]) / 20.48)
            bm_.to_mesh(o_.data); bm_.free()
        if RP.get('glisse'): t2l.data.transform(Matrix.Translation(KD.g2b((0.0, 0.0, RP['glisse']))))
    else:
        t2 = KD.field_obj('tas', xa, xb, zc - 12.0, zc + 12.0, tas, step=0.8)
        t2l = KD.field_obj('tas_bas', xa, xb, zc - 12.0, zc + 12.0, lambda x, z: tas(x, z, 2.5), step=0.8)
    bx = (min(s * (5.0 + DH), s * (9.5 + DH)), max(s * (5.0 + DH), s * (9.5 + DH)), zc - 6.0, zc + 6.0)
    b2 = blocks_obj('pans_tas', bx, 12, seed + 6, tas); b2l = blocks_obj('pans_tas_bas', bx, 12, seed + 6, lambda x, z: tas(x, z, 2.5))
    if RP and RP.get('glisse'): bpy.data.objects.remove(b2l); b2l = blocks_obj('pans_tas_bas', bx, 12, seed + 6, tas); b2l.data.transform(Matrix.Translation(KD.g2b((0.0, 0.0, RP['glisse']))))
    e1 = cote(ST['col'] + ST['bouts'] + [(t1, rub), (b1, dmg)], sg)
    r = {}
    r['etat1'] = str(_exs(f'{O}/{nom}_piece01_destruct01.rigid_model_v2', e1, troot, 'piece01_destruct01'))[:200]
    e2 = cote([(t2, rub), (b2, dmg)], sg)
    r['etat2'] = str(_exs(f'{O}/{nom}_piece01_destruct02.rigid_model_v2', e2, troot, 'piece01_destruct02'))[:200]
    vol = cote(ST['colU'] + ST['boutsU'], sg); D2.CLOSE[0] = True
    ch = KD.chunks_of(vol, 10.0, size=4.0); n = int(KD.DUR * KD.FPS) + 1
    _mt = KD.ease(n, 0, 74, 0.0, 3.5 if (RP and RP.get('glisse')) else 2.5, out=None)
    if RP and RP.get('glisse') and sg < 0: _mt = [(-q[0], q[1], -q[2]) if isinstance(q, (tuple, list)) else q for q in _mt]      # the left column is turned by half a turn: its own z runs the other way
    sp = [(cote([(t2l, rub), (b2l, dmg)], sg), _mt), (cote([(t1, rub), (b1, dmg)], sg), KD.ease(n, 38, 55, 0.0, -9.17, out=True))]
    nb, _, _ = _exa(f'{O}/{nom}_piece01_destruct01_anim.rigid_model_v2', f'{O}/{nom}_piece01_destruct01_anim.anim', ch, troot, dmg, [], seed, specials=sp, collapse=True, topple=2.5)
    r['blocs_qui_tombent'] = nb
    side = 'right' if sg > 0 else 'left'
    shutil.copy(VBC + side + '_tech.cs2.parsed', f'{O}/{nom}_tech.cs2.parsed')          # logique du vanilla, inchangee (copie de test)
    for m in ('piece01_destruct01.meta', 'piece01_destruct01_anim.meta'):
        if os.path.exists(VBC + side + '_' + m): shutil.copy(VBC + side + '_' + m, f'{O}/{nom}_{m}')
        elif os.path.exists(VBC + 'right_' + m):
            # 5 Dec (animation review v9): the vanilla LEFT column is a placeholder without metas, so our left columns had no sound or dust.
            # The right one is used, mirrored in x (dust zone centre and sound positions).
            import importlib.util
            sp_ = importlib.util.spec_from_file_location('meta_dust', '/root/w/meta_dust.py'); mdm = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(mdm)
            bb = open(VBC + 'right_' + m, 'rb').read(); vz = [e for e in mdm.parse(bb)[1] if e['kind'] == 'VOLUMETRIC_EFFECT']
            c_ = (lambda q: (-q[0], q[1], q[2]))(vz[0]['fl'][7:10]) if vz else None
            open(f'{O}/{nom}_{m}', 'wb').write(mdm.patch(bb, centre=c_, sx=-1.0))
    return r
if keys:
    import cs2rw
    rep = {}
    for key in keys:
        ST.clear()
        B = D2.prepare(key); ST['B'] = B; HL = D2.HLF[0]; X0, X1 = HL - 4.2, HL - 0.9; YB = -19.5 if any(v['key'] == key and (v.get('cit_mur') or v.get('cit_L')) for v in D2.CF.ALL.values()) else -4.0
        rep[key] = dict(mur=KD.run(key))
        src = D2.NEW[key].replace('piece01', '%s'); ST['bouts'], ST['boutsU'] = [], []
        for pc in ('piece02', 'piece03'):
            _, objs = _imp(src % pc); p, u = restes(objs); ST['bouts'] += p; ST['boutsU'] += u
        fam, suf = D2.CF.fam_suf(key)
        noms = {+1: f'{fam}_bridgingcolumn{suf}_right', -1: f'{fam}_bridgingcolumn{suf}_left'}
        for sg in (+1, -1): rep[key][noms[sg]] = colonne(key, B, sg, noms[sg])
        # copie de TEST du tech du mur : les deux appels pointent vers nos colonnes (le tech du kit en place n'est pas touche)
        tp = f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed'
        if not os.path.exists(tp): continue          # citadel walls: the tech file is made by its own script
        d = cs2rw.read(open(tp, 'rb').read()); ch_ = []
        for pc in d['pieces']:
            for ds in pc['destructs']:
                for fr in ds.get('file_refs', []):
                    side = 'right' if fr['file'].endswith('right') else 'left'; new = noms[+1 if side == 'right' else -1]
                    ch_.append((fr['file'], new)); fr['key'] = fr['key'].replace(fr['file'], new); fr['file'] = new
        open(f'{OUT}/{key}/{key}_tech.cs2.parsed', 'wb').write(cs2rw.write(d)); rep[key]['tech_test'] = ch_
    json.dump(rep, open(f'{OUT}/rapport_colonnes.json', 'w'), indent=1)
    print(json.dumps(rep, indent=1)[:3000]); sys.stdout.flush(); os._exit(0)

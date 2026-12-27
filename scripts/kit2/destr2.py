# -*- coding: utf-8 -*-
"""Etats endommage / detruit des MURS (jamais des tours ni des portes), version 2 (doc 21, 7.4) :
- breche EN CUVETTE comme eastern_fort_straight (mesure) : bas a 9,0 m au centre, qui remonte a ~11,9 m vers |x| = 7,4 et
  reste au-dessus de la base des bouts (11,0 m) jusqu'a +-10 -> plus rien ne pend sous piece02 / piece03 ;
- cassure en FACETTES irregulieres (v3 ; la v2 en marches donnait un escalier, refuse) ; UV de cassure et de gravats a l'echelle
  des atlas MK1212 (une image = 20,48 m), au lieu d'une repetition tous les 2 ou 4 m ;
- plus de croute de gravats etiree sur la breche : la cassure (texture de maconnerie brisee) reste visible ;
- au pied : pans de mur couches (dalles) au lieu de cubes.
L'emprise en plan de la breche (rampe za..zb) n'est PAS changee : le chemin de ronde garde reste le meme.
usage : python destr2.py <cle> [<cle> ...]   -> /root/w/geo/kit2/destr2/<cle>/"""
import sys, os, math, json, random
sys.path.insert(0, '/root/w'); keys = sys.argv[1:]; sys.argv = sys.argv[:1]
import kit_destruction as KD
import bpy, bmesh
from mathutils import Vector, Matrix
OUT = '/root/w/geo/kit2/destr2'; KD.OUT = OUT
sys.path.insert(0, '/root/w/geo/kit2'); import kit2_cfg as CF
NEW = {k: v + 'piece01_destruct01.rigid_model_v2' for k, v in CF.NEW.items()}
CELL, CELLZ, COURSE = 0.9, 0.45, 0.4
BC, BE, XI, XO, BOUT = 9.0, 11.9, 2.5, 7.4, 11.0
TROU = [None]
def height_damaged(B):
    n1 = KD.noise2(B['seed'], 2.5); n2 = KD.noise2(B['seed'] + 7, 0.9); n3 = KD.noise2(B['seed'] + 13, 0.35); wa1, wa2 = B.get('wall_amp', (0.35, 0.15))
    def h(x, z):
        if LCOR[0] and x <= -(HLF[0] - 1.0): return 90.0          # corner of an L-shaped wall and its return: left whole
        for reg in B['regions']:
            (x0, x1, z0, z1), base, amp = reg[:3]; amp2 = reg[3] if len(reg) > 3 else 0.4; opt = reg[4] if len(reg) > 4 else {}
            if x0 <= x <= x1 and z0 <= z <= z1 and 'ramp' in opt:
                za, zb, top = opt['ramp']
                ax_ = abs(x) - (HLF[0] - 10.0)                                          # measured from the end of the wall (longer citadel walls)
                t = min(1.0, max(0.0, (ax_ - XI) / (XO - XI))); s_ = t * t * (3 - 2 * t)
                b = BC + (BE - BC) * s_ + max(0.0, ax_ - XO) * 0.25                  # cuvette
                u = min(1.0, max(0.0, (z - (za - 0.9)) / (zb - za + 0.9))) ** 1.5; k = 1.0 - u    # fond concave, des 0,9 m avant za
                v = b + (top - b) * u + k * (1.1 * n1(x, z) + 0.55 * n2(x, z) + 0.3 * n3(x, z))  # relief casse, sans marches
                if ax_ >= XO: v = max(v, BOUT + 0.4)                                 # jamais sous la base des bouts
                v += max(0.0, abs(x) - (HLF[0] - 2.0)) * 1.6                                         # dans les bouts : la cassure remonte vers le mur voisin (moignon accroche au voisin)
                return min(v, top)
        if TROU[0] and z >= 6.5: return 15.25      # murs a portes : margelles des tremies et rebord cote ville gardes entiers (dessus a 15,2) ; coupes a 15,12 il en restait des moignons de 10 a 15 cm et des triangles d'aire nulle
        wr = B.get('walk_rubble')
        if wr and z >= wr[3] - 0.75: return 15.35      # (bande large : la surface de coupe est une grille de 0,7 m, une bande de 15 cm n'y existe pas)
        return B['wall_cut'] + wa1 * n1(x, z) + wa2 * n2(x, z)
    return h
def cutter(name, H, hfun, top=90.0, step=0.7, zmin=-9.0):
    """surface de coupe en facettes : grille de 0,7 m dont les points sont deplaces au hasard (+-0,28 m), decoupee en triangles
    de diagonale aleatoire -> cassure anguleuse et irreguliere, ni lisse ni en marches"""
    rnd = random.Random(4242); nx = int((2 * H + 3) / step) + 1; nz = int((18.0 - zmin) / step) + 1
    P = [[(-H - 1.5 + step * i + (rnd.uniform(-0.28, 0.28) if 0 < i < nx - 1 else 0.0), zmin + step * j + (rnd.uniform(-0.28, 0.28) if 0 < j < nz - 1 else 0.0)) for j in range(nz)] for i in range(nx)]
    bm = bmesh.new()
    low = [[bm.verts.new(KD.g2b((x, hfun(x, z), z))) for x, z in row] for row in P]; high = [[bm.verts.new(KD.g2b((x, top, z))) for x, z in row] for row in P]
    for i in range(nx - 1):
        for j in range(nz - 1):
            a_, b_, c_, d_ = low[i][j], low[i][j + 1], low[i + 1][j + 1], low[i + 1][j]
            if rnd.random() < 0.5: bm.faces.new([a_, b_, c_]); bm.faces.new([a_, c_, d_])
            else: bm.faces.new([a_, b_, d_]); bm.faces.new([b_, c_, d_])
            bm.faces.new([high[i][j], high[i + 1][j], high[i + 1][j + 1], high[i][j + 1]])
    for i in range(nx - 1):
        bm.faces.new([low[i][0], low[i + 1][0], high[i + 1][0], high[i][0]]); bm.faces.new([low[i + 1][-1], low[i][-1], high[i][-1], high[i + 1][-1]])
    for j in range(nz - 1):
        bm.faces.new([low[0][j + 1], low[0][j], high[0][j], high[0][j + 1]]); bm.faces.new([low[-1][j], low[-1][j + 1], high[-1][j + 1], high[-1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def reuv(o, su, sv):
    """UV a l'echelle des atlas MK1212 (100 px/m) : cassure = 20,48 x 10,24 m par image, gravats = 20,48 x 20,48 m ; projection par la face"""
    if o is None: return o
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); uvl = bm.loops.layers.uv['UVMap']
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda k: abs(n[k]))
        for lp in f.loops:
            c = lp.vert.co; u, v = [c[k] for k in range(3) if k != ax]; lp[uvl].uv = (u / su, v / sv)
    bm.to_mesh(o.data); bm.free(); return o
PENTE = [None]       # 18 Dec (terre-plein, author): these walls stand on sloping ground, lower outside. dict(z0, pente, plancher): ground y = 0 for z >= z0, then down by 'pente' per metre outward, not below 'plancher'
def sol_pente(z):
    p = PENTE[0]
    return 0.0 if not p else max(p['plancher'], -p['pente'] * max(0.0, p['z0'] - z))
_heap1 = KD.heap_obj
def heap_obj(name, hp, seed, lower=0.0):
    o = _heap1(name, hp, seed, lower)
    if PENTE[0]:                                   # the heap at the foot (damaged state) lies on the slope, not on a flat ground at 0
        for v in o.data.vertices:
            g = KD.b2g(tuple(v.co)); v.co = Vector(KD.g2b((g[0], g[1] + sol_pente(g[2]), g[2])))
        o.data.update()
    return o
KD.heap_obj = heap_obj
_field = KD.field_obj
def field_obj(*a, **k): return reuv(_field(*a, **k), 20.48, 20.48)
KD.field_obj = field_obj
_blocks = KD.blocks_obj
def blocks_obj(name, box, count, seed, yfun, size=(0.5, 1.4)):
    """au pied (etat endommage) : pans de mur couches, 1,2 a 2,6 m de long, 0,35 a 0,6 m d'epaisseur, inclines ; ailleurs : inchange"""
    if RAMP[0] and name.startswith('blocs_butte'):           # the blocks of the mound sit on the ramp, not under it
        _y0 = yfun; _bas = name.endswith('_bas'); _lw = RAMP[0].get('rise', 17.0) if _bas else 0.0
        if _bas and RAMP[0].get('glisse'): _lw = 0.0          # 7 Dec: the hidden copy is not buried any more, it is pushed back into the masonry (see mound_obj)
        yfun = lambda x, z: max(_y0(x, z) + (3.5 if _bas else 0.0), ramp_h(x, z)) - _lw      # the kit passes its buried copy 3.5 m lower
    if PENTE[0] and name.startswith(('blocs_pied', 'pans_pied')):
        _y1 = yfun; yfun = lambda x, z: _y1(x, z) + sol_pente(z)
    if name != 'blocs_pied':
        o = reuv(_blocks(name, box, count, seed, yfun, size), 20.48, 10.24)
        if RAMP[0] and RAMP[0].get('glisse') and name == 'blocs_butte_bas': o.data.transform(Matrix.Translation(KD.g2b((0.0, 0.0, RAMP[0]['glisse']))))
        return o
    rnd = random.Random(seed); bm = bmesh.new(); x0, x1, z0, z1 = box
    for _ in range(max(8, count * 2 // 3)):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1); a = rnd.uniform(1.2, 2.6); b = rnd.uniform(0.35, 0.6); c = rnd.uniform(0.9, 1.8)
        ang = rnd.uniform(0, math.pi); tilt = rnd.uniform(-0.45, 0.45)
        def coin(cx, cy, cz):
            gx, gy, gz = cx * a, cz * b, cy * c
            gx, gy = gx * math.cos(tilt) - gy * math.sin(tilt), gx * math.sin(tilt) + gy * math.cos(tilt)
            return gx * math.cos(ang) - gz * math.sin(ang), gy + b / 2, gx * math.sin(ang) + gz * math.cos(ang)
        # 05/12 (relecture geometrie v6b) : le pan etait pose 0,15 m au-dessus du sol en son centre ; incline sur une pente, un bout flottait
        # (jusqu'a 1,9 m de vide a l'etat detruit). Il est maintenant descendu jusqu'a ce que ses 4 coins du dessous soient dans le sol.
        bas = [coin(sx, sy, -0.5) for sx in (-0.5, 0.5) for sy in (-0.5, 0.5)]
        y = min(yfun(x + rx, z + rz) - gy for rx, gy, rz in bas) - 0.35      # 0,35 : la butte est un maillage au pas de 1 m, elle s'ecarte de la formule de 0,3 m par endroits
        for v in bmesh.ops.create_cube(bm, size=1.0)['verts']:
            rx, gy, rz = coin(v.co.x, v.co.y, v.co.z)
            v.co = Vector(KD.g2b((x + rx, y + gy, z + rz)))
        fs = [f for f in bm.faces if f.tag is False]; bm.normal_update()
        cen = sum((f.calc_center_median() for f in fs), Vector()) / len(fs)
        for f in fs:                                                            # relecture du 04/12 : chaque bloc a ses normales vers l'exterieur
            if f.normal.dot(f.calc_center_median() - cen) < 0: f.normal_flip()
            f.tag = True
    bm.loops.layers.uv.new('UVMap'); bm.loops.layers.uv.new('UVMap_1')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return reuv(o, 20.48, 10.24)
_split = KD.split_damage
def split_damage(o):
    """comme KD.split_damage, puis UV de la cassure refaits en projection boite avec les VRAIES normales (1 repetition / 2 m) :
    l'ancienne version prenait une normale nulle, d'ou les bandes etirees sur les faces tournees vers l'exterieur"""
    d = reuv(_split(o), 20.48, 10.24)
    if d is not None and TROU[0]:
        # 05/12 (relecture geometrie v6b) : sur les murs a portes la cassure traverse le vide de la cage d'escalier ; par l'encadrement de la porte
        # on voyait son dos (2,5 m2 sur la colonne gauche). Dans le volume de la cage, les faces de cassure sont doublees a l'envers.
        x0, x1, z0, z1 = TROU[0]; bm = bmesh.new(); bm.from_mesh(d.data); uv = bm.loops.layers.uv.verify(); n = 0
        for f in list(bm.faces):
            c = f.calc_center_median(); gx, gy, gz = -c.x, c.z, -c.y
            if x0 - 0.3 <= gx <= x1 + 0.3 and z0 - 0.2 <= gz <= 10.0 and 6.5 <= gy <= 14.6:
                nn = f.normal.copy()
                g = bm.faces.new([bm.verts.new(v.co - nn * 0.002) for v in reversed(f.verts)]); g.material_index = f.material_index; n += 1     # 2 mm derriere l'original : pas de faces confondues
                for lg, lf in zip(g.loops, reversed(list(f.loops))): lg[uv].uv = lf[uv].uv
        if n: bm.to_mesh(d.data); d.data.update(); print('cassure doublee dans la cage :', n, 'faces')
        bm.free()
    return d
KD.split_damage = split_damage
_bool = KD.boolean; CLOSE = [False]
def boolean(o, cut, op):
    """modeles reconstruits : la pierre est une peau ouverte (dessous enterre supprime, sol du chemin de ronde dans un autre objet).
    Un booleen exact sur une peau ouverte laisse des trous : on soude, on bouche les ouvertures par des faces provisoires
    (materiau 'bouche'), on coupe, puis on retire ce qui reste des faces provisoires."""
    if CLOSE[0] and len(o.data.polygons) >= 4 and not any('stonewall' in (t.path or '') for t in o.rmv2.textures) and nb_ilots(o) >= 3: return par_pieces(o, cut, op)     # bois, marches : jamais coupes (le seuil de 300 faces laissait couper le bois des bouts et des colonnes)
    if not CLOSE[0] or len(o.data.polygons) < 20: return _bool(o, cut, op)      # le sol du chemin de ronde (un plan) reste tel quel
    t = o.copy(); t.data = o.data.copy(); bpy.context.scene.collection.objects.link(t)
    if len(t.data.materials) == 0: t.data.materials.append(bpy.data.materials.get('pierre') or bpy.data.materials.new('pierre'))
    mb = bpy.data.materials.get('bouche') or bpy.data.materials.new('bouche')
    if 'bouche' not in [m.name for m in t.data.materials if m]: t.data.materials.append(mb)
    bi = [i for i, m in enumerate(t.data.materials) if m and m.name == 'bouche'][0]
    bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    n0 = set(bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    for f in bm.faces:
        if f not in n0: f.material_index = bi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(t.data); bm.free()
    c = _bool(t, cut, op); bpy.data.objects.remove(t); c.name = o.name
    bi = [i for i, m in enumerate(c.data.materials) if m and m.name == 'bouche']
    di = [i for i, m in enumerate(c.data.materials) if m and m.name == KD.DMG_MAT.name]
    bm = bmesh.new(); bm.from_mesh(c.data); bm.normal_update()
    if op == 'INTERSECT' and di:
        # debris (05/12) : les bouchons qui ne regardent pas vers le haut deviennent des faces de cassure, le bloc qui tombe est ferme
        # (dessous enterre de la peau de pierre) ; ceux du dessus sont retires, le sol du chemin de ronde ou les marches font le couvercle
        for f in bm.faces:
            if f.material_index in bi and f.normal.z < 0.5: f.material_index = di[0]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bi], context='FACES')
    bm.normal_update()
    # sens des faces repris sur l'objet d'origine (05/12 : 80 triangles du couloir de la porte de droite ressortaient retournes apres la coupe)
    from mathutils.bvhtree import BVHTree
    o.data.calc_loop_triangles(); bv0 = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); nor0 = [p.normal.copy() for p in o.data.polygons]
    flip = []
    for f in bm.faces:
        if f.material_index in di: continue
        h = bv0.find_nearest(f.calc_center_median())
        if h[0] is not None and h[3] < 2e-3 and f.normal.dot(nor0[h[2]]) < -0.5: flip.append(f)
    if flip: bmesh.ops.reverse_faces(bm, faces=flip); print('faces remises a l endroit', o.name, len(flip))
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30))
    for f in bm.faces: f.smooth = True
    pierre = any('stonewall' in (t.path or '') for t in o.rmv2.textures)       # le tri des ilots ne vaut que pour la pierre : dans le chemin de ronde chaque marche est un ilot a part (4e relecture : toutes les marches avaient disparu)
    nettoie(bm, pierre and op == 'DIFFERENCE'); bm.to_mesh(c.data); bm.free(); return c     # audit du 04/12 : le tri des ilots ne vaut que pour ce qui reste debout ; sur les debris (INTERSECT) il supprimait les blocs detaches du corps, qui disparaissaient au debut de la chute
def nb_ilots(o):
    """nombre de morceaux EN VOLUME (plus petite dimension > 2 cm) d'un objet. Les plans (sol du chemin de ronde, dessus de marches) ne comptent pas :
    eux doivent etre coupes par la breche (05/12 : pris pour du bois, le sol de stairs_stone et des murs a porte restait entier au-dessus de la breche)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); seen = set(); n = 0
    for f0 in bm.faces:
        if f0 in seen: continue
        isl = {f0}; pile = [f0]
        while pile:
            f = pile.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in isl: isl.add(g); pile.append(g)
        seen |= isl; vs = [v.co for v in {v for f in isl for v in f.verts}]
        if min(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)) > 0.02: n += 1
    bm.free(); return n
def par_pieces(o, cut, op):
    """charpente en bois (audit du 04/12) : le booleen exact sur 1 153 faces de bois donnait 20 787 triangles a l'etat endommage (2 306 intact),
    25 841 dans la premiere animation. Une piece de bois n'est plus coupee : elle reste entiere ou part entiere, selon que son centre est
    hors ou dans le volume de coupe. Aucune face ajoutee, le compte de triangles ne peut que baisser."""
    from mathutils.bvhtree import BVHTree
    cm = bmesh.new(); cm.from_mesh(cut.data); cm.transform(cut.matrix_world); bmesh.ops.triangulate(cm, faces=cm.faces); bv = BVHTree.FromBMesh(cm)
    def dedans(p):
        n = 0; q = p.copy(); d = Vector((0.137, 0.211, 0.968)).normalized()
        while True:
            h = bv.ray_cast(q, d)
            if h[0] is None: break
            n += 1; q = h[0] + d * 1e-4
        return n % 2 == 1
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.from_mesh(c.data); kill = []; par = {}
    # 05/12 : morceaux regroupes par POSITION des sommets (les sommets sont dedoubles aux aretes vives : par aretes partagees, une piece pouvait compter pour plusieurs morceaux et perdre des faces)
    def tr(k):
        while par.setdefault(k, k) != k: par[k] = par[par[k]]; k = par[k]
        return k
    ky = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))
    for f in bm.faces:
        ks = [tr(ky(v)) for v in f.verts]
        for q in ks[1:]: par[tr(q)] = tr(ks[0])
    grp = {}
    for f in bm.faces: grp.setdefault(tr(ky(f.verts[0])), []).append(f)
    for isl in grp.values():
        vs = {v for f in isl for v in f.verts}; cen = sum((v.co for v in vs), Vector()) / len(vs)
        ins = dedans(c.matrix_world @ cen)
        # 05/12 (relecture geometrie v6b) : une piece longue (lisse, main courante) dont le centre est hors de la coupe restait entiere alors que
        # tous ses poteaux partaient (8,2 m et 4 m sans appui sur le palier de stairs_wood). On sonde 9 points le long de la piece :
        # si un tiers ou plus est dans la coupe, elle part avec ses appuis.
        co = [v.co for v in vs]; k = max(range(3), key=lambda i: max(q[i] for q in co) - min(q[i] for q in co))
        lo, hi = min(q[k] for q in co), max(q[k] for q in co)
        if hi - lo > 3.0 and not ins:
            e0 = [q for q in co if q[k] < lo + 0.05 * (hi - lo)]; e1 = [q for q in co if q[k] > hi - 0.05 * (hi - lo)]
            p0 = sum(e0, Vector()) / len(e0); p1 = sum(e1, Vector()) / len(e1)
            if sum(1 for i in range(9) if dedans(c.matrix_world @ p0.lerp(p1, (i + 0.5) / 9.0))) >= 3: ins = True
        if ins == (op == 'DIFFERENCE'): kill += isl
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(c.data); bm.free(); cm.free(); return c
def nettoie(bm, ilots=True):
    """relecture geometrie du 04/12 : apres la coupe il restait des triangles d'aire nulle et des bouts de decor de 18 a 25 cm
    (corniche) detaches du corps. On dissout les faces degenerees et on retire les ilots dont la plus grande dimension est < 0,45 m."""
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); seen = set(); iles = []
    if not ilots: return
    for f0 in list(bm.faces):
        if f0 in seen: continue
        isl = {f0}; pile = [f0]
        while pile:
            f = pile.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in isl: isl.add(g); pile.append(g)
        seen |= isl; iles.append(isl)
    if len(iles) < 2: return
    def dim(isl):
        vs = {v for f in isl for v in f.verts}; return max(max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3))
    iles.sort(key=len, reverse=True); kill = []
    # relecture du 05/12 : seul le plus grand ilot etait garde comme "corps" ; a l'etat detruit le mur laisse DEUX moignons, le second etait supprime
    # (une colonne de raccord sur deux sans pied, sa pierre commencait a 11 m). Tout ilot de 2 m ou plus est un corps.
    corps = [f for isl in iles[:1] + [i_ for i_ in iles[1:] if dim(i_) >= 2.0] for f in isl]; iles = [iles[0]] + [i_ for i_ in iles[1:] if dim(i_) < 2.0]
    from mathutils.bvhtree import BVHTree
    vi = {}; V = []; T = []
    for f in corps:
        ids = []
        for v in f.verts:
            if v not in vi: vi[v] = len(V); V.append(v.co.copy())
            ids.append(vi[v])
        T += [(ids[0], ids[k], ids[k + 1]) for k in range(1, len(ids) - 1)]
    bv = BVHTree.FromPolygons(V, T)
    for isl in iles[1:]:
        vs = {v for f in isl for v in f.verts}
        d = max(max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3))
        loin = min((bv.find_nearest(v.co)[3] or 9.9) for v in vs) > 0.08        # decor reste seul : le mur derriere lui est tombe (bout de corniche de 0,6 a 0,95 m). 14 Dec : 0,08 m au lieu de 0,3 (m7, face cour en biais : un bout de corniche de 0,86 x 1,05 m restait a 0,10 m du corps dans la colonne gauche)
        if d < 0.45 or loin: kill += list(isl)
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
KD.boolean = boolean
_walkr = KD.walk_rubble_obj
def walk_rubble_obj(name, box, seed, y0=15.0):
    """murs a portes : pas de nappe de gravats au-dessus des tremies (relecture du 04/12 : elle flottait sur 0,4 a 1,6 m de vide)"""
    o = _walkr(name, box, seed, y0)
    bm = bmesh.new(); bm.from_mesh(o.data)        # 05/12 : pas de gravats sur l'emprise des bouts (|x| > 8, z < 3) : bouts casses, ils flottaient (narrow : 4 m de vide)
    kill = [f for f in bm.faces if any(abs(KD.b2g(tuple(v.co))[0]) > HLF[0] - 2.1 and KD.b2g(tuple(v.co))[2] < 3.05 for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    if TROU[0]:
        x0, x1, z0, z1 = TROU[0]; bm = bmesh.new(); bm.from_mesh(o.data)
        kill = [f for f in bm.faces if any(x0 - 0.3 < KD.b2g(tuple(v.co))[0] < x1 + 0.3 and z0 - 0.3 < KD.b2g(tuple(v.co))[2] < z1 + 0.3 for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    return o
KD.walk_rubble_obj = walk_rubble_obj
KD.height_damaged = height_damaged; KD.cutter = cutter; KD.blocks_obj = blocks_obj
PHYS_DEFAUT = dict(boites=[], pousse=(0.6, 1.8), depart=(2, 55), sol=-0.25, retrait=0.8, bloc1=2.7, bloc2=3.0)          # rigid-body fall for every wall (phys_chute.py); a wall may override keys with 'physique' in kit2_cfg
RAMP = [None]         # 6 Dec (m6b, author): destroyed state with a rubble RAMP up to the block that stands behind the wall, instead of the low mound of the kit
def ramp_h(x, z):
    """height of the scree (game x, z). Author, 6 Dec 20:45: a rockfall spreads, no gap on the sides, and the slope is steep (a second wall stands 10 to 15 m
    in front, 15 m lower). y_top at the face of the block (z_top), down towards the outside at 'deg' degrees. Across: full height over the whole breach and
    INTO the stumps of the two bridging columns (up to 1 m from each end of the wall), then it falls sideways at 'side' degrees: in front of the wall the heap
    fans out past the breach, over the foot of the neighbouring walls. -3 m (buried) inside the block."""
    rp = RAMP[0]; zt, yt, tg = rp['z_top'], rp['y_top'], math.tan(math.radians(rp['deg'])); ts = math.tan(math.radians(rp.get('side', 50.0)))
    fl = rp.get('plancher', -3.0)          # 18 Dec evening (terre-plein wall, author): the scree goes down to -6 m 15 m in front of the wall (slope ground outside)
    te = rp.get('terre')
    if te and z > zt: return max(yt - 0.15 - (z - zt) * te['chute'] / te['z_rampe'], -3.0) if (z < zt + te['z_rampe'] and abs(x) <= HLF[0]) else -3.0      # terre-plein: the bank starts right at the top of the scree (no 0.27 m step at z_block)
    if z > rp.get('z_block', zt + 0.6):          # terre-plein: behind the wall the earth bank stays (flat at y_top, then down te['chute'] over te['z_rampe']), instead of the block
        if te: return max(yt - 0.15 - max(0.0, z - zt) * te['chute'] / te['z_rampe'], -3.0) if (z < zt + te['z_rampe'] and abs(x) <= HLF[0]) else -3.0      # only over the wall's own length: past the ends the neighbour keeps its bank
        return -3.0               # inside the block behind the wall
    r = yt - 0.15 - max(0.0, zt - z) * tg - max(0.0, abs(x) - (HLF[0] - 1.0)) * ts
    return max(r, fl)
_mound0 = KD.mound_obj
def mound_obj(name, md, seed, lower=0.0):
    if not RAMP[0]: return _mound0(name, md, seed, lower)
    if lower: lower = RAMP[0].get('rise', 17.0)                   # the buried copy that rises during the second fall: the whole heap comes up, not the 3.5 m of the kit mound
    glisse = RAMP[0].get('glisse') if lower else None
    if glisse: lower = 0.0      # 7 Dec (author: 'l'eboulis sort du sol' is ugly): the hidden copy is the heap itself pushed back horizontally by 'glisse' metres, inside the masonry of the wall and of the block behind; it slides OUT during the fall
    n1 = KD.noise2(seed + 31, 2.2); n2 = KD.noise2(seed + 32, 0.8); (x0, x1), zc, hz, peak = md['x'], md['zc'], md['half'], md['peak']; pw = md.get('pow', 1.2); tx = md.get('taper', 3.0)
    rp_zt = RAMP[0]['z_top']
    def h(x, z):
        u = min(1.0, abs(z - zc) / hz); fz = math.cos(u * math.pi / 2) ** pw; e = max(0.0, max(x0 + tx - x, x - (x1 - tx))) / tx; fx = max(0.0, 1 - e)
        base = (peak + 3.0) * fz * fx * (0.85 + 0.15 * n1(x, z)) + 0.35 * n2(x, z) - 3.0
        rough = 0.5 * (0.55 * n1(x, z) + 0.45 * n2(x, z)) * min(1.0, max(0.0, (rp_zt - z) / 2.0))      # rubble relief +-0.5 m around the slope, none on the last 2 m before the block (flush arrival). 7 Dec: the noise is in [-1, 1] (mean 0); the first version subtracted 0.5 and the heap lay 0.55 m under its nominal slope (measured)
        if 'plancher' in RAMP[0]: base = -10.0          # 18 Dec (terre-plein): no kit mound under the scree, so the foot really goes down to the floor (-6 m) on the slope outside
        return max(base, ramp_h(x, z) + rough) - lower
    o = KD.field_obj(name, x0 - 5.0, x1 + 5.0, zc - hz, zc + hz, h, step=1.0)          # wider than the mound of the kit: the heap fans out sideways
    # 7 Dec: UV of the scree ALONG the slope (u = x, v = length down the slope), 20.48 m per image. The projection 'by the face' switched between the
    # top view and the front view from one facet to the next on a 47 degree slope (stones stretched by 1.4 and seams everywhere).
    bm = bmesh.new(); bm.from_mesh(o.data); uvl = bm.loops.layers.uv['UVMap']; cs = math.cos(math.radians(RAMP[0]['deg']))
    for f in bm.faces:
        for lp in f.loops:
            g = KD.b2g(tuple(lp.vert.co)); lp[uvl].uv = (g[0] / 20.48, (rp_zt - g[2]) / cs / 20.48 if g[2] < rp_zt else (rp_zt - g[2]) / 20.48)
    bm.to_mesh(o.data); bm.free()
    if glisse: o.data.transform(Matrix.Translation(KD.g2b((0.0, 0.0, glisse))))
    return o
KD.mound_obj = mound_obj
_ease0 = KD.ease
def ease(n, f0, f1, v0, v1, **k):
    """second fall of a wall with a scree: the kit lifts its mound by 3.5 m between frames 0 and 74; the scree is lifted by its whole height over the same frames"""
    if RAMP[0] and (f0, f1, v0, v1) == (0, 74, 0.0, 3.5):
        if RAMP[0].get('glisse'):
            g = RAMP[0]['glisse']; a, b = RAMP[0].get('glisse_images', (8, 90)); out = []
            for f in range(n):
                u = min(1.0, max(0.0, (f - a) / float(b - a))); out.append((0.0, 0.0, -g * u * u * (3 - 2 * u)))
            return out
        v1 = RAMP[0].get('rise', 17.0)
    return _ease0(n, f0, f1, v0, v1, **k)
KD.ease = ease
HLF = [10.0]          # half length of the wall being processed (6 Dec: citadel walls are longer than the 20 m of the kit)
import copy as _copy
LCOR = [False]       # L-shaped wall (m10b): the low x end of the long pan is the corner, nothing is cut there
for _i, _v in enumerate(v for v in CF.ALL.values() if v.get('cit_mur') or v.get('cit_L')):
    _h = _v['half']; _b = _copy.deepcopy(KD.BUILD['jerusalem_fort_straight_arches']); (_bx, *_rest) = _b['regions'][0]
    _b.update(half=_h, regions=[((-_h - 0.6, _h + 0.6, _bx[2], _bx[3]), *_rest)], heap=dict(box=(-_h + 0.5, _h - 0.5, -10.5, -2.2), peak=2.0), heap_blocks=int(round(14 * _h / 10)),
              walk_rubble=(-_h + 0.5, _h - 0.5, 3.1, 8.9), mound=dict(_b['mound'], x=(-_h - 2.0, _h + 2.0)), mound_blocks=int(round(30 * _h / 10)), seed=90 + _i, dust=dict(sx=_h / 10.0))
    if 'crust' in _b: _b['crust'] = (-_h, _h, _b['crust'][2], _b['crust'][3])
    if _v.get('rampe'): _b['mound'] = dict(_b['mound'], ramp=_v['rampe'])
    if _v.get('rampe') and 'mound_zc' in _v['rampe']: _b['mound'] = dict(_b['mound'], zc=_v['rampe']['mound_zc'], half=_v['rampe']['mound_half'])          # 18 Dec (terre-plein): the scree reaches 15 m in front and the earth bank 18 m behind
    KD.BUILD[_v['key']] = _b
def prepare(key):
    """reglages d'un mur, communs a destr2.py, bouts2.py et colonnes2.py (05/12 : les deux derniers n'appliquaient pas la regle des murs a portes,
    leurs bouts et leurs colonnes n'etaient pas coupes comme la piece principale : marche de 0,72 a 1,02 m)"""
    B = KD.BUILD[key]; B.pop('crust', None); HLF[0] = CF.HALF.get(key, 10.0); LCOR[0] = any(v['key'] == key and v.get('cit_L') for v in CF.ALL.values()); RAMP[0] = B.get('mound', {}).get('ramp'); PENTE[0] = next((v.get('pente') for v in CF.ALL.values() if v['key'] == key), None); KD.PHYS = dict(PHYS_DEFAUT, **(next((v.get('physique') for v in CF.ALL.values() if v['key'] == key), None) or {}))      # 7 Dec 11:31, author: 'ce sont toutes les animations de destructions qui doivent respecter une certaine physique pas seulement m6b'
    if KD.PHYS: B['chunk1'] = KD.PHYS.get('bloc1', 2.0); B['chunk2'] = KD.PHYS.get('bloc2', 2.6)      # smaller blocks than the 3 m boxes of the kit
    if key in NEW: B['src'] = NEW[key]
    CLOSE[0] = key in NEW
    TROU[0] = (3.4, 9.1, 7.0, 9.0) if 'stairs_door' in key and not next((v.get('esc4') for v in CF.ALL.values() if v['key'] == key), None) else None       # trou des deux tremies (x, z du jeu), voir tech_portes.py
    return B
if keys:
    rep = {}
    for key in keys:
        assert 'straight' in key or key in KD.BUILD and CF.HALF.get(key, 10.0) != 10.0, 'murs seulement (doc 21, 7.2) : ' + key
        B = prepare(key)
        rep[key] = dict(source=B['src'], **KD.run(key))
    json.dump(rep, open(f'{OUT}/rapport_{"_".join(k.replace("jerusalem_","") for k in keys)[:60]}.json', 'w'), indent=1)
    sys.stdout.flush(); os._exit(0)

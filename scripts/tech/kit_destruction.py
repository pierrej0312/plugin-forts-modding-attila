# -*- coding: utf-8 -*-
"""Etats endommage / detruit et animations d'effondrement de piece01 pour la tour, la tour-porte et la porte de Damas.
Methode : modele intact (notre export) coupe par une surface dentelee (booleen exact) ; faces de coupe en texture de cassure
vanilla (eastern_damage_bricks_all) ; la partie enlevee est decoupee en blocs de 3 m qui tombent (chute libre, rotation,
enfoncement sous le sol comme le vanilla : piece01_destruct02 finit a y -292) ; 20 im/s, 10 s, squelette `building`.
Tour : 3 niveaux comme eastern_fort_straight (intact, endommage, detruit + gravats). Portes : 2 niveaux comme eastern_fort_gateway_e.
Usage : python3 kit_destruction.py [cle ...]"""
import sys, os, math, json, random, shutil
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, bmesh, mathutils
import io_scene_rmv2
io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2, export_anim
from mathutils import Vector, Matrix, Quaternion
ns = {}
src = open('/root/w/jerusalem_wall_kit.py').read().replace('if __name__ == "__main__":', 'if False:')
exec(compile(src, 'kit', 'exec'), ns)
copy_pg = ns['copy_pg']
def g2b(p): return (-p[0], -p[2], p[1])
def b2g(c): return (-c[0], c[2], -c[1])
V = '/root/w/eastern_fort_straight/game_files/eastern_fort_straight_'
OUT = '/root/w/kit_destr'
LODS = [(100.0, None), (200.0, 0.5), (400.0, 1.0), (500.0, 2.0), (1000.0, 3.0)]
FPS, DUR = 20.0, 10.0
BOIS = None

BUILD = {
    'jerusalem_fort_tower': dict(src='/root/w/out/jerusalem_wall_tower/jerusalem_wall_tower_piece01_destruct01.rigid_model_v2', half=10.0,
        regions=[((-6.6, 6.6, -5.2, 14.5), 17.5, 2.0)], wall_cut=15.7, levels=3, seed=11,
        heap=dict(box=(-8.0, 8.0, -11.0, -5.6), peak=2.0), mound=dict(x=(-12.0, 12.0), zc=4.65, half=18.0, peak=3.4, pow=1.2, taper=3.0), sink1=True,     # blocs de 3 m d'une tour : s'enfoncent apres 1 s au sol
        chunk2=4.5, dest_cut=(2.0, 1.0, 0.4), topple2=2.5, heap_blocks=14, mound_blocks=30,
        dust=dict(light=((0.0, 12.0, 4.65), (20.0, 24.0, 21.0)), heavy=((0.0, 10.0, 4.65), (20.0, 20.0, 22.0)))),
    'jerusalem_fort_gatehouse': dict(src='/root/w/kit_destr/jerusalem_fort_gatehouse/jerusalem_fort_gatehouse_piece01_destruct01.rigid_model_v2', half=20.0,
        regions=[((-11.7, 11.7, -7.6, 16.8), 17.5, 2.0)], wall_cut=15.7, levels=2, seed=12,       # tour traversante (30/11) : coupe vers 17,5 m comme la tour
        dust=dict(light=((0.0, 12.0, 4.6), (40.0, 24.0, 23.0)), heavy=((0.0, 12.0, 4.6), (40.0, 24.0, 23.0)), sx=2.0)),
    # murs droits (30/11) : etats endommage / detruit faits sur NOTRE modele (avant : copies d'eastern_fort_straight).
    # Comme le vanilla : breche sur la moitie avant du haut (chemin de ronde garde a l'arriere, z >= 3), gravats tombes au pied,
    # blocs qui restent poses ; detruit : restes bas + butte de gravats qui monte du sol, base et gravats du pied qui s'enfoncent.
    **{new: dict(src=f'/root/w/out/{old}/{old}_piece01_destruct01.rigid_model_v2', half=10.0,
                 # breche alignee sur eastern_fort_straight endommage (mesure) : ~9 m sur la face, remonte a 15 m vers z 2,6
                 regions=[((-10.6, 10.6, -3.5, zb), 8.3, 1.0, 0.3, dict(ramp=(za, zb, 15.12)))], wall_cut=15.12, wall_amp=(0.03, 0.02), levels=3, seed=40 + i,
                 crust=(-10.0, 10.0, -0.1, zb - 0.1), heap=dict(box=(-9.5, 9.5, -10.5, -2.2), peak=2.0), heap_blocks=14,
                 walk_rubble=(-9.5, 9.5, wr0, 8.9 if wr0 > 2 else 2.9),
                 mound=dict(x=(-12.0, 12.0), zc=zc, half=hz, peak=3.4, pow=1.2, taper=3.0), mound_blocks=30,
                 sink1=False, push1=(2.4, 4.0), vx1=1.2, topple1=3.0, outward1=True, back_rest=(3.0, 15.02), settle1=-0.4,
                 chunk1=4.5, chunk2=4.5, topple2=2.5, dest_cut=(1.6, 0.8, 0.3))
       for i, (old, new, za, zb, zc, hz, wr0) in enumerate([
           ('jerusalem_wall_straight', 'jerusalem_fort_straight', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_arches', 'jerusalem_fort_straight_arches', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_hourds', 'jerusalem_fort_straight_hourds', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_narrow', 'jerusalem_fort_straight_narrow', 0.3, 1.0, 1.0, 16.0, 1.7),
           ('jerusalem_wall_straight_stairs_door', 'jerusalem_fort_straight_stairs_door', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_stairs_door_toit', 'jerusalem_fort_straight_stairs_door_toit', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_stairs_stone', 'jerusalem_fort_straight_stairs_stone', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_stairs_wood', 'jerusalem_fort_straight_stairs_wood', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_wall_straight_toit', 'jerusalem_fort_straight_toit', 1.2, 2.6, 4.25, 17.0, 3.1),
           ('jerusalem_citadel_straight', 'jerusalem_citadel_fort_straight', 1.2, 2.6, 4.25, 17.0, 3.1)])},
    # porte simple : 2 niveaux comme eastern_fort_gateway_e ; breche au-dessus de l'arc, cote exterieur
    'jerusalem_fort_gateway': dict(src='/root/w/out/jerusalem_wall_gateway/jerusalem_wall_gateway_piece01_destruct01.rigid_model_v2', half=10.0,
        regions=[((-10.6, 10.6, -4.0, 1.0), 13.4, 1.0, 0.3)], wall_cut=15.12, wall_amp=(0.03, 0.02), levels=2, seed=60, meta_src='gateway'),
    'jerusalem_fort_gate_damascus': dict(src='/root/w/out/jerusalem_wall_gate_damascus/jerusalem_wall_gate_damascus_piece01_destruct01.rigid_model_v2', half=30.0,
        regions=[((-28.6, -9.9, -17.2, 0.7), 16.5, 2.0), ((9.9, 28.6, -17.2, 0.7), 16.5, 2.0), ((-10.0, 10.0, -4.2, 0.7), 15.8, 1.2)], wall_cut=15.7, levels=2, seed=13,
        zmin_cut=-19.0, dust=dict(light=((0.0, 11.0, -3.5), (60.0, 22.0, 28.0)), heavy=((0.0, 11.0, -3.5), (60.0, 22.0, 28.0)), sx=3.0)),      # tours avancees jusqu'a z -16,7 (breteches d'angle) : surface de coupe etendue
}

# ---------------------------------------------------------------- outils
def noise2(seed, scale):
    rnd = random.Random(seed); cache = {}
    def g(i, j):
        if (i, j) not in cache: cache[(i, j)] = rnd.uniform(-1, 1)
        return cache[(i, j)]
    def f(x, z):
        x /= scale; z /= scale; i, j = math.floor(x), math.floor(z); u, v = x - i, z - j
        su, sv = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        a = g(i, j) * (1 - su) + g(i + 1, j) * su; b = g(i, j + 1) * (1 - su) + g(i + 1, j + 1) * su
        return a * (1 - sv) + b * sv
    return f

def height_damaged(B):
    n1 = noise2(B['seed'], 2.5); n2 = noise2(B['seed'] + 7, 0.9)
    wa1, wa2 = B.get('wall_amp', (0.35, 0.15))
    def h(x, z):
        for reg in B['regions']:
            (x0, x1, z0, z1), base, amp = reg[:3]; amp2 = reg[3] if len(reg) > 3 else 0.4
            if x0 <= x <= x1 and z0 <= z <= z1:
                opt = reg[4] if len(reg) > 4 else {}
                if 'ramp' in opt:            # breche plus profonde en facade (vanilla : ~9 m sur la face, 14,5..15 a z 4)
                    za, zb, top = opt['ramp']; u = min(1.0, max(0.0, (z - za) / (zb - za)))
                    b_ = base + (top - base) * u; k = 1.0 - u
                    return b_ + k * (amp * n1(x, z) + amp2 * n2(x, z))
                return base + amp * n1(x, z) + amp2 * n2(x, z)
        return B['wall_cut'] + wa1 * n1(x, z) + wa2 * n2(x, z)
    return h

def height_destroyed(B):
    n1 = noise2(B['seed'] + 3, 3.0); n2 = noise2(B['seed'] + 9, 1.1)
    b0, a1, a2 = B.get('dest_cut', (3.2, 1.6, 0.5))
    return lambda x, z: b0 + a1 * n1(x, z) + a2 * n2(x, z)

def cutter(name, H, hfun, top=90.0, step=0.8, zmin=-9.0):
    """solide ferme : dessous = surface dentelee y = h(x, z) (repere du jeu), dessus a y = top ; z de zmin a 18"""
    bm = bmesh.new(); xs = [-H - 1.5 + step * i for i in range(int((2 * H + 3) / step) + 1)]; zs = [zmin + step * j for j in range(int((18.0 - zmin) / step) + 1)]
    low = [[bm.verts.new(g2b((x, hfun(x, z), z))) for z in zs] for x in xs]
    high = [[bm.verts.new(g2b((x, top, z))) for z in zs] for x in xs]
    nx, nz = len(xs), len(zs)
    for i in range(nx - 1):
        for j in range(nz - 1):
            bm.faces.new([low[i][j], low[i][j + 1], low[i + 1][j + 1], low[i + 1][j]])
            bm.faces.new([high[i][j], high[i + 1][j], high[i + 1][j + 1], high[i][j + 1]])
    for i in range(nx - 1):
        bm.faces.new([low[i][0], low[i + 1][0], high[i + 1][0], high[i][0]]); bm.faces.new([low[i + 1][-1], low[i][-1], high[i][-1], high[i + 1][-1]])
    for j in range(nz - 1):
        bm.faces.new([low[0][j + 1], low[0][j], high[0][j], high[0][j + 1]]); bm.faces.new([low[-1][j], low[-1][j + 1], high[-1][j + 1], high[-1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def box_obj(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    a, b = Vector(g2b((x0, y0, z0))), Vector(g2b((x1, y1, z1)))
    o.location = (a + b) / 2; o.scale = (abs(b.x - a.x), abs(b.y - a.y), abs(b.z - a.z)); return o

DMG_MAT = bpy.data.materials.new('cassure')

def boolean(o, cut, op):
    """copie de o avec le booleen applique ; faces creees par la coupe -> materiau 'cassure' (indice 1)"""
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    if len(c.data.materials) == 0: c.data.materials.append(bpy.data.materials.get('pierre') or bpy.data.materials.new('pierre'))
    if DMG_MAT.name not in [m.name for m in c.data.materials if m]: c.data.materials.append(DMG_MAT)
    di = [i for i, mm in enumerate(c.data.materials) if mm and mm.name == DMG_MAT.name][0]
    cut.data.materials.clear()
    for i in range(di): cut.data.materials.append(None)
    cut.data.materials.append(DMG_MAT)
    for p in cut.data.polygons: p.material_index = di          # faces de coupe -> case 'cassure' de la cible
    m = c.modifiers.new('b', 'BOOLEAN'); m.object = cut; m.operation = op; m.solver = 'EXACT'
    for a_, v_ in (('use_hole_tolerant', True), ('use_self', True)):
        try: setattr(m, a_, v_)
        except Exception: pass
    try: m.material_mode = 'INDEX'
    except Exception: pass
    bpy.context.view_layer.objects.active = c
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg))
    c.modifiers.clear(); old = c.data; c.data = me; bpy.data.meshes.remove(old)
    return c

def split_damage(o):
    """separe les faces de materiau 'cassure' dans un objet a part ; UV en projection boite 1 rep. / 2 m"""
    idx = [i for i, m in enumerate(o.data.materials) if m and m.name == DMG_MAT.name]
    bm = bmesh.new(); bm.from_mesh(o.data)
    dm = [f for f in bm.faces if f.material_index in idx]
    bm2 = bmesh.new(); vmap = {}
    for f in dm:
        vs = [vmap.setdefault(v.index, bm2.verts.new(v.co)) for v in f.verts]
        try: bm2.faces.new(vs)
        except ValueError: pass
    uvl = bm2.loops.layers.uv.new('UVMap'); bm2.loops.layers.uv.new('UVMap_1')
    for f in bm2.faces:
        n = f.normal; ax = max(range(3), key=lambda k: abs(n[k]))
        for lp in f.loops:
            c = lp.vert.co; u, v = [c[k] for k in range(3) if k != ax]; lp[uvl].uv = (u / 2.0, v / 2.0)
    bmesh.ops.delete(bm, geom=dm, context='FACES'); bm.to_mesh(o.data); bm.free()
    me = bpy.data.meshes.new(o.name + '_cassure'); bm2.to_mesh(me); bm2.free()
    d = bpy.data.objects.new(o.name + '_cassure', me); bpy.context.scene.collection.objects.link(d)
    for i in sorted(idx, reverse=True): o.data.materials.pop(index=i)
    return d if len(me.polygons) else None

def load_vanilla_props():
    """reglages Total War des sous-maillages vanilla : cassure (eastern_damage_bricks_all) et gravats (eastern_wall_rubble)"""
    root, _ = import_rmv2.import_file(bpy.context, V + 'piece01_destruct02.rigid_model_v2', {'import_lods': 'ALL', 'build_materials': False,
                                      'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0})
    dmg = rub = None
    for o in root.all_objects:
        if o.type != 'MESH': continue
        t = [s.path for s in o.rmv2.textures if s.path]
        if t and 'damage_bricks' in t[0] and dmg is None: dmg = o
        if t and 'rubble' in t[0] and rub is None: rub = o
    return root, dmg, rub

def import_intact(path):
    root, _ = import_rmv2.import_file(bpy.context, path, {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '',
                                      'create_attach_empties': False, 'global_scale': 1.0})
    # LOD 0 = la collection la plus proche (camera_distance). L'ancien test sur le nom ('lod0') echouait quand le nom depasse 63 caracteres
    # (jerusalem_fort_straight_stairs_door_toit_...) : Blender le tronque, tous les LOD etaient alors pris -> 5 murs superposes, facade noire.
    lod0 = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)[:1]
    objs = [o for o in (lod0[0].objects if lod0 else root.all_objects) if o.type == 'MESH']
    return root, objs

def lod_mesh(o, angle):
    if angle is None: return o.data.copy()
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(angle); m.delimit = {'UV'}
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c)
    return me

SLIVER_FIX = True
def export_static(path, parts, troot, name_stem, lods=True):
    """parts : [(objet, objet_modele_de_reglages)] -> .rigid_model_v2 (5 LOD ou 1)"""
    root = bpy.data.collections.new(os.path.basename(path)[:-15]); bpy.context.scene.collection.children.link(root)
    copy_pg(troot.rmv2, root.rmv2); root.rmv2.is_rmv2_root = True; root.rmv2.skeleton_name = ''
    for li, (dist, ang) in enumerate(LODS if lods else LODS[:1]):
        lc = bpy.data.collections.new(f'{root.name}_lod{li + 1:02d}'); root.children.link(lc)
        lc.rmv2.lod_level = li; lc.rmv2.camera_distance = dist; lc.rmv2.quality_level = 0
        if hasattr(lc.rmv2, 'lod_values_set'): lc.rmv2.lod_values_set = True
        for k, (o, tm) in enumerate(parts):
            me = lod_mesh(o, ang); nm = f'{name_stem}_lod{li + 1:02d}_{k}'
            if SLIVER_FIX:          # 5 Dec: sliver triangles removed from every static model (90 to 170 per model measured, 0 to 8 in vanilla)
                import bmesh as _bm, sys as _sys
                if '/root/w/geo/kit2' not in _sys.path: _sys.path.insert(0, '/root/w/geo/kit2')
                import sliver_fix as _SF
                b_ = _bm.new(); b_.from_mesh(me); _bm.ops.triangulate(b_, faces=b_.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY'); r_ = _SF.fix(b_); b_.to_mesh(me); b_.free()
                export_static.slivers = tuple(x + y for x, y in zip(getattr(export_static, 'slivers', (0, 0)), r_))
            c = bpy.data.objects.new(nm, me); lc.objects.link(c); copy_pg(tm.rmv2, c.rmv2); c.rmv2.model_name = name_stem
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in root.all_objects: o.select_set(True)
    st, warn = export_rmv2.export_file(bpy.context, path, {'source': 'AUTO', 'version': '6', 'skeleton_name': '', 'apply_modifiers': True,
                                                           'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    return st

def est_pierre(tm): return any('stonewall' in (t.path or '') for t in tm.rmv2.textures)
def coupes(a, b, n, rnd):
    """n intervalles de largeurs inegales (0,45 a 1,55 fois la moyenne) entre a et b : blocs de tailles variees a nombre egal
    (relecture animateur du 05/12 : nos blocs faisaient tous 5 m, le vanilla 1,4 a 7,6 m, la chute se lisait comme une grille de cubes)"""
    if n <= 1: return [a, b]
    w = [rnd.uniform(0.45, 1.55) for _ in range(n)]; t = sum(w); out = [a]
    for x in w[:-1]: out.append(out[-1] + (b - a) * x / t)
    return out + [b]
def iles_objets(c):
    """separe un objet en ses morceaux d'un seul tenant (le plus gros d'abord) ; rend [c] s'il n'y en a qu'un"""
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.faces.ensure_lookup_table(); seen = set(); iles = []
    for f0 in bm.faces:
        if f0.index in seen: continue
        isl = {f0.index}; pile = [f0]
        while pile:
            f = pile.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in isl: isl.add(g.index); pile.append(g)
        seen |= isl; iles.append(isl)
    if len(iles) < 2: bm.free(); return [c]
    def dim(isl):
        vs = {v for i in isl for v in bm.faces[i].verts}; return max(max(v.co[k] for v in vs) - min(v.co[k] for v in vs) for k in range(3))
    iles = sorted([i for i in iles if dim(i) >= 0.5], key=len, reverse=True); out = []
    for isl in iles:
        b2 = bm.copy(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in isl], context='FACES')
        o2 = c.copy(); o2.data = c.data.copy(); bpy.context.scene.collection.objects.link(o2); b2.to_mesh(o2.data); b2.free(); out.append(o2)
    bm.free(); bpy.data.objects.remove(c); return out or []
def chunks_of(objs, H, size=3.0):
    """decoupe des objets en blocs (booleen INTERSECT avec une grille de boites) ; retourne [(objet_bloc, reglages, genre)].
    v9 (05/12) : la pierre donne la grille ; les objets minces non pierre (sol du chemin de ronde, marches) sont coupes par la MEME grille et
    suivent le bloc de pierre de leur case (genre 'avec') : ils en sont le couvercle. Avant, ils tombaient a part en feuilles de 1 a 2 cm
    et les blocs etaient ouverts sur le dessus (25 a 113 m2 de faces vues de dos par mur dans l'etat endommage)."""
    out = []; objs = [(o, tm) for o, tm in objs if len(o.data.polygons)]
    pierres = [(o, tm) for o, tm in objs if est_pierre(tm)]; minces = [(o, tm) for o, tm in objs if not est_pierre(tm) and len(o.data.polygons) <= 300]
    autres = [(o, tm) for o, tm in objs if not est_pierre(tm) and len(o.data.polygons) > 300]
    if not pierres: autres = minces + autres; minces = []
    def grille(o, rnd):
        pts = [b2g(tuple(v.co)) for v in o.data.vertices]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        z0, z1 = min(p[2] for p in pts), max(p[2] for p in pts)
        nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size)); nz = 2 if z1 - z0 > 4 else 1
        xs = coupes(x0, x1, nx, rnd); zs = coupes(z0, z1, nz, rnd)
        return [(xs[i] - 0.01, xs[i + 1] + 0.01, ya - 0.01, yb + 0.01, zs[k] - 0.01, zs[k + 1] + 0.01)
                for i in range(nx) for k in range(nz) for ya, yb in zip(*(lambda c: (c[:-1], c[1:]))(coupes(y0, y1, ny, rnd)))]
    def coupe(o, tm, cell, genre):
        bx = box_obj('cell', *cell); c = boolean(o, bx, 'INTERSECT'); bpy.data.objects.remove(bx)
        if len(c.data.polygons) < (4 if genre == 'piece' else 1): bpy.data.objects.remove(c); return False
        # un bloc = UN morceau d'un seul tenant (05/12 : deux morceaux separes dans la meme case tombaient ensemble, l'un restait
        # en l'air au repos : 1,45 et 1,95 m de vide sur narrow). Les morceaux de moins de 0,5 m sont abandonnes.
        cs = iles_objets(c) if genre == 'piece' and est_pierre(tm) else [c]; ok = False
        for c_ in cs:
            d = split_damage(c_)
            if not len(c_.data.polygons) and not d: bpy.data.objects.remove(c_); continue
            out.append((c_, tm, genre)); ok = True
            if d: out.append((d, None, 'cassure'))
        return ok
    for n_, (o, tm) in enumerate(pierres):
        rnd = random.Random(1000 + 7 * n_ + int(size * 10))
        for cell in grille(o, rnd):
            ok = coupe(o, tm, cell, 'piece')
            if n_ == 0:
                for m, tmm in minces: coupe(m, tmm, cell, 'avec' if ok else 'piece')
    for n_, (o, tm) in enumerate(autres):
        rnd = random.Random(2000 + 7 * n_ + int(size * 10))
        for cell in grille(o, rnd): coupe(o, tm, cell, 'piece')
    return out

def simulate(centres, seed, sink_to=-60.0, sink=True, collapse=False, push=(0.5, 2.5), vx_max=0.8, topple=0.0, outward=False, back_rest=None, grounds=None, sizes=None):
    """trajectoires des blocs, reglees sur eastern_fort_straight (lu, 20 im/s) :
    - les blocs se mettent en mouvement tout de suite (vanilla : 0,05..0,95 s), basculent un moment (0..topple s) puis tombent ;
      les impacts s'etalent ainsi jusqu'a ~5,8 s comme le vanilla ; un rebond, puis repos ;
    - sink=True (ancien mode, tour / portes) : pose 1 s au sol puis s'enfonce ;
    - sink=False (chute vers l'endommage) : vers l'exterieur (~4 m), blocs poses ; ceux de l'arriere restent sur le chemin de ronde ;
    - collapse=True (destruction) : sur place (|dz| ~1,9 m, moyenne nulle) ; ~45 % poses, ~33 % s'enfoncent en partie (y -1..-9),
      ~22 % traversent le sol (y -100 et plus bas a 10 s).
    Retourne les impacts (temps, x, y, z) pour caler les sons (simulate.hits)."""
    rnd = random.Random(seed); n = int(DUR * FPS) + 1; tr = []; hits = []; used = []; back = []
    for ic, c in enumerate(centres):
        x, y, z = c; vx = rnd.uniform(-vx_max, vx_max); vy = rnd.uniform(0, 1.0)
        if outward: vz = -rnd.uniform(*push) if z < 3.0 else rnd.uniform(-0.3, 0.3)
        else: vz = (-1 if z < 4.5 else 1) * rnd.uniform(*push)
        fate = 'old' if sink else 'rest'
        if collapse:
            vx = rnd.uniform(-1.0, 1.0); vz = rnd.uniform(-3.2, 3.2); vy = rnd.uniform(0, 0.5)
            r = rnd.random(); fate = 'rest' if r < 0.45 else 'part' if r < 0.78 else 'deep'     # vanilla : 23 / 17 / 11 sur 51
        depth = rnd.uniform(-9.0, -1.0)
        t0 = rnd.uniform(0.05, 0.95); tp = rnd.uniform(0.0, topple)
        if collapse: tp *= max(0.3, 1.0 - y / 20.0)       # 05/12 (relecture animation v6b) : un bloc haut ne part pas apres ceux qui le portent (bloc de l'escalier de stairs_stone seul en l'air jusqu'a l'image 60)
        if tp < 2.0 / FPS: tp = 0.0          # 05/12 : un basculement plus court qu'une image faisait sauter le bloc de 0,47 m a sa premiere image (saut d'une image mesure dans la seconde chute)
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); w = rnd.uniform(0.6, 2.2)
        if sizes: w *= min(1.0, 2.5 / sizes[ic])
        ground = rnd.uniform(0.2, 2.3)
        isb = bool(back_rest and z >= back_rest[0] and y > back_rest[1])
        if isb: ground = back_rest[1]; vz = rnd.uniform(-0.3, 0.3)   # reste sur le chemin de ronde
        gros = min(1.0, 2.5 / sizes[ic]) if sizes else 1.0     # 05/12 : un gros bloc (escalier, 5 a 10 m) tourne moins : tourne comme un petit, son bout montait de 1,2 a 2,2 m (vanilla : 1,13 m au plus)
        rot = 0.0 if isb else gros     # 05/12 : un morceau qui reste sur le chemin de ronde ne tourne pas, il se pose a plat (tourne, son point bas descendait sous le sol du chemin de ronde et il fallait le remonter d'un coup)
        if isb and z > 8.3: vz = -rnd.uniform(0.6, 1.2)              # 05/12 : pas au bord cote ville (un bloc de 2,3 m3 finissait sur le palier haut de l'escalier) : il glisse vers le milieu du chemin de ronde
        if grounds is not None and grounds[ic] is not None: ground = grounds[ic]      # hauteur de repos imposee (raccord avec l'etat suivant)
        if not isb and (grounds is None or grounds[ic] is None): ground = min(ground, y - 0.45)     # 05/12 : un bloc deja plus bas que sa hauteur de repos y REMONTAIT d'un coup a l'impact (saut d'une image)
        used.append(ground); back.append(isb)
        sz = -1.0 if vz < 0 else 1.0
        x1, y1, z1 = x + 0.15 * vx, max(y - 0.4, min(y, ground)), z + 0.25 * sz          # fin du basculement (05/12 : jamais sous la hauteur de repos : un morceau du chemin de ronde qui n'a que 0,1 m a descendre plongeait de 0,4 m puis remontait d'un coup)
        frames = []; state = 'fall'; t_land = None; land = None; tb = None; bounce_v = 0.0; ang_rest = 0.0; ang_rest2 = None; t_rest = None
        t_sink = 5.5 + 3.0 * ((ic * 0.618) % 1.0)        # seconde chute : chaque bloc pose disparait sous le sol apres son repos, en decale (comme le vanilla : 51 de ses 98 morceaux finissent sous le sol)
        for f in range(n):
            t = f / FPS
            if t < t0: frames.append(((x, y, z), 0.0)); continue
            if t < t0 + tp:
                u = (t - t0) / tp; frames.append(((x + (x1 - x) * u, y + (y1 - y) * u * u, z + (z1 - z) * u * u), rot * 0.15 * u * u)); continue
            tt = t - (t0 + tp); sx, sy, sz_ = (x1, y1, z1) if tp > 0 else (x, y, z)
            if state == 'fall':
                px, py, pz = sx + vx * tt, sy + vy * tt - 4.905 * tt * tt, sz_ + vz * tt; ang = rot * (0.15 + w * tt)
                if py <= ground:
                    hits.append((t, px, ground, pz)); vimp = abs(vy - 9.81 * tt)
                    if fate in ('part', 'deep'): state = fate + '_'; t_land = tt
                    elif fate == 'old': state = 'old'; land = (px, pz); t_land = tt; py = ground; ang_rest = ang
                    else: state = 'bounce'; land = (px, pz); t_land = tt; bounce_v = 0.22 * vimp; py = ground; ang_rest = ang
                frames.append(((px, py, pz), ang)); continue
            if state in ('part_', 'deep_'):
                px, py, pz = sx + vx * tt, sy + vy * tt - 4.905 * tt * tt, sz_ + vz * tt
                if state == 'part_' and py <= depth: state = 'rest'; land = (px, pz); ground = depth; ang_rest = rot * (0.15 + w * tt)
                py = max(py, sink_to * 5); frames.append(((px, py, pz), rot * (0.15 + w * tt))); continue
            if state == 'bounce':
                tb_ = tt - t_land; hb = bounce_v * tb_ - 4.905 * tb_ * tb_
                bx, bz = land[0] + 0.4 * vx * tb_, land[1] + 0.4 * vz * tb_
                if hb <= 0 and tb_ > 0.05:
                    hits.append((t, bx, ground, bz)); state = 'rest'; land = (bx, bz); hb = 0.0
                frames.append(((bx, ground + max(0.0, hb), bz), ang_rest + rot * 0.5 * w * tb_)); ang_rest2 = ang_rest + rot * 0.5 * w * tb_; continue
            if state == 'old':
                py = max(ground - max(0.0, tt - t_land - 1.0) * 8.0, sink_to); frames.append(((land[0], py, land[1]), ang_rest)); continue
            # 05/12 : ang_rest2 etait lu dans locals() et restait celui du bloc PRECEDENT pour les blocs qui s'enfoncent en partie :
            # ils tournaient d'un coup en arrivant au repos (jusqu'a 158 degres en une image, releve par l'animateur)
            if t_rest is None: t_rest = t
            py = ground
            if collapse:
                dt = t - max(t_sink, t_rest + 0.6)
                if dt > 0: py = max(ground - 4.0 * dt * dt, sink_to)
            frames.append(((land[0], py, land[1]), ang_rest2 if ang_rest2 is not None else ang_rest))
        tr.append((frames, ax))
    simulate.hits = sorted(hits); simulate.grounds = used; simulate.back = back
    return tr

def export_anim_model(path_model, path_anim, parts, troot, dmg_tm, static_parts, seed, specials=(), sink=True, collapse=False, push=(0.5, 2.5), vx_max=0.8, settle=None, customs=(), **kw):
    """modele anime (1 LOD, squelette building) + .anim : un os par bloc qui tombe, un os fixe pour ce qui reste debout"""
    arm_data = bpy.data.armatures.new('building'); arm = bpy.data.objects.new(os.path.basename(path_anim)[:-5], arm_data)
    bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    groups = []          # (nom d'os, centre jeu, [objets])
    if static_parts:
        b = arm_data.edit_bones.new('building'); b.head = (0, 0, 0); b.tail = (0, 0, 0.5); groups.append(('building', None, static_parts))
    for i, (o, tm, kind) in enumerate(parts):
        if kind != 'piece' or len(o.data.vertices) == 0: continue
        pts = [tuple(v.co) for v in o.data.vertices]; cb = Vector([sum(p[k] for p in pts) / len(pts) for k in range(3)])
        nm = 'building.%03d' % (len(groups)); b = arm_data.edit_bones.new(nm); b.head = cb; b.tail = cb + Vector((0, 0, 0.5))
        objs = [(o, tm)]; j = i + 1
        while j < len(parts) and parts[j][2] in ('cassure', 'avec'):
            if len(parts[j][0].data.vertices): objs.append((parts[j][0], dmg_tm if parts[j][2] == 'cassure' else parts[j][1]))
            j += 1
        groups.append((nm, b2g(tuple(cb)), objs))
    cust = []                                   # 05/12 : groupes a trajectoire sur mesure (bois) : (nom d'os, centre Blender, objets, matrices monde par image)
    for objs, mats in customs:
        pts = [tuple(v.co) for o, _ in objs for v in o.data.vertices]
        if not pts: continue
        cb = Vector([sum(p[k] for p in pts) / len(pts) for k in range(3)])
        nm = 'building.c%02d' % len(cust); b = arm_data.edit_bones.new(nm); b.head = cb; b.tail = cb + Vector((0, 0, 0.5))
        cust.append((nm, cb, objs, mats))
    spec = []                                   # (nom d'os, centre jeu, objets, decalages y par image)
    for objs, dys in specials:
        pts = [tuple(v.co) for o, _ in objs for v in o.data.vertices]
        if not pts: continue
        cb = Vector([sum(p[k] for p in pts) / len(pts) for k in range(3)])
        nm = 'building.%03d' % (len(groups) + len(spec)); b = arm_data.edit_bones.new(nm); b.head = cb; b.tail = cb + Vector((0, 0, 0.5))
        spec.append((nm, b2g(tuple(cb)), objs, dys))
    if collapse:
        # 05/12 (decision de l'auteur, relecture animation v6b) : seconde chute allegee. Dans chaque groupe (un os), les meshes de meme materiau
        # sont reunis, et un couvercle de chemin de ronde de 24 triangles ou moins passe dans le mesh de cassure du bloc (un mesh de moins par bloc).
        def _fusion(objs):
            def nt(o): return sum(len(q.vertices) - 2 for q in o.data.polygons)
            cass = next((o for o, tm in objs if tm is dmg_tm), None); par_tm = {}; ordre = []
            for o, tm in objs:
                if tm is not dmg_tm and not est_pierre(tm) and nt(o) <= 24 and cass is not None: tm = dmg_tm
                if id(tm) not in par_tm: par_tm[id(tm)] = (tm, []); ordre.append(id(tm))
                par_tm[id(tm)][1].append(o)
            out = []
            for k in ordre:
                tm, os_ = par_tm[k]
                if len(os_) == 1: out.append((os_[0], tm)); continue
                bm = bmesh.new()
                for o in os_: bm.from_mesh(o.data)
                me = bpy.data.meshes.new(os_[0].name + '_f'); bm.to_mesh(me); bm.free()
                n = bpy.data.objects.new(os_[0].name + '_f', me); bpy.context.scene.collection.objects.link(n); out.append((n, tm))
            return out
        groups = [(nm, cg, _fusion(objs)) for nm, cg, objs in groups]; spec = [(nm, cg, _fusion(objs), dys) for nm, cg, objs, dys in spec]
    bpy.ops.object.mode_set(mode='OBJECT')
    print('groupes', len(groups), 'parts', len(parts), [k for _,_,k in parts][:4], [len(o.data.vertices) for o,_,k in parts][:4])
    root = bpy.data.collections.new(os.path.basename(path_model)[:-15]); bpy.context.scene.collection.children.link(root)
    copy_pg(troot.rmv2, root.rmv2); root.rmv2.is_rmv2_root = True; root.rmv2.skeleton_name = 'building'
    lc = bpy.data.collections.new(root.name + '_lod01'); root.children.link(lc); lc.rmv2.lod_level = 0; lc.rmv2.camera_distance = 100.0
    if hasattr(lc.rmv2, 'lod_values_set'): lc.rmv2.lod_values_set = True
    for nm, cg, objs in groups + [(s[0], s[1], s[2]) for s in spec] + [(c[0], None, c[2]) for c in cust]:
        for o, tm in objs:
            c = bpy.data.objects.new(o.name + '_a', o.data); lc.objects.link(c); copy_pg(tm.rmv2, c.rmv2); c.rmv2.model_name = 'building'
            con = c.constraints.new('CHILD_OF'); con.target = arm; con.subtarget = nm
            con.inverse_matrix = (arm.matrix_world @ arm.pose.bones[nm].matrix).inverted()
    # animation des os
    moving = [(nm, cg) for nm, cg, _ in groups if cg is not None]
    def _taille(objs):
        co = [v.co for o, _ in objs for v in o.data.vertices]
        return max(max(q[i] for q in co) - min(q[i] for q in co) for i in range(3)) if co else 1.0
    kw['sizes'] = [_taille(objs) for nm, cg, objs in groups if cg is not None]
    tr = simulate([cg for _, cg in moving], seed, sink=sink, collapse=collapse, push=push, vx_max=vx_max, **kw)
    gm = [g for g in groups if g[1] is not None]
    def pose_finale(k):                      # matrice Blender de la derniere image du bloc k (meme transformation que l'os)
        frames, ax = tr[k]; p, ang = frames[-1]; cb = Vector(g2b(gm[k][1])); d = Vector(g2b(p)) - cb
        return Matrix.Translation(cb + d) @ Quaternion(Vector(g2b(tuple(ax))).normalized(), ang).to_matrix().to_4x4() @ Matrix.Translation(-cb)
    export_anim_model.fallen = []
    if settle is not None and not sink and not collapse:
        # Mesure sur eastern_fort_straight (4/12) : chaque bloc de la chute finit EXACTEMENT sur la geometrie de l'etat endommage (31 blocs sur 31, ecart 0,00 m)
        # et son point le plus bas est le plus souvent a -0,4 m. On regle donc la hauteur de repos de chaque bloc pour que son point bas soit a `settle`,
        # puis on rend les blocs dans leur pose finale pour les mettre dans le modele statique de l'etat suivant.
        bas0 = [min(v.co.z for o, _ in gm[k][2] for v in o.data.vertices) for k in range(len(gm))]
        def cible(k):       # 05/12 : un morceau du chemin de ronde dont le dessous est deja plus bas que le sol du chemin de ronde (mur etroit) ne remonte pas : il reste a sa hauteur
            return min(kw['back_rest'][1] - 0.02, bas0[k]) if simulate.back[k] else settle
        for _ in range(10):
            gr = list(simulate.grounds)
            for k in range(len(gm)):
                M = pose_finale(k); low = min((M @ v.co).z for o, _ in gm[k][2] for v in o.data.vertices)
                gr[k] = gr[k] + (cible(k) - low)     # ceux du chemin de ronde : poses dessus, plus a moitie enfonces
            tr = simulate([cg for _, cg in moving], seed, sink=sink, collapse=collapse, push=push, vx_max=vx_max, grounds=gr, **kw)
        # le reglage par iterations ne converge pas toujours (la hauteur de repos change la duree de chute, donc l'angle au repos) :
        # l'ecart restant est repris sur la fin de la trajectoire, entre l'arrivee pres du sol et l'arret
        for k in range(len(gm)):
            M = pose_finale(k); low = min((M @ v.co).z for o, _ in gm[k][2] for v in o.data.vertices)
            dlt = cible(k) - low
            if abs(dlt) < 0.005: continue
            fr, ax_ = tr[k]; yf = fr[-1][0][1]; i0 = next(i for i, q in enumerate(fr) if q[0][1] <= yf + 0.6)
            i1 = max([i for i in range(1, len(fr)) if fr[i][0] != fr[i - 1][0]] or [i0]); i1 = max(i1, i0 + 1)
            tr[k] = ([((q[0][0], q[0][1] + dlt * min(1.0, max(0.0, (i - i0) / float(i1 - i0))), q[0][2]), q[1]) for i, q in enumerate(fr)], ax_)
        export_anim_model.mal_poses = 0
        for k in range(len(gm)):
            M = pose_finale(k); low = min((M @ v.co).z for o, _ in gm[k][2] for v in o.data.vertices)
            if abs(low - cible(k)) > 0.08: export_anim_model.mal_poses += 1; print('mal pose', k, 'bas', round(low, 2), 'arriere', simulate.back[k], 'centre', [round(c, 1) for c in gm[k][1]], 'sol', round(simulate.grounds[k], 2), [o.name for o, _ in gm[k][2]][:2], 'sommets', sum(len(o.data.vertices) for o, _ in gm[k][2]))
            for o, tm in gm[k][2]:
                me = o.data.copy(); me.transform(M); c = bpy.data.objects.new(o.name + '_tombe', me); bpy.context.scene.collection.objects.link(c)
                export_anim_model.fallen.append((c, tm))
    export_anim_model.hits = simulate.hits
    act = bpy.data.actions.new(arm.name); arm.animation_data_create(); arm.animation_data.action = act
    n = int(DUR * FPS) + 1; bpy.context.scene.render.fps = int(FPS); bpy.context.scene.frame_start = 0; bpy.context.scene.frame_end = n - 1
    for (nm, cg), (frames, ax) in zip(moving, tr):
        pb = arm.pose.bones[nm]; pb.rotation_mode = 'QUATERNION'
        axb = Vector(g2b(tuple(ax))).normalized()
        for f, (p, ang) in enumerate(frames):
            d = Vector(g2b(p)) - Vector(g2b(cg))
            pb.location = pb.bone.matrix_local.to_3x3().inverted() @ d
            pb.rotation_quaternion = Quaternion(pb.bone.matrix_local.to_3x3().inverted() @ axb, ang)
            pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
    for nm, cg, objs, dys in spec:
        if callable(dys): dys = dys(simulate.hits)
        pb = arm.pose.bones[nm]; pb.rotation_mode = 'QUATERNION'
        for f in range(n):
            d = Vector(g2b((0.0, dys[min(f, len(dys) - 1)], 0.0))) - Vector(g2b((0.0, 0.0, 0.0)))
            pb.location = pb.bone.matrix_local.to_3x3().inverted() @ d
            pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
    export_anim_model.fallen_customs = []
    for nm, cb, objs, mats in cust:
        pb = arm.pose.bones[nm]; pb.rotation_mode = 'QUATERNION'; Bm = pb.bone.matrix_local.to_3x3(); Bi = Bm.inverted()
        for f in range(n):
            M = mats[min(f, len(mats) - 1)]; R = M.to_3x3(); d = (M @ cb) - cb
            pb.location = Bi @ d; pb.rotation_quaternion = (Bi @ R @ Bm).to_quaternion()
            pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
        for o, tm in objs:
            me = o.data.copy(); me.transform(mats[-1]); c = bpy.data.objects.new(o.name + '_tombe', me); bpy.context.scene.collection.objects.link(c)
            export_anim_model.fallen_customs.append((c, tm))
    if 'building' in arm.pose.bones:
        pb = arm.pose.bones['building']
        for f in (0, n - 1): pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
    # 05/12 (relecture v9) : pose de repos avant l'export. Sans cela, quand le modele n'a que des trajectoires sur mesure (vantaux), les sommets etaient ecrits dans la pose de la derniere image.
    bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
    # export : modele puis animation
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in root.all_objects: o.select_set(True)
    root.objects.link(arm)
    st = export_rmv2.export_file(bpy.context, path_model, {'source': 'AUTO', 'version': '6', 'skeleton_name': 'building', 'apply_modifiers': False,
                                                           'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    for o in bpy.context.selected_objects: o.select_set(False)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    sa = export_anim.export_file(bpy.context, path_anim, {'global_scale': 1.0})
    # format Attila : .anim version 5 (lu sur les 4 animations d'eastern_fort_straight), squelette `building`, os du meme nom
    from io_scene_rmv2 import anim_format as af
    a = af.load(open(path_anim, 'rb').read()); ra = af.resolve_all(a)
    import numpy as np
    T = np.array(ra.translations, np.float32); Q = np.array(ra.rotations, np.float32)
    # os de Blender orientes vers le haut : l'exporteur met leur orientation de repos dans les rotations (q0 = 90 degres sur X).
    # Le vanilla a q0 = identite et des sommets exprimes autour de l'origine de l'os : on retire l'orientation de repos.
    def qmul(a, b):
        ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]; bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
        return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                         aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
    q0c = Q[0:1].copy(); q0c[..., :3] *= -1
    Q = qmul(Q, np.repeat(q0c, Q.shape[0], 0)).astype(np.float32)
    from io_scene_rmv2 import rmv2_format as rf
    rmm = rf.load(open(path_model, 'rb').read())
    for lod in rmm.lods:
        for mm in lod.models:
            bi = mm.material.matrix_index
            if bi is None or bi < 0 or not np.abs(T[:, bi]).max() > 1e-4: continue
            wpos = mm.mesh.positions[:, :3] + np.array(mm.material.pivot, np.float32)
            mm.mesh.positions[:, :3] = wpos - T[0, bi]; mm.material.pivot = (0.0, 0.0, 0.0); mm.mesh.raw_block = None   # re-encodage des sommets
    open(path_model, 'wb').write(rf.save(rmm))
    bn = 'building_' + os.path.basename(path_anim).split('_piece')[1].rsplit('.', 1)[0]
    bones = [af.AnimBone(name='building_piece' + bn.split('building_')[1], parent=-1) for _ in range(T.shape[1])]
    a5 = af.build_simple(5, 'building', FPS, bones, T, Q, duration=DUR)
    open(path_anim, 'wb').write(af.save(a5))
    return len(moving) + len(spec), st, sa

def rubble_obj(name, H, regions, seed):
    """butte de gravats : champ de hauteurs sur l'emprise, 0 au bord, jusqu'a ~3 m au centre"""
    n1 = noise2(seed, 2.0); bm = bmesh.new(); step = 1.0
    xs = [-H + step * i for i in range(int(2 * H / step) + 1)]; zs = [-5.0 + step * j for j in range(16)]
    vv = [[bm.verts.new(g2b((x, max(0.0, (1 - abs(x) / (H + 0.5)) * 3.0 * (1 - abs(z - 2.5) / 8.0) + 0.6 * n1(x, z)) - 0.3, z))) for z in zs] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1): bm.faces.new([vv[i][j], vv[i + 1][j], vv[i + 1][j + 1], vv[i][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.new('UVMap'); bm.loops.layers.uv.new('UVMap_1')
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / 4.0, lp.vert.co.y / 4.0)
    if bm.normal_update() is None: pass
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def field_obj(name, x0, x1, z0, z1, hfun, step=1.0):
    """surface de gravats y = hfun(x, z) sur [x0, x1] x [z0, z1] (repere du jeu), UV 1 rep. / 4 m"""
    bm = bmesh.new()
    xs = [x0 + step * i for i in range(int(round((x1 - x0) / step)) + 1)]; zs = [z0 + step * j for j in range(int(round((z1 - z0) / step)) + 1)]
    vv = [[bm.verts.new(g2b((x, hfun(x, z), z))) for z in zs] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1): bm.faces.new([vv[i][j], vv[i + 1][j], vv[i + 1][j + 1], vv[i][j + 1]])
    for f in bm.faces:                                   # faces vers le haut
        if b2g(tuple(f.normal))[1] < 0: f.normal_flip()
    uvl = bm.loops.layers.uv.new('UVMap'); bm.loops.layers.uv.new('UVMap_1')
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x / 4.0, lp.vert.co.y / 4.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def heap_obj(name, hp, seed, lower=0.0):
    """gravats tombes au pied du mur (etat endommage) : petits tas disperses, sommet hp['peak'] (vanilla : 0,5..2,3 m)"""
    n1 = noise2(seed + 21, 1.6); n2 = noise2(seed + 22, 0.7)
    (x0, x1, z0, z1), peak = hp['box'], hp['peak']; zc = (z0 + z1) / 2; hz = (z1 - z0) / 2; hx = (x1 - x0) / 2; xc = (x0 + x1) / 2
    def h(x, z):
        fz = max(0.0, 1 - ((z - zc) / hz) ** 2); fx = max(0.0, 1 - max(0.0, abs(x - xc) - hx + 2.0) / 2.0)
        return peak * fz * fx * (0.55 + 0.45 * n1(x, z)) + 0.25 * n2(x, z) - 0.35 - lower
    return field_obj(name, x0, x1, z0, z1, h, step=0.8)

def mound_obj(name, md, seed, lower=0.0):
    """butte de gravats de l'etat detruit, comme piece01_destruct03 d'eastern_fort_straight : bourrelet le long du mur,
    sommet ~3 m sur la ligne du mur, au-dessus du sol sur ~20 m de profondeur, bords enterres (y -3)"""
    n1 = noise2(seed + 31, 2.2); n2 = noise2(seed + 32, 0.8)
    (x0, x1), zc, hz, peak = md['x'], md['zc'], md['half'], md['peak']; pw = md.get('pow', 1.2); tx = md.get('taper', 3.0)
    def h(x, z):
        u = min(1.0, abs(z - zc) / hz); fz = math.cos(u * math.pi / 2) ** pw
        e = max(0.0, max(x0 + tx - x, x - (x1 - tx))) / tx; fx = max(0.0, 1 - e)
        return (peak + 3.0) * fz * fx * (0.85 + 0.15 * n1(x, z)) + 0.35 * n2(x, z) - 3.0 - lower
    return field_obj(name, x0, x1, zc - hz, zc + hz, h, step=1.0)

def blocks_obj(name, box, count, seed, yfun, size=(0.5, 1.4)):
    """blocs casses (texture de cassure) poses / a moitie enterres, comme les morceaux en eastern_damage_bricks du vanilla"""
    rnd = random.Random(seed); bm = bmesh.new(); x0, x1, z0, z1 = box
    for _ in range(count):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1); a = rnd.uniform(*size); b = rnd.uniform(*size) * 0.7; c = rnd.uniform(*size)
        y = yfun(x, z) - 0.3 * b; ang = rnd.uniform(0, math.pi)
        t = bmesh.ops.create_cube(bm, size=1.0)['verts']
        for v in t:
            gx, gy, gz = v.co.x * a, v.co.z * b + b / 2, v.co.y * c
            rx, rz = gx * math.cos(ang) - gz * math.sin(ang), gx * math.sin(ang) + gz * math.cos(ang)
            v.co = Vector(g2b((x + rx, y + gy, z + rz)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.new('UVMap'); bm.loops.layers.uv.new('UVMap_1')
    for f in bm.faces:
        nn = f.normal; ax = max(range(3), key=lambda k: abs(nn[k]))
        for lp in f.loops:
            cc = lp.vert.co; u, v = [cc[k] for k in range(3) if k != ax]; lp[uvl].uv = (u / 2.0, v / 2.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def walk_rubble_obj(name, box, seed, y0=15.0):
    """gravats minces (<= 12 cm) sur le chemin de ronde garde, comme les gravats vanilla jusqu'a y 15,2 : ne genent pas le passage"""
    n1 = noise2(seed + 51, 0.9); x0, x1, z0, z1 = box
    o = field_obj(name, x0, x1, z0, z1, lambda x, z: y0 - 0.05 + max(0.0, 0.17 * n1(x, z)), step=0.5)
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [f for f in bm.faces if max(b2g(tuple(v.co))[1] for v in f.verts) < y0 + 0.01]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    return o

def crust_obj(name, B, hfun):
    """gravats poses sur le haut casse de la breche (texture de gravats, comme eastern_fort_straight endommage) :
    surface 0,12 m au-dessus de la coupe, la ou la coupe est sous le chemin de ronde (pas sur le chemin garde)"""
    x0, x1, z0, z1 = B['crust']; n3 = noise2(B['seed'] + 41, 0.6)
    o = field_obj(name, x0, x1, z0, z1, lambda x, z: hfun(x, z) + 0.12 + max(0.0, 0.25 * n3(x, z)), step=0.5)
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [f for f in bm.faces if max(b2g(tuple(v.co))[1] for v in f.verts) > 14.95]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    return o

def ease(n, f0, f1, d0, d1, out=True):
    """decalage y par image : d0 avant f0, d1 apres f1, transition adoucie entre les deux"""
    r = []
    for f in range(n):
        t = min(1.0, max(0.0, (f - f0) / max(1, f1 - f0)))
        t = t if out is None else (1 - (1 - t) ** 2 if out else t * t)
        r.append(d0 + (d1 - d0) * t)
    return r

META_SRC = {'straight': V, 'gateway': '/mnt/user-data/uploads/attila modding/reference/eastern_fort_gateway_e/game_files/eastern_fort_gateway_e_'}

def write_metas(key, B, O, hits1=(), hits2=()):
    import importlib.util
    spec_ = importlib.util.spec_from_file_location('meta_dust', '/root/w/meta_dust.py'); md = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(md)
    src = META_SRC[B.get('meta_src', 'straight')]; dust = B.get('dust', {})
    names = ['piece01_destruct01.meta', 'piece01_destruct01_anim.meta'] + (['piece01_destruct02.meta', 'piece01_destruct02_anim.meta'] if B['levels'] == 3 else
                                                                          ['piece01_destruct02.meta'])
    for m in names:
        s = src + m if os.path.exists(src + m) else V + m          # le vanilla gateway n'a pas de piece01_destruct02.meta : celui du mur
        b = open(s, 'rb').read()
        heavy = 'destruct02' in m
        z = dust.get('heavy' if heavy else 'light')
        b = md.patch(b, centre=z[0] if z else None, size=z[1] if z else None, sx=dust.get('sx', 1.0))
        hits = hits1 if m == 'piece01_destruct01_anim.meta' else hits2 if m == 'piece01_destruct02_anim.meta' else ()
        if hits and B.get('retime_sounds', True): b = md.retime(b, hits)
        open(f'{O}/{key}_{m}', 'wb').write(b)

def run(key):
    global DMG_MAT
    B = BUILD[key]; bpy.ops.wm.read_factory_settings(use_empty=True)
    DMG_MAT = bpy.data.materials.new('cassure')
    O = f'{OUT}/{key}'; os.makedirs(O, exist_ok=True)
    vroot, dmg_tm, rub_tm = load_vanilla_props()
    troot, objs = import_intact(B['src'])
    bois = BOIS(key, objs, B) if BOIS else None            # 05/12 : animation propre au bois (bois_anim.py) ; le bois sort alors de la chaine de la pierre
    if bois: objs = bois.objs
    tms = {o.name: o for o in objs}
    H = B['half']; rep = {}
    cd = cutter('coupe_endommage', H, height_damaged(B), zmin=B.get('zmin_cut', -9.0))
    # etat endommage : intact - coupe
    dmg_parts, deb1 = [], []
    for o in objs:
        r = boolean(o, cd, 'DIFFERENCE'); d = split_damage(r)
        dmg_parts.append((r, o));  dmg_parts += [(d, dmg_tm)] if d else []
        print('endommage', o.name, 'faces pierre', len(r.data.polygons), 'cassure', len(d.data.polygons) if d else 0)
        e = boolean(o, cd, 'INTERSECT'); deb1.append((e, o))
    n_img = int(DUR * FPS) + 1
    heap = None
    if B.get('heap'):                                     # gravats tombes au pied : dans l'etat endommage (pas dans la chute, comme le vanilla)
        heap = heap_obj('tas_pied', B['heap'], B['seed'])
    hblk = walkr = None
    if B.get('heap'):                                     # morceaux casses au pied (texture de cassure, comme le vanilla)
        hb_ = B['heap']['box']; hblk = blocks_obj('blocs_pied', hb_, B.get('heap_blocks', 14), B['seed'] + 61, lambda x, z: 0.0)
    if B.get('crust'):                                    # gravats sur le haut casse : font partie de l'etat endommage
        dmg_parts.append((crust_obj('gravats_breche', B, height_damaged(B)), rub_tm))
    if B.get('walk_rubble'):
        walkr = walk_rubble_obj('gravats_chemin', B['walk_rubble'], B['seed'])
    extra = ([(heap, rub_tm)] if heap else []) + ([(hblk, dmg_tm)] if hblk else []) + ([(walkr, rub_tm)] if walkr else [])
    ch1 = chunks_of(deb1, H, size=B.get('chunk1', 3.0))
    print('debris', [(e.name, len(e.data.polygons)) for e, _ in deb1], 'blocs', len(ch1))
    # decision de l'auteur (05/12) : le tas de gravats du pied ne doit plus apparaitre d'un coup au changement d'etat, il MONTE du sol pendant la chute
    # (meme procede que la butte de la seconde chute vanilla). Il part sous le sol et arrive a sa place de l'etat endommage a l'image 115, quand les blocs sont poses.
    sp1 = []
    if heap is not None and B.get('settle1') is not None:
        hp = [(heap, rub_tm)] + ([(hblk, dmg_tm)] if hblk else []); dz = max(v.co.z for o_, _ in hp for v in o_.data.vertices) + 0.1
        def monte(hits, n=n_img, dz=dz):
            # relecture animateur du 05/12 : parti a l'image 20, le tas sortait du sol avant qu'un bloc y soit tombe (arches : images 54 a 62).
            # Il reste juste sous le sol jusqu'au premier impact au sol, puis monte jusqu'au dernier, avec un ralenti final.
            sol = [h for h in hits if h[2] < 5.0] or list(hits); f0 = int(sol[0][0] * FPS) + 1 if sol else 40; f1 = max(f0 + 30, int(sol[-1][0] * FPS) + 4 if sol else 115)
            out = []
            for f in range(n):
                u = min(1.0, max(0.0, (f - f0) / float(f1 - f0))); out.append(-dz * (1.0 - u) ** 2)
            return out
        sp1 = [(hp, monte)]
    n1, _, _ = export_anim_model(f'{O}/{key}_piece01_destruct01_anim.rigid_model_v2', f'{O}/{key}_piece01_destruct01_anim.anim', ch1, troot, dmg_tm,
                                 [(p, t) for p, t in dmg_parts] + ([(walkr, rub_tm)] if walkr else []) + (bois.reste if bois else []), B['seed'], customs=(bois.cust1 if bois else ()), sink=B.get('sink1', True), push=B.get('push1', (0.5, 2.5)), vx_max=B.get('vx1', 0.8),
                                 topple=B.get('topple1', 0.0), outward=B.get('outward1', False), back_rest=B.get('back_rest'), settle=B.get('settle1'), specials=sp1)
    hits1 = export_anim_model.hits; fallen = list(export_anim_model.fallen) + list(export_anim_model.fallen_customs); print('blocs mal poses', getattr(export_anim_model, 'mal_poses', None))
    export_static(f'{O}/{key}_piece01_destruct02.rigid_model_v2', dmg_parts + extra + fallen + (bois.reste if bois else []), troot, 'piece01_destruct02')      # blocs tombes dans leur pose finale : pas de saut au changement d'etat
    rep['endommage'] = {'blocs_qui_tombent': n1, 'tas_au_pied': bool(heap)}
    if B['levels'] == 3:
        cx = cutter('coupe_detruit', H, height_destroyed(B), zmin=B.get('zmin_cut', -9.0))
        des_parts, deb2 = [], []
        for r, t in [(p, t) for p, t in dmg_parts if t is not dmg_tm]:
            a = boolean(r, cx, 'DIFFERENCE'); d = split_damage(a); des_parts.append((a, t)); des_parts += [(d, dmg_tm)] if d else []
            e = boolean(r, cx, 'INTERSECT'); deb2.append((e, t))
        blk = blk_low = None
        if B.get('mound'):
            rb = mound_obj('butte', B['mound'], B['seed']); rb_low = mound_obj('butte_basse', B['mound'], B['seed'], lower=3.5)
            md_ = B['mound']; mbox = (md_['x'][0] + 2, md_['x'][1] - 2, md_['zc'] - 0.85 * md_['half'], md_['zc'] + 0.85 * md_['half'])
            MD = dict(md_); nseed = B['seed']
            def ytop(x, z, lower=0.0):
                n1 = noise2(nseed + 31, 2.2); n2 = noise2(nseed + 32, 0.8); (x0, x1), zc, hz, peak = MD['x'], MD['zc'], MD['half'], MD['peak']
                pw = MD.get('pow', 1.2); tx = MD.get('taper', 3.0); u = min(1.0, abs(z - zc) / hz); fz = math.cos(u * math.pi / 2) ** pw
                e = max(0.0, max(x0 + tx - x, x - (x1 - tx))) / tx; fx = max(0.0, 1 - e)
                return (peak + 3.0) * fz * fx * (0.85 + 0.15 * n1(x, z)) + 0.35 * n2(x, z) - 3.0 - lower
            blk = blocks_obj('blocs_butte', mbox, B.get('mound_blocks', 30), B['seed'] + 71, ytop)
            blk_low = blocks_obj('blocs_butte_bas', mbox, B.get('mound_blocks', 30), B['seed'] + 71, lambda x, z: ytop(x, z, 3.5))
        else:
            rb = rubble_obj('gravats', H, B['regions'], B['seed']); rb_low = None
        export_static(f'{O}/{key}_piece01_destruct03.rigid_model_v2', des_parts + [(rb, rub_tm)] + ([(blk, dmg_tm)] if blk else []), troot, 'piece01_destruct03')
        ch2 = chunks_of(deb2, H, size=B.get('chunk2', 3.0))
        if rb_low is not None:
            # comme piece01_destruct02_anim vanilla (lu) : butte qui monte du sol a vitesse constante (y -4,5 -> -1, images 0 -> 74) ;
            # base (restes bas + gravats du pied) qui s'enfonce de 9,17 m entre les images 39 et 60 ; blocs du haut : sort vanilla
            sp2 = [([(rb_low, rub_tm)] + ([(blk_low, dmg_tm)] if blk_low else []), ease(n_img, 0, 74, 0.0, 3.5, out=None)),
                   (des_parts + ([(heap, rub_tm)] if heap else []) + ([(hblk, dmg_tm)] if hblk else []) + ([(walkr, rub_tm)] if walkr else []) + fallen,
                    ease(n_img, 38, 55, 0.0, -9.17, out=True))]          # vanilla : -0,2 a l'image 39, -7,1 a 50, -9,17 a 60
            stat2 = []
        else:
            sp2 = []; stat2 = des_parts + [(rb, rub_tm)]
        n2, _, _ = export_anim_model(f'{O}/{key}_piece01_destruct02_anim.rigid_model_v2', f'{O}/{key}_piece01_destruct02_anim.anim', ch2, troot, dmg_tm,
                                     stat2, B['seed'] + 1, specials=sp2, collapse=True, topple=B.get('topple2', 0.0), customs=(bois.cust2 if bois else ()))
        hits2 = export_anim_model.hits
        rep['detruit'] = {'blocs_qui_tombent': n2, 'butte_qui_monte': rb_low is not None}
    else:
        hits2 = []
    write_metas(key, B, O, hits1, hits2)
    print(key, rep)
    return rep

if __name__ == '__main__':
    keys = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(BUILD)
    allrep = {k: run(k) for k in keys}
    json.dump(allrep, open(f'{OUT}/rapport_destruction.json', 'w'), indent=1)

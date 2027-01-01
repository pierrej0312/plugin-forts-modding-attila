"""18 Dec (author: no UV/texture bug when the camera moves away; LOD 2 shows at 200 m on large buildings).
Final pass on a finished .rigid_model_v2, LOD 0 untouched:
  1. every LOD 1-4 mesh is compared with the LOD 0 mesh of the same material (same texture set + alpha mode):
     stretched stone or floor texture (UV anisotropy > 2), wrong texel density (outside 0.5x-2x of LOD 0 median),
     stretched dirt-mask UV, faces pulled below the LOD 0 bottom, open border longer than LOD 0 (cracks).
     A mesh that is worse than LOD 0 is replaced by its version in the LOD before (LOD 1 and 2: the LOD 0 mesh).
  2. an opaque mesh missing at LOD 3/4 (small floor caps) is put back from LOD 2; models under 300 triangles keep LOD 2 at LOD 3/4.
  3. shading: each LOD 1-4 corner takes the LOD 0 normal at the same place (LOD 0 face found as in repro_uv),
     and a face facing the other way from its LOD 0 face is turned back. The weld of LOD 1/2 had smoothed the hard edges (dark gradients).
   Corner-chain overlays (alpha TRANSPARENT) are kept at LOD 3/4 too (18 Dec evening).
usage: blender python fixlod_rmv2.py -- <in> <out> [<in> <out> ...]"""
import sys, os, json, math
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform as bt
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
def copy_pg(src, dst):
    for p in src.bl_rna.properties:
        if p.identifier == 'rna_type' or p.is_readonly and p.type not in ('COLLECTION', 'POINTER'): continue
        try:
            v = getattr(src, p.identifier)
            if p.type == 'COLLECTION':
                d = getattr(dst, p.identifier); d.clear()
                for it in v: copy_pg(it, d.add())
            elif p.type == 'POINTER': copy_pg(v, getattr(dst, p.identifier))
            else: setattr(dst, p.identifier, v)
        except Exception: pass
def sig(o): return (tuple(sorted(t.path for t in o.rmv2.textures if t.path)), getattr(o.rmv2, 'alpha_mode', 'OPAQUE'))
def tex_size(o):
    t = [x.path for x in o.rmv2.textures if x.path]
    if any('stones' in x or 'stonewall' in x for x in t): return (2048, 4096)
    if any('wood' in x.lower() or 'bois' in x.lower() for x in t): return (1024, 1024)
    if any('rubble' in x for x in t): return (2048, 2048)
    return (2048, 1024)
def jac(P, U):
    e1 = P[1] - P[0]; e2 = P[2] - P[0]; n = e1.cross(e2); A = n.length / 2
    if A < 1e-5: return None
    x = e1.normalized(); y = n.normalized().cross(x)
    a = (e1.dot(x), e1.dot(y)); b = (e2.dot(x), e2.dot(y)); du1 = U[1] - U[0]; du2 = U[2] - U[0]
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-9: return None
    i00, i01, i10, i11 = b[1] / det, -b[0] / det, -a[1] / det, a[0] / det
    J = [[du1.x * i00 + du2.x * i10, du1.x * i01 + du2.x * i11], [du1.y * i00 + du2.y * i10, du1.y * i01 + du2.y * i11]]
    s = J[0][0] ** 2 + J[0][1] ** 2 + J[1][0] ** 2 + J[1][1] ** 2; d = abs(J[0][0] * J[1][1] - J[0][1] * J[1][0]); r = math.sqrt(max(s * s - 4 * d * d, 0))
    return A, math.sqrt((s + r) / 2), math.sqrt(max((s - r) / 2, 0))
def mesure(me, sz, med=None):
    """aire, aire etiree uv1, aire hors densite, aire etiree uv2, zmin, bord ouvert (m), mediane densite"""
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); L = list(bm.loops.layers.uv)
    A = st = de = st2 = 0.0; dens = []; zmin = min((v.co.z for v in bm.verts), default=0.0)
    for f in bm.faces:
        P = [v.co for v in f.verts]
        r = jac(P, [Vector((l[L[0]].uv.x * sz[0], l[L[0]].uv.y * sz[1])) for l in f.loops]) if L else None
        if not r: continue
        a, s1, s2 = r; A += a
        if s2 < 1e-9 or s1 / s2 > 2: st += a
        if s2 > 1e-9:
            d = math.sqrt(s1 * s2); dens.append((a, d))
            if med and (d < 0.5 * med or d > 2 * med): de += a
        if len(L) > 1:
            r2 = jac(P, [Vector((l[L[1]].uv.x * 1024, l[L[1]].uv.y * 1024)) for l in f.loops])
            if r2 and (r2[2] < 1e-9 or r2[1] / r2[2] > 2): st2 += a
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bord = sum(e.calc_length() for e in bm.edges if len(e.link_faces) == 1); bm.free()
    if med is None and dens:
        dens.sort(key=lambda x: x[1]); tot = sum(a for a, _ in dens); acc = 0
        for a, d in dens:
            acc += a
            if acc >= tot / 2: med = d; break
    return dict(A=A, st=st, de=de, st2=st2, zmin=zmin, bord=bord, med=med or 0)
def pire(m, m0, li):
    """raison si le maillage m est moins bon que m0 (meme materiau, LOD 0). LOD 1/2 (100-400 m) : 1 % ; LOD 3/4 (400 m et plus) : 3 %"""
    A = max(m['A'], 1e-6); r = []; tol = 0.01 if li <= 2 else 0.03; tol2 = 0.02          # masque : 2 % a tous les LODs (e1 et citadelle_straight cassee restaient a 2,5-3,3 %)
    if m['st'] - m0['st'] * A / max(m0['A'], 1e-6) > max(0.5, tol * A): r.append('etire')
    if m['de'] - m0['de'] * A / max(m0['A'], 1e-6) > max(0.5, tol * A): r.append('densite')
    if m['st2'] - m0['st2'] * A / max(m0['A'], 1e-6) > max(0.5, tol2 * A): r.append('etire_masque')
    if m['zmin'] < m0['zmin'] - 0.5: r.append('tire_vers_le_bas')
    if m['bord'] - m0['bord'] > 2.0: r.append('fissures')
    return r
def joint(meshes):
    if len(meshes) == 1: return meshes[0]
    tmp = bpy.data.meshes.new('j'); b = bmesh.new()
    for q in meshes: b.from_mesh(q)
    b.to_mesh(tmp); b.free(); return tmp
def normales(me, ref):
    """corner normals of me taken from ref (LOD 0) at the same place; faces turned back to face like their LOD 0 face"""
    ref.calc_loop_triangles(); cn = [Vector(n.vector) for n in ref.corner_normals]
    vs = [v.co.copy() for v in ref.vertices]; lt = list(ref.loop_triangles)
    tree = BVHTree.FromPolygons(vs, [t.vertices[:] for t in lt])
    def trouve(c, n):
        best = None
        for (co, nn, i, d) in (tree.find_nearest_range(c, 0.3) or [tree.find_nearest(c)]):
            if i is None: continue
            sc = d - 0.5 * nn.dot(n)
            if best is None or sc < best[0]: best = (sc, i, nn)
        return best
    bm = bmesh.new(); bm.from_mesh(me); flip = []; cache = {}
    for f in bm.faces:
        b = trouve(f.calc_center_median(), f.normal); cache[f.index] = b
        if b and b[2].dot(f.normal) < -0.5: flip.append(f)
    fl = {f.index for f in flip}
    if flip: bmesh.ops.reverse_faces(bm, faces=flip)
    bm.to_mesh(me); bm.free()
    out = []
    for p in me.polygons:
        n = p.normal; b = cache.get(p.index)
        if b and p.index in fl: b = (b[0], b[1], b[2])
        for li in p.loop_indices:
            v = Vector(me.vertices[me.loops[li].vertex_index].co)
            if not b: out.append(n.copy()); continue
            t = lt[b[1]]; T = [vs[k] for k in t.vertices]; g = b[2]
            q = v - g * (v - T[0]).dot(g)
            N = [cn[k] for k in t.loops]
            w = bt(q, T[0], T[1], T[2], N[0], N[1], N[2])
            if w.length < 1e-6 or w.normalized().dot(n) < 0.3: out.append(n.copy())
            else: out.append(w.normalized())
    me.normals_split_custom_set(out)
    return len(flip)
def decime_plan(o, ang=10.0, petits=0.0005):
    """LOD 3 sans deplacer un seul sommet (comme decime_uv de lods_rmv2, li=3) : faces d'un meme plan fusionnees dans un ilot UV, petits morceaux detaches retires"""
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    tot = sum(f.calc_area() for f in bm.faces) or 1.0; vus = set(); kill = []
    for f0 in bm.faces:
        if f0 in vus: continue
        isl = {f0}; pile = [f0]
        while pile:
            f = pile.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g not in isl: isl.add(g); pile.append(g)
        vus |= isl
        if sum(f.calc_area() for f in isl) / tot < petits: kill += list(isl)
    if kill and len(kill) < len(bm.faces): bmesh.ops.delete(bm, geom=kill, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data); bm.free()
    m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(ang); m.delimit = {'UV', 'MATERIAL', 'NORMAL'}
    t = c.modifiers.new('t', 'TRIANGULATE'); t.quad_method = 'BEAUTY'; t.ngon_method = 'BEAUTY'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c)
    return me if len(me.polygons) <= len(o.data.polygons) else o.data.copy()
def ecart(meshes, ref):
    """part de la surface a plus de 30 cm de la surface du LOD 0 (pointes, creux de l'effondrement d'aretes)"""
    vs = [v.co.copy() for v in ref.vertices]; ref.calc_loop_triangles(); t = BVHTree.FromPolygons(vs, [x.vertices[:] for x in ref.loop_triangles])
    far = A = 0.0
    for me in meshes:
        me.calc_loop_triangles()
        for lt in me.loop_triangles:
            c = sum((me.vertices[i].co for i in lt.vertices), Vector()) / 3; A += lt.area
            if t.find_nearest(c)[3] > 0.3: far += lt.area
    return far / max(A, 1e-6)
rep = {}
for src, dst in zip(args[0::2], args[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, _ = import_rmv2.import_file(bpy.context, src, O)
    ls = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)
    if len(ls) < 2:
        rep[os.path.basename(dst)] = 'un seul LOD, inchange'; print('FIX', os.path.basename(dst), '"un seul LOD"'); continue
    lv = [[(o.data, o) for o in l.objects if o.type == 'MESH'] for l in ls]
    s0 = {}
    for me, o in lv[0]: s0.setdefault(sig(o), []).append((me, o))
    ref = {k: joint([m for m, _ in v]) for k, v in s0.items()}
    M0 = {k: mesure(ref[k], tex_size(v[0][1])) for k, v in s0.items()}
    t0 = sum(len(me.polygons) for me, _ in lv[0]); log = []
    if t0 < 300 and len(lv) > 3:
        for li in range(3, len(lv)): lv[li] = [(m.copy(), o) for m, o in lv[2]]
        log.append('LOD3/4=LOD2 (petit modele %d faces)' % t0)
    if len(lv) > 3 and t0 >= 300:          # LOD 3 / 4 : effondrement d'aretes abime (pointes sur les merlons, fenetres crevees) -> fusion de plans sans deplacement
        opq0 = [(m, o) for m, o in lv[0] if o.rmv2.alpha_mode == 'OPAQUE']
        ref_all = joint([m for m, _ in opq0])
        e3 = ecart([m for m, o in lv[3] if o.rmv2.alpha_mode == 'OPAQUE'], ref_all)
        if e3 > 0.01:          # 2 % laissait m12, m6b et m10b casse a 1,3-1,9 %
            l3 = [(decime_plan(o), o) for m, o in opq0]
            log.append('LOD3/4 : %.1f%% de la surface a plus de 30 cm du LOD0 -> fusion de plans (%d -> %d faces)' % (100 * e3, sum(len(m.polygons) for m, _ in lv[3]), sum(len(m.polygons) for m, _ in l3)))
            lv[3] = l3
            for li in range(4, len(lv)): lv[li] = [(m.copy(), o) for m, o in l3]
    for li in range(1, len(lv)):
        prev = {}
        for m, o in lv[li - 1]: prev.setdefault(sig(o), []).append((m, o))
        cur = {}
        for me, o in lv[li]: cur.setdefault(sig(o), []).append((me, o))
        new = []; vus = set(cur)
        for k, grp in cur.items():          # one decision per material: the meshes of one material are measured together and replaced together (once)
            if k in M0 and k in prev:
                m = mesure(joint([me for me, _ in grp]), tex_size(grp[0][1]), M0[k]['med']); r = pire(m, M0[k], li)
                if r:
                    log.append('L%d %s : %s -> LOD%d' % (li, '+'.join(os.path.basename(x).replace('_diffuse.dds', '') for x in k[0] if 'diffuse' in x) or '?', '+'.join(r), li - 1))
                    new += [(pm.copy(), po) for pm, po in prev[k]]; continue
            new += grp
        if li >= 3:
            for k, v in prev.items():
                if k not in vus:          # 18 Dec soir (auteur) : les chaines d'angle en calque restent aussi aux LOD 3 et 4
                    log.append('L%d %s : manquant -> remis depuis LOD%d' % (li, [os.path.basename(x) for x in k[0] if 'diffuse' in x], li - 1)); new += [(pm.copy(), po) for pm, po in v]
        lv[li] = new
    nflip = 0
    for li in range(1, len(lv)):
        for me, o in lv[li]:
            k = sig(o)
            if k in ref: nflip += normales(me, ref[k])
    new = bpy.data.collections.new(root.name + '_x'); bpy.context.scene.collection.children.link(new); copy_pg(root.rmv2, new.rmv2); new.rmv2.is_rmv2_root = True
    for li, parts in enumerate(lv):
        lc = bpy.data.collections.new(f'{new.name}_lod{li + 1:02d}'); new.children.link(lc); copy_pg(ls[li].rmv2, lc.rmv2)
        for k, (me, o) in enumerate(parts):
            c = bpy.data.objects.new(f'l{li}_{k}', me); lc.objects.link(c); copy_pg(o.rmv2, c.rmv2)
    for l in ls:
        for o in list(l.objects): bpy.data.objects.remove(o)
    bpy.context.scene.collection.children.unlink(root) if root.name in bpy.context.scene.collection.children else None
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[new.name]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in new.all_objects: o.select_set(True)
    new.name = os.path.basename(dst)[:-15]
    st, warn = export_rmv2.export_file(bpy.context, dst, {'source': 'AUTO', 'version': '6', 'skeleton_name': '', 'apply_modifiers': True, 'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    rep[os.path.basename(dst)] = dict(remplacements=log, faces_retournees=nflip)
    print('FIX', os.path.basename(dst), json.dumps(rep[os.path.basename(dst)]), flush=True)
os._exit(0)

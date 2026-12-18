"""LOD d'un modele statique .rigid_model_v2 (regle de l'auteur du 05/12/2026) :
   LOD 0 = modele nettoye ; LOD 1 et 2 gardes PLUS RICHES que le vanilla (85 % et 55 % des triangles ; vanilla 71 % et 34 %) parce que le jeu
   montre un modele leger trop tot ; LOD 3 et 4 aux chiffres du vanilla (9 % et 1,2 % ; mesure sur eastern_fort_straight : 4 173 / 2 949 / 1 430 / 372 / 47).
   Nettoyage du LOD 0 : triangles d'aire nulle et faces en double retires (relecture geometrie du lot v6b).
   usage : python lods_rmv2.py -- <entree.rigid_model_v2> <sortie.rigid_model_v2> [...]   (paires ; entree = sortie accepte)"""
import sys, os, json, math
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2'); sys.path.insert(0, '/root/w')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
_R3 = os.environ.get('RATIO3', '0.25'); _R3 = '0.25' if _R3 == 'auto' else _R3          # 18 Dec: RATIO3=auto = keep the LOD 3 triangle count of the input file (set per file below)
DIST = [100.0, 200.0, 400.0, 500.0, 1000.0]; RATIO = [1.0, 0.85, 0.55, float(_R3), float(_R3)]      # LOD 3 at 25 % (5 Dec): at 9 % the Damascus gate opened (13.8 m2), at 15 % the towers showed 0.7 % of faces from behind, at 25 % 0.02 %. Vanilla towers: 12 to 18 %. LOD 4 = LOD 3.
if os.environ.get('RATIOS'): RATIO = [float(x) for x in os.environ['RATIOS'].split(',')]      # 6 Dec: all five ratios, for very small models (citadel wall m1: 225 triangles, no reduction)
ANGLE3 = float(os.environ.get('ANGLE3', '12')); ANGLE4 = float(os.environ.get('ANGLE4', '30'))      # planar merge limits of LOD 3 and LOD 4 (degrees)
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
def tris(me): return sum(len(p.vertices) - 2 for p in me.polygons)
def aire(me): return sum(p.area for p in me.polygons)
def nettoie(me):
    bm = bmesh.new(); bm.from_mesh(me); n0 = len(bm.faces)
    nul = [f for f in bm.faces if f.calc_area() < 1e-7]
    if nul: bmesh.ops.delete(bm, geom=nul, context='FACES')
    vus = {}; dbl = []
    for f in bm.faces:
        n = f.normal; k = (tuple(sorted((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in f.verts)), round(n.x, 1), round(n.y, 1), round(n.z, 1))
        if k in vus: dbl.append(f)
        else: vus[k] = f
    if dbl: bmesh.ops.delete(bm, geom=dbl, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free(); return len(nul), len(dbl)
PLAN = {1: (0.0, 2.0, True), 2: (0.0002, 6.0, True), 3: (0.004, 12.0, True), 4: (0.03, 30.0, False)}      # LOD: (smallest island kept, share of the mesh area; planar angle; keep UV islands)
def decime(o, li):
    """5 Dec (geometry review, blocking): edge collapse crumpled the low LODs (holes up to 42 m2 at LOD 3 and 4, 1 m2 already at LOD 2).
    Every LOD is now made without moving a vertex: vertices welded by position, small detached pieces dropped (merlons, consoles, decor),
    faces of the same plane merged. No hole, no flipped face; the count stops where the shape stops being flat."""
    import math as _m
    petits, ang, uvk = PLAN[li]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if petits > 0:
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
    m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = _m.radians(ang); m.delimit = {'UV'} if uvk else {'MATERIAL'}
    t = c.modifiers.new('t', 'TRIANGULATE'); t.quad_method = 'BEAUTY'; t.ngon_method = 'BEAUTY'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c); return me
PLAN_UV = {1: (0.0, float(os.environ.get('LODA1', '1'))), 2: (float(os.environ.get('LODP2', '0.0002')), float(os.environ.get('LODA2', '4'))), 3: (float(os.environ.get('LODP3', '0.0005')), float(os.environ.get('LODA3', '10')))}
def decime_uv(o, li):
    """18 Dec: planar merge inside UV islands only; no vertex moves (see niveaux)."""
    import math as _m
    petits, ang = PLAN_UV[li]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if petits > 0:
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
    m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = _m.radians(ang); m.delimit = {'UV', 'MATERIAL', 'NORMAL'}
    t = c.modifiers.new('t', 'TRIANGULATE'); t.quad_method = 'BEAUTY'; t.ngon_method = 'BEAUTY'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c); return me
def joint(objs, ratio, petits):
    """5 Dec (geometry review, blocking): edge collapse mesh by mesh tore the open borders between meshes (stone / walkway / break faces)
    and crumpled the low LODs. The opaque meshes of a model are now reduced TOGETHER: joined, welded by position (one closed skin), small
    detached pieces dropped at the far LODs, collapsed once, then split back per source mesh. Shared borders move together: no gap."""
    bm = bmesh.new(); n0 = 0
    for k, o in enumerate(objs):
        bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = k
        n0 = len(bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if petits > 0:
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
    left = sum(len(f.verts) - 2 for f in bm.faces) or 1
    me = bpy.data.meshes.new('joint'); bm.to_mesh(me); bm.free()
    for k in range(len(objs)): me.materials.append(bpy.data.materials.new('src%03d' % k))
    c = bpy.data.objects.new('joint', me); bpy.context.scene.collection.objects.link(c)
    m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = max(0.0, min(1.0, ratio)); m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c); out = []
    for k, o in enumerate(objs):
        b = bmesh.new(); b.from_mesh(ev); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != k], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        for f in b.faces: f.material_index = 0
        if len(b.faces):
            mk = bpy.data.meshes.new(o.data.name + '_lod'); b.to_mesh(mk)
            for mt in o.data.materials: mk.materials.append(mt)
            out.append((mk, o))
        b.free()
    return out, left
PETITS = [0.0, 0.0, 0.0, 0.004, 0.03]; MINI = [0, 0, 0, 160, 110]      # floor of the triangle target per model at LOD 3 and 4 (vanilla straight wall: 201 and 60)
def niveaux(objs):
    """[[(maillage, objet source)] par LOD]"""
    t0 = sum(tris(o.data) for o in objs); out = [[(o.data.copy(), o) for o in objs]]
    def calque(o): return getattr(o.rmv2, 'alpha_mode', 'OPAQUE') != 'OPAQUE' and any(k in (t.path or '') for t in o.rmv2.textures for k in ('calques', 'corners'))
    # 5 Dec (v9 review, N1): only the corner-chain overlays are 'alpha overlays'. The break faces also carry an alpha material; treated as overlays they were dropped at LOD 3 and 4
    # and every damaged wall and bridging column became an open shell. They are closing geometry and go in the joint collapse with the stone.
    alpha = [o for o in objs if calque(o)]; opq = [o for o in objs if o not in alpha]; to = sum(tris(o.data) for o in opq) or 1
    def bois(o): return any('BOIS' in (t.path or '') or 'bois' in (t.path or '') for t in o.rmv2.textures)
    if os.environ.get('LODMODE', 'repro') == 'uv':          # 18 Dec (author: LOD textures stretched from LOD 1, 7 to 87 % of the stone on the citadel): no vertex is moved any more.
        # Each LOD = faces of the same plane merged inside one UV island (delimit UV + material), vertices welded by position, small detached pieces dropped at LOD 3.
        # The UV of every kept vertex is its LOD 0 UV, so the texture cannot stretch. The old joint COLLAPSE path stays under LODMODE=collapse.
        for li in (1, 2, 3, 4):
            if li == 4: out.append([(m_.copy(), o_) for m_, o_ in out[3]]); continue
            lv = []
            for o in opq:
                me = decime_uv(o, li); lv.append((me if tris(me) <= tris(o.data) else o.data.copy(), o))
            if li <= 2: lv += [(o.data.copy(), o) for o in alpha]
            if sum(tris(m_) for m_, _ in lv) > sum(tris(m_) for m_, _ in out[-1]): lv = [(m_.copy(), o_) for m_, o_ in out[-1]]
            out.append(lv)
        return out
    for li in (1, 2, 3, 4):
        if li == 4:          # 5 Dec: LOD 4 = LOD 3. Every lighter LOD 4 tried reopened holes (Damascus 7.9 m2 at 10 %, roofs seen from behind); a lighter one needs a model built for it
            out.append([(m_.copy(), o_) for m_, o_ in out[3]]); continue
        lv = []; wood = [o for o in opq if bois(o)] if li == 3 else []; rest = [o for o in opq if o not in wood]
        if rest:
            tr = sum(tris(o.data) for o in rest) or 1
            cible = max(RATIO[li] * tr, min(tr, MINI[li])); lv, left = joint(rest, 1.0, PETITS[li]); lv, _ = joint(rest, min(1.0, cible / left), PETITS[li])
        for o in wood:       # timber (open plank sheets, thin members) is never collapsed at LOD 3: it crumpled (roof seen from behind on 3 % of the rays). Same planes merged only.
            c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
            bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(c.data); bm.free()
            m = c.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = 0.26; m.delimit = {'UV'}; t = c.modifiers.new('t', 'TRIANGULATE')
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); bpy.data.objects.remove(c); lv.append((me if tris(me) <= tris(o.data) else o.data.copy(), o))
        if li <= 2: lv += [(o.data.copy(), o) for o in alpha]          # alpha overlays (corner chains) are never reduced; kept at LOD 0 to 2, dropped after
        if sum(tris(m_) for m_, _ in lv) > sum(tris(m_) for m_, _ in out[-1]): lv = [(m_.copy(), o_) for m_, o_ in out[-1]]      # never heavier than the LOD before
        out.append(lv)
    if os.environ.get('LODMODE', 'repro') == 'repro':          # 18 Dec: UV of every reduced face re-projected from its LOD 0 face (see repro_uv)
        # LOD 1 and 2: faces of the same plane merged inside UV islands only (exact texture, author: 'LOD plus doux'); LOD 3 = the collapse, UV re-projected; LOD 4 = LOD 3.
        for m_, o_ in out[3]:
            if m_ is not o_.data: repro_uv(m_, o_.data)
        for li in (1, 2):
            lv = [(decime_uv(o, li), o) for o in opq] + [(o.data.copy(), o) for o in alpha]
            out[li] = [(m_ if tris(m_) <= tris(o_.data) else o_.data.copy(), o_) for m_, o_ in lv]
        out[4] = [(m_.copy(), o_) for m_, o_ in out[3]]
    return out
def repro_uv(me, src):
    """18 Dec (author: textures stretched from LOD 1). The edge collapse moves vertices and leaves each corner with the UV of another face.
    Each face of the reduced mesh now takes the affine UV map of the LOD 0 face it lies on: the nearest LOD 0 triangle whose normal agrees
    (searched among the triangles within 1.5 m of its centre), extended to its three corners. Texel density and direction are those of LOD 0
    on every face; only the joints between faces may show a seam, as on any atlas model."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform as bt
    sb = bmesh.new(); sb.from_mesh(src); bmesh.ops.triangulate(sb, faces=sb.faces); sb.faces.ensure_lookup_table()
    lay = [l.name for l in src.uv_layers]; sl = [sb.loops.layers.uv[n] for n in lay]
    tree = BVHTree.FromBMesh(sb)
    bm = bmesh.new(); bm.from_mesh(me); dl = [bm.loops.layers.uv.get(n) or bm.loops.layers.uv.new(n) for n in lay]
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal; best = None
        for (co, nn, i, d) in tree.find_nearest_range(c, 1.5) or [tree.find_nearest(c)]:
            if i is None: continue
            g = sb.faces[i]; sc = d - 0.5 * g.normal.dot(n)
            if best is None or sc < best[0]: best = (sc, g)
        if best is None: continue
        g = best[1]; t = [l.vert.co for l in g.loops]
        for k in range(len(lay)):
            u = [Vector((l[sl[k]].uv.x, l[sl[k]].uv.y, 0.0)) for l in g.loops]
            for l in f.loops:
                p = l.vert.co - g.normal * (l.vert.co - t[0]).dot(g.normal); r = bt(p, t[0], t[1], t[2], u[0], u[1], u[2]); l[dl[k]].uv = (r.x, r.y)
    # vertices welded by the collapse are shared across hard edges: their averaged normals darkened whole triangles. Edges sharper than 30 degrees are split again.
    hard = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(30)]
    if hard: bmesh.ops.split_edges(bm, edges=hard)
    bm.to_mesh(me); bm.free(); sb.free()
from mathutils import Vector
from mathutils.geometry import barycentric_transform
def _pierre(objs): return [o for o in objs if any('stonewall' in (t.path or '') for t in o.rmv2.textures)]
def _ilots(bm):
    par = {}
    def tr(k):
        while par.setdefault(k, k) != k: par[k] = par[par[k]]; k = par[k]
        return k
    ky = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))
    for f in bm.faces:
        ks = [tr(ky(v)) for v in f.verts]
        for q in ks[1:]: par[tr(q)] = tr(ks[0])
    g = {}
    for f in bm.faces: g.setdefault(tr(ky(f.verts[0])), []).append(f)
    return list(g.values())
def corniche(objs, nom):
    """05/12 (decision de l'auteur) : la corniche (bande de 20 m sous le chemin de ronde, cote exterieur) n'existait que dans la piece principale intacte ;
    a l'etat endommage elle disparaissait aussi devant les bouts encore debout. Elle est raccourcie a |x| <= 8 dans piece01 intact et ses deux
    bouts de 2 m passent dans piece02 / piece03 intacts, fermes par un bouchon a chaque extremite. Les bouts casses n'en ont pas."""
    cle = nom.split('_piece0')[0]; fic = f'/tmp/corniche_{cle}.json'
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kit2_cfg as _CF; HLc = _CF.HALF.get(cle, 10.0); EC = HLc - 2.0      # 6 Dec: half length of the wall (citadel walls are longer than 20 m)
    LW = any(v['key'] == cle and v.get('cit_L') for v in _CF.ALL.values())      # L-shaped wall: Blender +X is the corner, the band stays whole there; only piece03 takes its 2 m
    if '_piece01_destruct01' in nom:
        segs = {'piece02': [], 'piece03': []}; n = 0
        for o in _pierre(objs):
            bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv['UVMap']; uv1 = bm.loops.layers.uv.get('UVMap_1')
            for isl in _ilots(bm):
                vs = {v for f in isl for v in f.verts}; X = [v.co.x for v in vs]; Y = [v.co.y for v in vs]; Z = [v.co.z for v in vs]
                if not (min(X) < -HLc + 0.1 and max(X) > HLc - 0.1 and max(Z) - min(Z) <= 0.4 and max(Y) - min(Y) <= 0.3 and min(Y) > 0.0 and min(Z) > 12.0 and len(isl) <= 16): continue
                n += 1
                for pc, sg in ((('piece03', -1.0),) if LW else (('piece02', 1.0), ('piece03', -1.0))):          # piece02 : x jeu -10..-8 = X Blender 8..10
                    for f in isl:
                        tri = [l.vert.co.copy() for l in f.loops][:3]; pts = []
                        for l in f.loops:
                            p = l.vert.co.copy()
                            if p.x * sg < 0: p.x = EC * sg
                            def bar(layer): 
                                t3 = [Vector((q[layer].uv.x, q[layer].uv.y, 0.0)) for q in f.loops][:3]; r = barycentric_transform(p, tri[0], tri[1], tri[2], t3[0], t3[1], t3[2]); return [r.x, r.y]
                            pts.append([list(p), bar(uv), bar(uv1) if uv1 else None])
                        segs[pc].append(pts)
                    prof = sorted({(round(v.co.y, 4), round(v.co.z, 4)) for v in vs}); cy = sum(q[0] for q in prof) / len(prof); cz = sum(q[1] for q in prof) / len(prof)
                    import math as _m
                    prof.sort(key=lambda q: _m.atan2(q[1] - cz, q[0] - cy))
                    if len(prof) >= 3:
                        u0 = segs[pc][0][0][1]; u1_ = segs[pc][0][0][2]
                        for xb in (EC * sg, HLc * sg): segs[pc].append([[[xb, q[0], q[1]], u0, u1_] for q in prof])
                for f in isl:                                                  # piece01 : raccourcie a |X| <= 8
                    tri = [l.vert.co.copy() for l in f.loops][:3]; new = []
                    for l in f.loops:
                        p = l.vert.co.copy()
                        if abs(p.x) > EC and not (LW and p.x > 0):
                            p.x = EC if p.x > 0 else -EC
                            for layer in [uv] + ([uv1] if uv1 else []):
                                t3 = [Vector((q[layer].uv.x, q[layer].uv.y, 0.0)) for q in f.loops][:3]; r = barycentric_transform(p, tri[0], tri[1], tri[2], t3[0], t3[1], t3[2]); new.append((l, layer, (r.x, r.y)))
                    for l, layer, val in new: l[layer].uv = val
                for v in vs:
                    if abs(v.co.x) > EC and not (LW and v.co.x > 0): v.co.x = EC if v.co.x > 0 else -EC
            bm.to_mesh(o.data); bm.free()
        json.dump(segs, open(fic, 'w')); return 'corniche raccourcie (%d bande)' % n
    for pc in ('piece02', 'piece03'):
        if f'_{pc}_destruct01' in nom and os.path.exists(fic):
            segs = json.load(open(fic))[pc]; o = (_pierre(objs) or [None])[0]
            if o is None or not segs: return None
            bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv['UVMap']; uv1 = bm.loops.layers.uv.get('UVMap_1')
            cen = Vector((0, 0, 0)); k = 0
            for pts in segs:
                for q in pts: cen += Vector(q[0]); k += 1
            cen /= k
            for pts in segs:
                try: f = bm.faces.new([bm.verts.new(q[0]) for q in pts])
                except ValueError: continue
                for l, q in zip(f.loops, pts):
                    l[uv].uv = q[1]
                    if uv1 and q[2]: l[uv1].uv = q[2]
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - cen) < 0: f.normal_flip()
            bm.to_mesh(o.data); bm.free(); return 'bout de corniche ajoute (%d faces)' % len(segs)
    return None
rep = {}
for src, dst in zip(args[0::2], args[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True); io_scene_rmv2.register() if not hasattr(bpy.types.Collection, 'rmv2') else None
    root, _ = import_rmv2.import_file(bpy.context, src, O)
    ls = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)
    objs = [o for o in ls[0].objects if o.type == 'MESH']; avant = [sum(tris(o.data) for o in l.objects if o.type == 'MESH') for l in ls]
    cor = corniche(objs, os.path.basename(dst)) if os.environ.get('CORNICHE') else None
    if os.environ.get('RATIO3') == 'auto' and len(avant) > 3 and avant[0]: RATIO[3] = RATIO[4] = min(1.0, avant[3] / avant[0])
    nn = [nettoie(o.data) for o in objs]; lv = niveaux(objs)
    if os.environ.get('LOD3SRC') == 'input' and len(ls) > 3:          # 18 Dec: keep the LOD 3 / 4 geometry of the input file (holes already checked), only its UV re-projected from LOD 0
        def sig(o): return tuple(sorted(t.path for t in o.rmv2.textures if t.path))
        by = {}
        for o in objs: by.setdefault(sig(o), []).append(o)
        l3 = []
        for o in [o for o in ls[3].objects if o.type == 'MESH']:
            src = by.get(sig(o))
            me = o.data.copy()
            if src:
                if len(src) > 1:
                    tmp = bpy.data.meshes.new('src'); b = bmesh.new()
                    for q in src: b.from_mesh(q.data)
                    b.to_mesh(tmp); b.free()
                else: tmp = src[0].data
                repro_uv(me, tmp)
            l3.append((me, o))
        lv[3] = l3; lv[4] = [(m_.copy(), o_) for m_, o_ in l3]
    new = bpy.data.collections.new(root.name + '_x'); bpy.context.scene.collection.children.link(new); copy_pg(root.rmv2, new.rmv2); new.rmv2.is_rmv2_root = True
    for li, parts in enumerate(lv):
        lc = bpy.data.collections.new(f'{new.name}_lod{li + 1:02d}'); new.children.link(lc); copy_pg(ls[0].rmv2, lc.rmv2)
        lc.rmv2.lod_level = li; lc.rmv2.camera_distance = DIST[li]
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
    rep[os.path.basename(dst)] = dict(avant=avant, apres=[sum(tris(me) for me, _ in p) for p in lv], aire_nulle=sum(a for a, _ in nn), doubles=sum(b for _, b in nn), corniche=cor)
    print('LODS', os.path.basename(dst), json.dumps(rep[os.path.basename(dst)]))
os._exit(0)

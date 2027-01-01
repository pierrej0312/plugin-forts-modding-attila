"""18 Dec 2026 (author: 'beaucoup de problemes avec les fondations, le unwrap est pas proportionnel' ; 'pour les kits, la meme profondeur de fondations que la citadelle').
Post-process of a compiled .rigid_model_v2, every LOD:
  CREUSE=-18 : vertices at the bottom of the model (within 0.05 m of its lowest point, if that point is above -17 m) go down to -18 m (kit foundations).
  Then every stone face below the ground (highest point <= 0) that is near-vertical and whose texture is not at 100 px/m vertically is cut at
  z = -4.96 k (height of zone P8 of the stone atlas, rows 264..760 counted from the bottom) and re-mapped: v = 264 px + 100 px/m * (z - bottom of its slice);
  u kept when it already runs at 100 px/m along the face, otherwise u = 100 px/m * horizontal position along the face. Second UV (dirt) interpolated by the cuts.
Usage: python fondations_rmv2.py -- in.rigid_model_v2 out.rigid_model_v2 [in2 out2 ...]"""
import sys, os, json, math
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
W, H, V0, PX, T = 2048.0, 4096.0, 264.0, 100.0, 4.96
CREUSE = float(os.environ['CREUSE']) if os.environ.get('CREUSE') else None
def pierre(o): return any('stones_atlas' in (t.path or '') or 'stonewall' in (t.path or '') for t in o.rmv2.textures)
def traite(o):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); n = {'creuse': 0, 'faces': 0}
    if CREUSE is not None and bm.verts:
        zmin = min(v.co.z for v in bm.verts)
        if -17.0 < zmin < -0.5:
            for v in bm.verts:
                if v.co.z < zmin + 0.05: v.co.z = CREUSE; n['creuse'] += 1
    uv = bm.loops.layers.uv[0]
    if not pierre(o): cand = []          # 18 Dec: only the stone atlas is re-mapped (the breaks / rubble atlases have other layouts); the other objects are only deepened
    def mauvaise(f):
        zs = [v.co.z for v in f.verts]
        if max(zs) > 0.001 or max(zs) - min(zs) < 0.05 or abs(f.normal.z) > 0.3: return False
        ls = sorted(f.loops, key=lambda l: l.vert.co.z); dz = ls[-1].vert.co.z - ls[0].vert.co.z
        r = (ls[-1][uv].uv.y - ls[0][uv].uv.y) * H / dz
        vs = [l[uv].uv.y * H for l in f.loops]
        return not (abs(r - PX) < 5 and min(vs) > V0 - 1 and max(vs) < V0 + PX * T + 1)
    cand = [f for f in bm.faces if mauvaise(f)] if pierre(o) else []
    if cand:
        zlo = min(v.co.z for f in cand for v in f.verts); k = 1
        while -T * k > zlo + 0.01:
            geom = list({e for f in cand for e in f.edges}) + cand + list({v for f in cand for v in f.verts})
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, -T * k), plane_no=(0, 0, 1))
            cand = [f for f in bm.faces if f.is_valid and max(v.co.z for v in f.verts) <= 0.001 and abs(f.normal.z) <= 0.3 and (f in set(cand) or any(e in set(r['geom_cut']) for e in f.edges))]
            k += 1
        cand = [f for f in bm.faces if mauvaise(f)]
        for f in cand:
            t = Vector((f.normal.y, -f.normal.x, 0));
            if t.length < 1e-6: continue
            t.normalize(); zc = sum(v.co.z for v in f.verts) / len(f.verts); kk = math.floor(-zc / T); bas = -T * (kk + 1)
            ls = list(f.loops); s = [l.vert.co.dot(t) for l in ls]
            i0, i1 = max(range(len(ls)), key=lambda i: s[i]), min(range(len(ls)), key=lambda i: s[i])
            du = (ls[i0][uv].uv.x - ls[i1][uv].uv.x) * W / (s[i0] - s[i1]) if s[i0] - s[i1] > 0.05 else 0
            garde = abs(abs(du) - PX) < 5
            for l, si in zip(ls, s):
                if not garde: l[uv].uv.x = PX * si / W
                l[uv].uv.y = (V0 + PX * min(T, max(0.0, l.vert.co.z - bas))) / H
            n['faces'] += 1
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    if not (n['faces'] or n['creuse']): bm.free(); return n          # untouched: keep the imported split normals
    if True:          # to_mesh drops the imported split normals: hard edges (> 30 degrees) are split again, as in lods_rmv2.repro_uv
        hard = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(30)]
        if hard: bmesh.ops.split_edges(bm, edges=hard)
    bm.to_mesh(me); bm.free(); me.update(); return n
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
def bas_lod(o, src_me):
    """LOD 3 / 4 (reduced by collapse): faces under the ground cut at z = 0 and -4.96 k, then every face re-projected from its LOD 0 face (lods_rmv2.repro_uv)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    if not bm.verts or min(v.co.z for v in bm.verts) > -0.05: bm.free(); return 0
    zlo = min(v.co.z for v in bm.verts); k = 0
    while -T * k > zlo + 0.01:
        geom = bm.faces[:] + bm.edges[:] + bm.verts[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, -T * k), plane_no=(0, 0, 1)); k += 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(o.data); bm.free()
    repro_uv(o.data, src_me); return 1
rep = {}
for src, dst in zip(args[0::2], args[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, _ = import_rmv2.import_file(bpy.context, src, O)
    tot = {'creuse': 0, 'faces': 0}
    for o in root.all_objects:
        if o.type != 'MESH': continue
        assert (o.matrix_world.to_translation().length < 1e-6 and abs(o.matrix_world.determinant() - 1) < 1e-6), o.name
        if not pierre(o) and CREUSE is None: continue
        r = traite(o) if pierre(o) else (traite(o) if CREUSE is not None else None)
        if r: tot['creuse'] += r['creuse']; tot['faces'] += r['faces']
    ls = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance); tot['lod3'] = 0
    if len(ls) > 3:
        def sig(o): return tuple(sorted(t.path for t in o.rmv2.textures if t.path))
        by = {}
        for o in ls[0].objects:
            if o.type == 'MESH': by.setdefault(sig(o), []).append(o)
        for l in ls[3:]:
            for o in [o for o in l.objects if o.type == 'MESH' and pierre(o)]:
                srcs = by.get(sig(o))
                if not srcs: continue
                if len(srcs) > 1:
                    tmp = bpy.data.meshes.new('src'); b = bmesh.new()
                    for q in srcs: b.from_mesh(q.data)
                    b.to_mesh(tmp); b.free()
                else: tmp = srcs[0].data
                tot['lod3'] += bas_lod(o, tmp)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in root.all_objects: o.select_set(True)
    root.name = os.path.basename(dst)[:-15]
    st, warn = export_rmv2.export_file(bpy.context, dst, {'source': 'AUTO', 'version': '6', 'skeleton_name': '', 'apply_modifiers': True, 'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    rep[os.path.basename(dst)] = tot; print('FOND', os.path.basename(dst), json.dumps(tot), st)
os._exit(0)

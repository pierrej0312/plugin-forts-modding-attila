"""18 Dec 2026 (author: 't1 a un gros probleme pour ses chaines d'angle'). Cause: the corner chain overlays are quads over zone P9 of the stone atlas,
whose gaps between the blocks are transparent in the .tga; BOB compiled jerusalem_fort_stones_atlas_diffuse.dds as DXT1 (no alpha), so the gaps
show their black colour. Fix without alpha: every triangle of a chain overlay (alpha_mode TRANSPARENT, stone atlas) is clipped in UV space to the
opaque blocks of P9 (runs read in the alpha of the .tga, inset by 2 px) and mapped back to 3D with the triangle's own affine map (UV2 too).
Usage: python chaines_rmv2.py -- in.rigid_model_v2 out.rigid_model_v2 [...]"""
import sys, os, json
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
from mathutils import Vector
import numpy as np
from PIL import Image
args = sys.argv[sys.argv.index('--') + 1:]
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
A = np.array(Image.open('/root/w/wm/working_models/Textures/jerusalem_fort_stones_atlas_diffuse.tga'))[3840:4096, :, 3] > 127
RECTS = []; prev = None; start = 0
for x in range(2049):
    ys = np.where(A[:, x])[0] if x < 2048 else []
    e = (int(ys.min()) + 3840, int(ys.max()) + 3840) if len(ys) else None
    if x == 2048 or e != prev:
        if prev is not None: RECTS.append((start + 2, x - 2, prev[0] + 2, prev[1] - 1))          # px: x0, x1 (end), y0, y1 (image rows, top = 0), inset 2 px
        start = x; prev = e
RECTS = [((x0) / 2048, (x1) / 2048, 1 - (y1) / 4096, 1 - (y0) / 4096) for x0, x1, y0, y1 in RECTS]      # u0, u1, v0, v1
def clip(poly, k, c, keep_ge):
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]; pi, qi = (p[0][k] >= c) == keep_ge, (q[0][k] >= c) == keep_ge
        if pi: out.append(p)
        if pi != qi:
            t = (c - p[0][k]) / (q[0][k] - p[0][k]); out.append(tuple(a + (b - a) * t for a, b in zip(p, q)))
    return out
def traite(o):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    uv = bm.loops.layers.uv[0]; u2 = bm.loops.layers.uv[1] if len(bm.loops.layers.uv) > 1 else None
    nb = bmesh.new(); nuv = nb.loops.layers.uv.new(uv.name); nu2 = nb.loops.layers.uv.new(u2.name) if u2 else None; n = 0
    for f in bm.faces:
        pts = [(Vector((l[uv].uv.x, l[uv].uv.y)), l.vert.co.copy(), Vector(l[u2].uv) if u2 else Vector((0, 0))) for l in f.loops]
        poly0 = [(p[0], p[1], p[2]) for p in pts]
        for u0, u1, v0, v1 in RECTS:
            poly = [(Vector(a), Vector(b), Vector(c)) for a, b, c in poly0]
            for k, c, g in ((0, u0, True), (0, u1, False), (1, v0, True), (1, v1, False)):
                if not poly: break
                poly = clip(poly, k, c, g)
            if len(poly) < 3: continue
            vs = [nb.verts.new(p[1]) for p in poly]
            try: nf = nb.faces.new(vs)
            except ValueError: continue
            for l, p in zip(nf.loops, poly):
                l[nuv].uv = p[0]
                if nu2: l[nu2].uv = p[2]
            nf.normal_update()
            if nf.normal.dot(f.normal) < 0: nf.normal_flip()
            n += 1
    bmesh.ops.remove_doubles(nb, verts=nb.verts, dist=1e-5); bmesh.ops.triangulate(nb, faces=nb.faces)
    nb.to_mesh(me); nb.free(); bm.free(); me.update(); return n
for src, dst in zip(args[0::2], args[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, _ = import_rmv2.import_file(bpy.context, src, O); tot = 0
    for o in root.all_objects:
        if o.type == 'MESH' and o.rmv2.alpha_mode == 'TRANSPARENT' and any('stones_atlas' in (t.path or '') for t in o.rmv2.textures): tot += traite(o)
    if tot:
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
        for o in bpy.context.selected_objects: o.select_set(False)
        for o in root.all_objects: o.select_set(True)
        root.name = os.path.basename(dst)[:-15]
        st, warn = export_rmv2.export_file(bpy.context, dst, {'source': 'AUTO', 'version': '6', 'skeleton_name': '', 'apply_modifiers': True, 'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    elif src != dst:
        import shutil; shutil.copy(src, dst)
    print('CHAINES', os.path.basename(dst), tot)
os._exit(0)

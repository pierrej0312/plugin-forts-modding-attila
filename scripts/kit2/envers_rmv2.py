# 27 Dec 2026: gives an underside to single-sided cloth meshes of a rigid_model_v2: every face gets a reversed copy, moved 1 cm against its normal (as vanilla tent tops, which model both sides).
# Faces that already have a face looking the other way within 5 cm of their centre are left alone. usage: blender-python envers_rmv2.py -- <in> <out>
import sys, os, json
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
from mathutils.kdtree import KDTree
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
import struct
VER = struct.unpack_from('<I', open(args[0], 'rb').read(), 4)[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
root, _ = import_rmv2.import_file(bpy.context, args[0], O); rep = {}
for lod in root.children:
    for o in lod.objects:
        if o.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.normal_update(); F = list(bm.faces)
        kd = KDTree(len(F))
        for i, f in enumerate(F): kd.insert(f.calc_center_median(), i)
        kd.balance(); need = []
        for f in F:
            c = f.calc_center_median(); back = any(F[i].normal.dot(f.normal) < -0.5 for _, i, _ in kd.find_range(c, 0.05))
            if not back: need.append(f)
        if need:
            r = bmesh.ops.duplicate(bm, geom=need); nf = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]; nv = {v for f in nf for v in f.verts}
            for v in nv: v.co -= v.normal * 0.01
            bmesh.ops.reverse_faces(bm, faces=nf)
        rep[lod.name + '/' + o.name] = dict(faces=len(F), added=len(need))
        bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update()
        try: o.data.calc_normals_split()
        except Exception: pass
st, warn = export_rmv2.export_file(bpy.context, args[1], {'source': 'AUTO', 'version': str(VER), 'skeleton_name': '', 'apply_modifiers': True, 'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0}); print('EXPORT', st, warn)
print('ENVERS', os.path.basename(args[1]), json.dumps(rep)); os._exit(0)

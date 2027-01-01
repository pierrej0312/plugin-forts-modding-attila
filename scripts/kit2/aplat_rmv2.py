# 27 Dec 2026: flat shading for large flat faces whose vertex normals were averaged with their neighbours (a big wall face then shows its diagonal: "X" seen in game on the solid bastion).
# Every corner of a triangle larger than AMIN m2 whose stored normal is more than ANG degrees away from the face normal gets the face normal. All LODs. usage: blender-python aplat_rmv2.py -- <in> <out> [<in> <out> ...]
import sys, os, json, math, struct
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, export_rmv2
from mathutils import Vector
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
AMIN = float(os.environ.get('AMIN', '0.5')); COS = math.cos(math.radians(float(os.environ.get('ANG', '20'))))
for src, dst in zip(args[0::2], args[1::2]):
    VER = struct.unpack_from('<I', open(src, 'rb').read(), 4)[0]
    bpy.ops.wm.read_factory_settings(use_empty=True); root, _ = import_rmv2.import_file(bpy.context, src, O); rep = {}
    for lod in sorted(root.children, key=lambda c: c.rmv2.camera_distance):
        nfix = 0; afix = 0.0
        for o in lod.objects:
            if o.type != 'MESH': continue
            me = o.data; cn = [Vector(n.vector) for n in me.corner_normals]; out = list(cn)
            for p in me.polygons:
                if p.area < AMIN: continue
                n = p.normal; bad = [li for li in p.loop_indices if cn[li].dot(n) < COS]
                if bad:
                    nfix += 1; afix += p.area
                    for li in bad: out[li] = n.copy()
            me.normals_split_custom_set([tuple(v) for v in out]); me.update()
        rep[lod.name[-5:]] = (nfix, round(afix, 1))
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in root.all_objects: o.select_set(True)
    st, warn = export_rmv2.export_file(bpy.context, dst, {'source': 'AUTO', 'version': str(VER), 'skeleton_name': '', 'apply_modifiers': True, 'high_precision': True, 'write_attach_points': True, 'global_scale': 1.0})
    print('APLAT', os.path.basename(dst), json.dumps(rep), st.get('triangles'), flush=True)
os._exit(0)

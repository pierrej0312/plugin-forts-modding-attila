import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
model = sys.argv[sys.argv.index('--') + 1]
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
root, _ = import_rmv2.import_file(bpy.context, model, OPTS); ms = [o for o in root.all_objects if o.type == 'MESH']
for o in list(bpy.context.selected_objects): o.select_set(False)
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]; bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
arm, info, _ = import_anim.import_file(bpy.context, model[:-len('.rigid_model_v2')] + '.anim', {"global_scale": 1.0})
sc = bpy.context.scene; n = sc.frame_end + 1
import json
rec = {o.name: [] for o in ms}
for f in range(n):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in ms: rec[o.name].append(o.evaluated_get(dg).matrix_world.copy())
out = dict(frames=n, fps=20, leaves=[], debris=[])
for o in ms:
    R = rec[o.name]; pts = [v.co.copy() for v in o.data.vertices]; c = sum(pts, Vector()) / len(pts); w = [R[0] @ p for p in pts]
    size = [max(q[i] for q in w) - min(q[i] for q in w) for i in range(3)]
    if size[2] > 2.5 and (R[-1] @ c).z > -1:
        if size[0] > 4:
            fx = min(pts, key=lambda p: ((R[6] @ p) - (R[0] @ p)).length); h = R[0] @ fx
            out['leaves'].append(dict(hinge_x=h.x, hinge_y=h.y, angle=[(R[f].to_3x3() @ R[0].to_3x3().inverted()).to_euler().z for f in range(n)]))
        continue
    D = [R[f] @ R[0].inverted() for f in range(n)]
    out['debris'].append(dict(name=o.name[-3:], start=list(R[0] @ c), size=size, tris=len(o.data.polygons), mats=[[list(r) for r in m] for m in D]))
json.dump(out, open('/tmp/van/vanilla_gate_closed_destruct.json', 'w')); print('DUMP leaves', len(out['leaves']), 'debris', len(out['debris']), [round(l['hinge_x'], 2) for l in out['leaves']])
os._exit(0)

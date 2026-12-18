# -*- coding: utf-8 -*-
"""Frame by frame control of a fall (rule 11.5 ter of doc 21b; quick complement of anim_frames.py: rotation per frame, and a mesh under the surface of the next state is not counted as in view).
usage: python anim_controle.py -- <anim model .rigid_model_v2> <next static model> [more static models as file:dx:rotz ...]
Prints: meshes, bones; largest move in one frame (m) and largest rotation in one frame (degrees) with the mesh and the frame; number of meshes that
move more than 2.5 m or turn more than 60 degrees in one frame (jumps); fastest fall against gravity; on the last frame, for every mesh still in view
(a vertex above y = -0.2), the largest distance of its vertices to the next state."""
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; model = a[0]; nexts = a[1:]
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
V = []; F = []
for spec in nexts:
    q = spec.split(':'); path = q[0]; Mx = Matrix.Identity(4)
    if len(q) == 3: Mx = Matrix.Rotation(math.radians(float(q[2])), 4, 'Z') @ Matrix.Translation((float(q[1]), 0, 0))
    root, _ = import_rmv2.import_file(bpy.context, path, OPTS); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
    for o in lods[0].objects:
        me = o.data; me.calc_loop_triangles(); b = len(V); V += [Mx @ o.matrix_world @ v.co for v in me.vertices]; F += [tuple(b + i for i in t.vertices) for t in me.loop_triangles]
    bpy.data.collections.remove(root)
nxt = BVHTree.FromPolygons(V, F) if V else None
for o in list(bpy.context.selected_objects): o.select_set(False)
root, _ = import_rmv2.import_file(bpy.context, model, OPTS); ms = [o for o in root.all_objects if o.type == 'MESH']
for o in list(bpy.context.selected_objects): o.select_set(False)
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]; bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
arm, info, _ = import_anim.import_file(bpy.context, model[:-len('.rigid_model_v2')] + '.anim', {"global_scale": 1.0}); assert info.get('attached') == len(ms), info
sc = bpy.context.scene; n = sc.frame_end + 1; fps = 20.0; rec = {o.name: [] for o in ms}
for f in range(n):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in ms: rec[o.name].append(o.evaluated_get(dg).matrix_world.copy())
wm = (0, None, 0); wr = (0, None, 0); jumps = set(); fast = 0
for o in ms:
    c = sum((v.co for v in o.data.vertices), Vector()) / max(1, len(o.data.vertices)); R = rec[o.name]; pv = None
    for f in range(1, n):
        d = ((R[f] @ c) - (R[f - 1] @ c)).length; ang = math.degrees((R[f].to_3x3() @ R[f - 1].to_3x3().inverted()).to_quaternion().angle)
        if d > wm[0]: wm = (d, o.name, f)
        if ang > wr[0]: wr = (ang, o.name, f)
        if d > 2.5 or ang > 60: jumps.add(o.name)
        vz = ((R[f] @ c).z - (R[f - 1] @ c).z) * fps
        if pv is not None and vz - pv < -9.81 / fps * 2.5 and vz < -3: fast += 1
        pv = vz
print('ANIMCTRL', os.path.basename(model)[26:], 'meshes', len(ms), 'bones', info.get('bones'), 'frames', n)
print('  largest move in one frame', round(wm[0], 2), 'm', wm[1], 'frame', wm[2], '| largest rotation in one frame', round(wr[0], 1), 'deg', wr[1], 'frame', wr[2])
print('  meshes with a jump (> 2.5 m or > 60 deg in one frame)', len(jumps), sorted(jumps)[:6], '| frames where a mesh accelerates downwards more than 2.5 g', fast)
if nxt is not None:
    vis = []; 
    for o in ms:
        M = rec[o.name][-1]; pts = [M @ v.co for v in o.data.vertices]
        if not pts or max(p.z for p in pts) < -0.2: continue
        dmax = 0.0
        for p in pts[::max(1, len(pts) // 400)]:
            if p.z < -0.2: continue
            if nxt.ray_cast(p + Vector((0, 0, 0.02)), Vector((0, 0, 1)))[0] is not None: continue          # under the surface of the next state (inside the heap): not seen
            r = nxt.find_nearest(p); dmax = max(dmax, r[3] if r[0] is not None else 99.0)
        vis.append((dmax, o.name))
    vis.sort(reverse=True); bad = [v for v in vis if v[0] > 0.1]
    print('  last frame: meshes still in view', len(vis), '| farther than 0.10 m from the next state', len(bad), [(round(d, 2), nm) for d, nm in bad[:6]])
sys.stdout.flush(); os._exit(0)

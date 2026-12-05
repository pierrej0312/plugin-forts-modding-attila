"""Read back a delivered animated piece (model + .anim) with the rmv2 add-on and compare it with the static states of the same piece.
Written after the v9 review: the gate-leaf clip looked right on the generator's own sheet (rendered from the matrices in memory) while the DELIVERED model
had its vertices stored in the last pose, so the motion applied twice. Always test the files, never the generator's memory.
usage: blender-python anim_readback.py -- <folder with the piece files> <key> [piece]      (piece defaults to piece02)
Passes when frame 0 fits <piece>_destruct01 and the last frame fits <piece>_destruct02 within TOL (default 0.05 m). Exit code 1 otherwise."""
import sys, os
ADD = os.environ.get('RMV2_ADDON', '/root/w/rmv2_anim_blender_import_export-1.22.4'); sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
A = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils.bvhtree import BVHTree
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
D, KEY = A[0], A[1]; PC = A[2] if len(A) > 2 else 'piece02'; TOL = float(os.environ.get('TOL', '0.05')); stem = f'{D}/{KEY}_{PC}'
def lod0(f):
    root, _ = import_rmv2.import_file(bpy.context, f, O); l = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)[0]
    return [o for o in l.objects if o.type == 'MESH']
def points(objs): return [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ms = lod0(stem + '_destruct01_anim.rigid_model_v2')
for o in bpy.data.objects: o.select_set(False)
for o in ms: o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
import_anim.import_file(bpy.context, stem + '_destruct01_anim.anim', {'global_scale': 1.0})
S = {s: points(lod0(f'{stem}_{s}.rigid_model_v2')) for s in ('destruct01', 'destruct02')}
def fit(frame, pts):
    sc.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); P = []; T = []
    for o in ms:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); b = len(P); P += [e.matrix_world @ v.co for v in me.vertices]
        T += [tuple(b + i for i in t.vertices) for t in me.loop_triangles]; e.to_mesh_clear()
    tree = BVHTree.FromPolygons(P, T); return max(tree.find_nearest(p)[3] for p in pts)
a = fit(sc.frame_start, S['destruct01']); b = fit(sc.frame_end, S['destruct02']); ok = a <= TOL and b <= TOL
print('ANIM READBACK', KEY, PC, 'first frame against destruct01: %.3f m' % a, 'last frame against destruct02: %.3f m' % b, 'PASS' if ok else 'FAIL')
os._exit(0 if ok else 1)

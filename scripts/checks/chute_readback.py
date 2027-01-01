# wall fall: every vertex of the animated model at the LAST frame against the surface of the next state, and at the FIRST frame against the source state
import sys, os
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
A = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, io_scene_rmv2, numpy as np; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils.bvhtree import BVHTree
O = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
D, KEY, PC, SRC, DST = A[:5]; EXTRA = A[5:]; stem = f'{D}/{KEY}_{PC}'
def lod0(f):
    root, _ = import_rmv2.import_file(bpy.context, f, O); l = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)[0]
    return [o for o in l.objects if o.type == 'MESH']
def tree(objs):
    P = []; T = []
    for o in objs:
        me = o.data; me.calc_loop_triangles(); b = len(P); P += [o.matrix_world @ v.co for v in me.vertices]; T += [tuple(b + i for i in t.vertices) for t in me.loop_triangles]
    return BVHTree.FromPolygons(P, T)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ms = lod0(f'{stem}_{SRC}_anim.rigid_model_v2')
for o in bpy.data.objects: o.select_set(False)
for o in ms: o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
import_anim.import_file(bpy.context, f'{stem}_{SRC}_anim.anim', {'global_scale': 1.0})
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None); nb = len(arm.data.bones) if arm else 0
TS = tree(lod0(f'{stem}_{SRC}.rigid_model_v2')); dobj = lod0(f'{stem}_{DST}.rigid_model_v2')
from mathutils import Matrix, Vector
import math
for e in EXTRA:          # file:Blender X shift:rotation about Z in degrees (bridging columns called by the destroyed state)
    f, tx, rz = e.rsplit(':', 2); ob = lod0(f)
    for o in ob: o.matrix_world = Matrix.Translation((float(tx), 0, 0)) @ Matrix.Rotation(math.radians(float(rz)), 4, 'Z') @ o.matrix_world
    bpy.context.view_layer.update(); dobj += ob
TD = tree(dobj)
def pts(frame):
    sc.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in ms:
        e = o.evaluated_get(dg); me = e.to_mesh(); P += [e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    return P
P0 = pts(sc.frame_start); P1 = pts(sc.frame_end)
d0 = np.array([TS.find_nearest(p)[3] for p in P0]); d1 = np.array([TD.find_nearest(p)[3] for p in P1]); mv = np.array([(a - b).length for a, b in zip(P0, P1)])
zmin = min(p.z for p in P1); z1 = np.array([p.z for p in P1]); up = z1 > -0.3; bad = d1 > 0.10
print('   last frame: vertices above the ground (z > -0.3): %.1f%%' % (up.mean() * 100), '| of those, over 0.10 m from', DST, ': %.2f%% (max %.2f m)' % ((bad & up).sum() / max(up.sum(), 1) * 100, d1[up].max() if up.any() else 0), '| far vertices that are under the ground: %.1f%% of the far ones' % ((bad & ~up).sum() / max(bad.sum(), 1) * 100))
DIRS = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0.5, 0.5, 0.7), (-0.5, 0.5, 0.7), (0.5, -0.5, 0.7), (-0.5, -0.5, 0.7))]
idx = np.nonzero(bad & up)[0]; vis = [i for i in idx if any(TD.ray_cast(P1[i] + d * 0.02, d, 80.0)[0] is None for d in DIRS)]
print('   of the far vertices above ground:', len(idx), '| not enclosed by', DST, '(a ray reaches the open air):', len(vis), '= %.2f%% of all vertices' % (len(vis) / len(P1) * 100), '| their distances: median %.2f max %.2f' % ((np.median(d1[vis]), d1[vis].max()) if vis else (0, 0)))
if vis:
    w = sorted(vis, key=lambda i: -d1[i])[:5]; print('   worst visible (game x, y, z, distance):', [(round(-P1[i].x, 1), round(P1[i].z, 1), round(-P1[i].y, 1), round(float(d1[i]), 2)) for i in w])
    zs = np.array([P1[i].z for i in vis]); print('   heights of the visible far vertices: min %.1f median %.1f max %.1f' % (zs.min(), np.median(zs), zs.max()))
far = [(round(P1[i].x, 1), round(P1[i].y, 1), round(P1[i].z, 1), round(float(d1[i]), 2)) for i in np.argsort(-np.where(up, d1, 0))[:4]]; print('   worst above ground (Blender x, y, z, distance):', far)
print('CHUTE', KEY, PC, SRC, '->', DST, 'frames', sc.frame_start, sc.frame_end, 'bones', nb, 'verts', len(P0), '| first frame to', SRC, 'median %.3f p95 %.3f max %.3f' % (np.median(d0), np.percentile(d0, 95), d0.max()),
      '| last frame to', DST, 'median %.3f p95 %.3f max %.3f over 0.10 m: %.1f%%' % (np.median(d1), np.percentile(d1, 95), d1.max(), (d1 > 0.10).mean() * 100), '| travel median %.1f max %.1f m' % (np.median(mv), mv.max()), '| lowest point %.2f' % zmin)
os._exit(0)

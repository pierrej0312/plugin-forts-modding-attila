import sys, os, math, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; model = a[0]; out = a[1]; view = a[2] if len(a) > 2 else None
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
root, _ = import_rmv2.import_file(bpy.context, model, OPTS)
lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance); print('LODS', [(c.name, round(c.rmv2.camera_distance, 1), len(c.objects), sum(len(o.data.polygons) for o in c.objects)) for c in lods])
ms = [o for o in lods[0].objects if o.type == 'MESH']; allm = [o for o in root.all_objects if o.type == 'MESH']
for o in list(bpy.context.selected_objects): o.select_set(False)
for o in allm: o.select_set(True)
bpy.context.view_layer.objects.active = allm[0]; bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
arm, info, _ = import_anim.import_file(bpy.context, model[:-len('.rigid_model_v2')] + '.anim', {"global_scale": 1.0}); print('ANIM', info, 'bones', len(arm.data.bones) if arm else None)
sc = bpy.context.scene; n = sc.frame_end + 1; print('FRAMES', n, 'fps', sc.render.fps)
rec = {o.name: [] for o in ms}
for f in range(n):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in ms: rec[o.name].append(o.evaluated_get(dg).matrix_world.copy())
rows = []
for o in ms:
    me = o.data; me.calc_loop_triangles(); R = rec[o.name]; pts = [v.co for v in me.vertices]; c = sum(pts, Vector()) / len(pts)
    P = [R[f] @ c for f in range(n)]; d = [(P[f] - P[f - 1]).length for f in range(1, n)]; ang = [math.degrees((R[f].to_3x3() @ R[f - 1].to_3x3().inverted()).to_quaternion().angle) for f in range(1, n)]
    mv = [f for f in range(n - 1) if d[f] > 0.005 or ang[f] > 0.3]
    w = [R[0] @ p for p in pts]; bbx = [round(max(q[i] for q in w) - min(q[i] for q in w), 2) for i in range(3)]
    rows.append(dict(name=o.name, tris=len(me.loop_triangles), size=bbx, start=[round(x, 2) for x in P[0]], end=[round(x, 2) for x in P[-1]], first=mv[0] + 1 if mv else None, last=mv[-1] + 1 if mv else None, vmax=round(max(d) * 20, 1), rotmax=round(max(ang), 1),
                     rot_total=round(math.degrees((R[-1].to_3x3() @ R[0].to_3x3().inverted()).to_quaternion().angle), 1), zmin=round(min(min((R[f] @ p).z for p in pts) for f in range(0, n, 4)), 2)))
json.dump(dict(frames=n, meshes=rows), open(out + '.json', 'w'), indent=0)
for r in sorted(rows, key=lambda r: (r['first'] or 999, r['name'])): print('M', r['name'], 'tris', r['tris'], 'size', r['size'], 'start', r['start'], 'end', r['end'], 'move', r['first'], r['last'], 'vmax', r['vmax'], 'rotmax', r['rotmax'], 'rot', r['rot_total'], 'zmin', r['zmin'])
print('TOTAL meshes', len(ms), 'tris', sum(r['tris'] for r in rows), 'moving', sum(1 for r in rows if r['first']))
if view:
    import random
    v = [float(x) for x in view.split(',')]; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.location = v[:3]; cam.data.lens = 30
    cam.rotation_euler = (Vector(v[3:]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    for c in lods[1:]:
        for o in c.objects: o.hide_render = True
    for o in ms:
        m = bpy.data.materials.new('m'); h = random.Random(o.name); m.diffuse_color = (0.35 + 0.3 * h.random(), 0.22 + 0.2 * h.random(), 0.1 + 0.12 * h.random(), 1); o.data.materials.clear(); o.data.materials.append(m)
    bm = bpy.data.meshes.new('sol'); bm.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); so = bpy.data.objects.new('sol', bm); sc.collection.objects.link(so)
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
    sc.render.resolution_x = 800; sc.render.resolution_y = 500; os.makedirs(out, exist_ok=True)
    for f in range(0, min(n, int(os.environ.get('FIN', 160))), 2):
        sc.frame_set(f); sc.render.filepath = f'{out}/f_{f // 2:04d}.png'; bpy.ops.render.render(write_still=True)
os._exit(0)

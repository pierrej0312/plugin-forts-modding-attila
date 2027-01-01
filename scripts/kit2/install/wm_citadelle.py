# -*- coding: utf-8 -*-
"""working_models/citadelle/citadelle.blend: the 21 buildings of the citadel and the kit wall jerusalem_fort_straight_arches that stands where gate p2 was (15 Dec evening), at their place, rebuilt from their compiled files (intact state, finest level of detail),
same linked textures and same imitation of the game shader as the blends of the models (wm_blend.py). One collection per building. Poses = those of cit_ensemble.py.
usage: python wm_citadelle.py        env SHEET=0 : no render"""
import sys, os, re, math, glob, json
W = '/root/w/geo/kit2'
src = open('/root/w/wm/wm_blend.py').read()
head = src[:src.index("O = {'import_lods'")]          # imports, tex(), img(), material()
sys.argv = ['x', '--']; exec(head)
from mathutils import Matrix
cs = open(f'{W}/cit_ensemble.py').read().split('\n'); ns = {}; sys.argv = ['x', '--', 'tout']
exec('\n'.join(l for l in cs[6:24] if not l.startswith(('REPO', 'import bpy, io_scene', 'from io_scene'))), ns); POSE = ns['POSE']
O = {'import_lods': 'FIRST', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
CUR = f'{WM}/citadelle'; os.makedirs(CUR + '/captures', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); io_scene_rmv2.register() if not hasattr(bpy.types.Collection, 'rmv2') else None
bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/citadelle.blend'); sc = bpy.context.scene
C = [0.0, 0.0]; rep = {}
for k, (fb, org, ang) in POSE.items():
    key = 'crusader_jerusalem_fort_straight_arches' if k == 'p2' else 'crusader_jerusalem_fort_citadelle_' + k; M = Matrix.Translation((-org[0], -org[1], 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
    col = bpy.data.collections.new(key); sc.collection.children.link(col); n = 0
    for f in sorted(glob.glob(f'{WM}/{key}/compiles/*_destruct01.rigid_model_v2')) + sorted(glob.glob(f'{WM}/{key}/compiles/*_destruct01_gate_closed.rigid_model_v2')):
        root, _ = import_rmv2.import_file(bpy.context, f, O)
        for o in [o for o in root.all_objects if o.type == 'MESH']:
            for u in list(o.users_collection): u.objects.unlink(o)
            col.objects.link(o); o.matrix_world = M @ o.matrix_world; o.data.materials.clear(); o.data.materials.append(material(o.rmv2, [l.name for l in o.data.uv_layers])); n += len(o.data.polygons)
        for ch in list(root.children_recursive) + [root]:
            if not ch.all_objects:
                try: bpy.data.collections.remove(ch)
                except Exception: pass
    rep[key] = n; print('CIT', key, n, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/citadelle.blend', compress=True, relative_remap=False)
json.dump(dict(batiments=rep, materiaux=[m.name for m in bpy.data.materials], images=sorted(i.filepath for i in bpy.data.images)), open('/tmp/wm_r/rep_citadelle.json', 'w'), indent=1)
if os.environ.get('SHEET', '1') != '0':
    from mathutils import Vector
    P = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == 'MESH' for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); ce = (lo + hi) / 2; ce.z = 4.0
    gm = bpy.data.meshes.new('sol_rendu'); gm.from_pydata([(ce.x - 500, ce.y - 500, 0), (ce.x + 500, ce.y - 500, 0), (ce.x + 500, ce.y + 500, 0), (ce.x - 500, ce.y + 500, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol_rendu', gm); sc.collection.objects.link(go)
    ms = bpy.data.materials.new('sol_rendu'); ms.use_nodes = True; ms.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(ms)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.device = 'CPU'; sc.render.resolution_x = 1600; sc.render.resolution_y = 1000
    sun = bpy.data.objects.new('soleil_rendu', bpy.data.lights.new('soleil_rendu', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new('cam_rendu', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 3000
    for i, az in enumerate((40, 130, 220, 310)):
        a = math.radians(az); e = math.radians(33); d = 250.0
        cam.location = (ce.x + d * math.cos(e) * math.cos(a), ce.y + d * math.cos(e) * math.sin(a), ce.z + d * math.sin(e)); cam.rotation_euler = (ce - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (math.radians(50), 0, math.radians(az + 90 + 40)); sc.render.filepath = f'{CUR}/captures/citadelle_shader_jeu_vue{i + 1}.png'; bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/citadelle.blend', compress=True, relative_remap=False)
open('/tmp/wm_r/citadelle.ok', 'w').write('ok'); os._exit(0)

# 27 Dec 2026: clay views of the three states of a kit wall from its lot folder (LOD 0, flat colours per texture kind). usage: blender-python etats_esc4.py -- <lot folder of the key> <key> <out prefix>
import sys, os, math
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
D, K, O = sys.argv[sys.argv.index('--') + 1:][:3]
OPTS = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
COL = dict(stones=(0.62, 0.57, 0.47, 1), floor=(0.55, 0.52, 0.45, 1), wood=(0.36, 0.24, 0.13, 1), breaks=(0.40, 0.34, 0.27, 1), rubble=(0.48, 0.43, 0.35, 1))
for etat, files in (('1', ['piece01_destruct01', 'piece02_destruct01', 'piece03_destruct01']), ('2', ['piece01_destruct02', 'piece02_destruct01', 'piece03_destruct01']), ('3', ['piece01_destruct03'])):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {}
    def mat(n):
        if n not in M:
            m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = COL[n]; b.inputs['Roughness'].default_value = 1; M[n] = m
        return M[n]
    for f in files:
        root, _ = import_rmv2.import_file(bpy.context, f'{D}/{K}_{f}.rigid_model_v2', OPTS); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
        for c in lods[1:]:
            for o in c.objects: o.hide_render = True
        for o in lods[0].objects:
            t = ' '.join(s.path for s in o.rmv2.textures if s.path); o.data.materials.clear(); o.data.materials.append(mat(next((k for k in ('wood', 'breaks', 'rubble', 'floor', 'stones') if ('fort_' + k + '_atlas') in t or (k in ('breaks', 'rubble') and k in t)), 'stones')))
    gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go)
    m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(m)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.device = 'CPU'; sc.render.resolution_x = 760; sc.render.resolution_y = 520
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1000
    for az in (300, 120):          # city side, outside
        a = math.radians(az); e = math.radians(27); d = 46; t = Vector((0, -5, 7.5))
        cam.location = (t.x + d * math.cos(e) * math.cos(a), t.y + d * math.cos(e) * math.sin(a), t.z + d * math.sin(e)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (math.radians(50), 0, math.radians(az + 130)); sc.render.filepath = f'{O}_e{etat}_{az}.png'; bpy.ops.render.render(write_still=True)
os._exit(0)

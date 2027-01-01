# kit pieces side by side, outside face then city face, with atlas and dirt: usage python kit_cote_a_cote.py -- <out prefix> ; groups below
import bpy, sys, os, math
from mathutils import Vector, Matrix
W = '/root/w/geo/kit2'; OUT = sys.argv[sys.argv.index('--') + 1]
G = [('murs_1', ['straight2', 'straight_arches2', 'straight_narrow2']), ('murs_2', ['straight_hourds2', 'straight_toit2', 'straight_stairs_stone2']),
     ('murs_3', ['straight_stairs_wood2', 'straight_stairs_door2', 'straight_stairs_door_toit2']), ('portes', ['gateway2', 'gate_damascus2', 'gatehouse2']),
     ('tours', ['tower2', 'tower_corner2', 'tower_end_left2', 'tower_end_right2']), ('biais_marche', ['biais_internal_grid_to_angled_joiner2', 'biais_external_corner2', 'marche_up2'])]
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
for gname, stems in G:
    if ONLY and gname not in ONLY: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; x = 0.0; zmax = 0.0; ymin = 0.0; ymax = 0.0
    for s in stems:
        with bpy.data.libraries.load(f'{W}/{s}_sale.blend') as (a, b): b.objects = list(a.objects)
        obs = [o for o in b.objects if o is not None and o.type == 'MESH']
        P = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]; lo = min(p.x for p in P); hi = max(p.x for p in P)
        for o in obs: sc.collection.objects.link(o); o.matrix_world = Matrix.Translation((x - lo, 0, 0)) @ o.matrix_world
        x += (hi - lo) + 5.0; zmax = max(zmax, max(p.z for p in P)); ymin = min(ymin, min(p.y for p in P)); ymax = max(ymax, max(p.y for p in P))
    Wd = x - 5.0; cx = Wd / 2; cy = (ymin + ymax) / 2
    gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-300, -300, 0), (500, -300, 0), (500, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go)
    m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(m)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 24)); sc.cycles.device = 'CPU'; sc.render.resolution_x = 1900; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 2000
    D = max(Wd * 1.08, zmax * 1.8) + 10
    for vn, sy, saz in (('exterieur', 1, 215), ('ville', -1, 35)):
        cam.location = (cx + sy * Wd * 0.12, cy + sy * (D + (ymax - ymin) / 2), zmax * 0.7 + 12); t = Vector((cx, cy, zmax * 0.42)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (math.radians(50), 0, math.radians(saz)); sc.render.filepath = f'{OUT}_{gname}_{vn}.png'; bpy.ops.render.render(write_still=True)
    print('GROUPE', gname, stems, 'largeur', round(Wd, 1), flush=True)
os._exit(0)

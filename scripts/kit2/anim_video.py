# -*- coding: utf-8 -*-
"""18 Dec 2026: video of the destruction of a wall (workbench render, flat colours per texture, sloped ground of the terre-plein walls).
Sequence: intact (1 s) -> fall 1 (piece01_destruct01_anim, end pieces intact) -> damaged (1 s) -> fall 2 (piece01_destruct02_anim, end pieces damaged)
-> destroyed with its two bridging columns (2 s). One fixed camera per run.
usage: blender-python anim_video.py -- <lot folder of the wall> <key> <column key prefix> <out folder> <camera dir x,y,z (Blender)> [width]"""
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; LOT, K, COL, OUT, CAM = a[:5]; WID = int(a[5]) if len(a) > 5 else 960
os.makedirs(OUT, exist_ok=True)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
P = lambda pc, st, an='': f'{LOT}/{K}/{K}_{pc}_{st}{an}.rigid_model_v2'
COLS = dict(stones=(0.66, 0.6, 0.5), breaks=(0.5, 0.42, 0.33), rubble=(0.55, 0.49, 0.4), grass=(0.42, 0.45, 0.3), floor=(0.6, 0.57, 0.52), wood=(0.33, 0.22, 0.12))
def mat(n, c):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
def colour(o):
    t = ' '.join(s.path for s in o.rmv2.textures if s.path)
    for k, c in COLS.items():
        if k in t: return mat(k, c)
    return mat('autre', (0.6, 0.6, 0.6))
frame = [0]
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True
    sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    sc.display.shading.background_type = 'VIEWPORT' if False else 'WORLD'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.62, 0.7, 0.8)
    # ground (game: outside = -z, Blender Y = -z): 0 for z >= -2.1, then 0.4 m down per metre outward, -6 at most; city side 10.9 beyond the end of the ramp (z 18.3)
    zs = [-60, -17.1, -2.1, 18.29, 18.31, 60]; ys = [-6.02, -6.02, -0.02, -0.02, 10.88, 10.88]
    vs = []; fs = []
    for i, (z, y) in enumerate(zip(zs, ys)): vs += [(60, -z, y), (-60, -z, y)]
    for i in range(len(zs) - 1): fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new('sol'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('sol', me); sc.collection.objects.link(o); me.materials.append(mat('sol', (0.62, 0.58, 0.47)))
    d = Vector(tuple(float(v) for v in CAM.split(','))).normalized(); tgt = Vector((0, -2, 6)); cd = bpy.data.cameras.new('c'); cd.lens = 30; c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c)
    if os.environ.get('VOISINS'):          # two intact neighbours of the same wall, as in a town wall (game x -20 and +20)
        for dx in (-20.0, 20.0):
            for pc in ('piece01', 'piece02', 'piece03'): load(P(pc, 'destruct01'), Matrix.Translation((dx, 0, 0)))
    c.location = tgt + d * float(os.environ.get('DIST', '46')); c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return sc
def load(path, M=Matrix.Identity(4)):
    root, _ = import_rmv2.import_file(bpy.context, path, OPTS); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
    for l in lods[1:]:
        for o in list(l.objects): bpy.data.objects.remove(o)
    obs = list(lods[0].objects)
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(colour(o))
        if M is not None: o.matrix_world = M @ o.matrix_world
    return root, obs
def still(n):
    sc = bpy.context.scene
    for _ in range(n):
        sc.render.filepath = f'{OUT}/f{frame[0]:05d}.jpg'; bpy.ops.render.render(write_still=True); frame[0] += 1
def fall(anim_path, statics):
    sc = setup()
    for s in statics: load(*s) if isinstance(s, tuple) else load(s)
    for o in list(bpy.context.selected_objects): o.select_set(False)
    root, _ = import_rmv2.import_file(bpy.context, anim_path, OPTS); ms = [o for o in root.all_objects if o.type == 'MESH']
    for o in ms: o.data.materials.clear(); o.data.materials.append(colour(o))
    for o in list(bpy.context.selected_objects): o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
    import_anim.import_file(bpy.context, anim_path[:-len('.rigid_model_v2')] + '.anim', {"global_scale": 1.0})
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); sc.render.filepath = f'{OUT}/f{frame[0]:05d}.jpg'; bpy.ops.render.render(write_still=True); frame[0] += 1
# column placement, as called by the tech: right at x -10 (no turn), left at x +10 turned 180 deg (game x -> Blender -X)
CR = (f'{LOT}/{COL}_right/{COL}_right_piece01_destruct01.rigid_model_v2', Matrix.Translation((10, 0, 0)))
CL = (f'{LOT}/{COL}_left/{COL}_left_piece01_destruct01.rigid_model_v2', Matrix.Translation((-10, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'))
setup(); [load(P(pc, 'destruct01')) for pc in ('piece01', 'piece02', 'piece03')]; still(20)
fall(P('piece01', 'destruct01', '_anim'), [P('piece02', 'destruct01'), P('piece03', 'destruct01')])
setup(); [load(P(pc, 'destruct02')) for pc in ('piece01', 'piece02', 'piece03')]; still(20)
fall(P('piece01', 'destruct02', '_anim'), [P('piece02', 'destruct02'), P('piece03', 'destruct02')])
setup(); load(P('piece01', 'destruct03')); load(*CR); load(*CL); still(40)
print('IMAGES', frame[0]); sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""24 Dec 2026: video of the destruction of a 45 degree piece (from anim_video.py: workbench render, flat colours per texture family).
Sequence: intact (1 s) -> first fall (end pieces intact) -> damaged (1 s) -> second fall (end pieces broken) -> destroyed with the two kit columns at the free ends (2 s).
Every STEP-th frame is rendered (default 2: 10 images per second of a 20 fps clip).
usage: blender-python video45.py -- <name> <out folder> <camera azimuth, Blender degrees> <elevation> <distance> [width]"""
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w/geo/kit2/b45')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
import biais_cfg as CFG
a = sys.argv[sys.argv.index('--') + 1:]; N, OUT = a[:2]; AZ, EL, DIST = [float(v) for v in a[2:5]]; WID = int(a[5]) if len(a) > 5 else 800; STEP = int(os.environ.get('STEP', '2'))
G = CFG.setup(N); K = 'crusader_jerusalem_fort_' + N; LOT = os.environ.get('LOT', f'/root/w/wm/working_models/{K}/compiles'); os.makedirs(OUT, exist_ok=True)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
P = lambda pc, st, an='': f'{LOT}/{K}_{pc}_{st}{an}.rigid_model_v2'
COLS = dict(stones=(0.66, 0.6, 0.5), breaks=(0.5, 0.42, 0.33), rubble=(0.55, 0.49, 0.4), floor=(0.6, 0.57, 0.52), wood=(0.33, 0.22, 0.12))
pts = [G['A']['E'], G['K'], G['B']['E']]; CX = sum(p[0] for p in pts) / 3; CZ = sum(p[1] for p in pts) / 3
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
    sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    sc.display.shading.background_type = 'WORLD'; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.62, 0.7, 0.8)
    me = bpy.data.meshes.new('sol'); me.from_pydata([(-150, -150, -0.02), (150, -150, -0.02), (150, 150, -0.02), (-150, 150, -0.02)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('sol', me); sc.collection.objects.link(o); me.materials.append(mat('sol', (0.62, 0.58, 0.47)))
    az, el = math.radians(AZ), math.radians(EL); tgt = Vector((-CX, -CZ, 6)); cd = bpy.data.cameras.new('c'); cd.lens = 30; c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c)
    c.location = tgt + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * DIST; c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return sc
def load(path, M=None):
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
    for f in range(sc.frame_start, sc.frame_end + 1, STEP):
        sc.frame_set(f); sc.render.filepath = f'{OUT}/f{frame[0]:05d}.jpg'; bpy.ops.render.render(write_still=True); frame[0] += 1
# the kit columns at the two free ends, as the tech calls them: game frame = arm frame (right, fe -1) or a half turn of it (left, fe +1); Blender X = -x game, Y = -z game
CD = '/root/w/geo/kit2/coins24/src/crusader_jerusalem_fort_bridgingcolumn_'
def col(g):
    sd = 'left' if g['fe'] > 0 else 'right'; ux = g['ux'] * (-1.0 if g['fe'] > 0 else 1.0); th = math.atan2(ux[1], ux[0])          # image of the column's local x in the game (x, z) plane
    # game: p = E + R(th) q (q in the column frame, x-z plane). In Blender coordinates (X, Y) = (-x, -z): the same rotation angle about Z, the place negated.
    return (f'{CD}{sd}/crusader_jerusalem_fort_bridgingcolumn_{sd}_piece01_destruct01.rigid_model_v2', Matrix.Translation((-g['E'][0], -g['E'][1], 0)) @ Matrix.Rotation(th, 4, 'Z'))
n1 = max(1, 20 // STEP)
setup(); [load(P(pc, 'destruct01')) for pc in ('piece01', 'piece02', 'piece03')]; still(n1)
fall(P('piece01', 'destruct01', '_anim'), [P('piece02', 'destruct01'), P('piece03', 'destruct01')])
setup(); load(P('piece01', 'destruct02')); [load(P(pc, 'destruct01')) for pc in ('piece02', 'piece03')]; still(n1)
fall(P('piece01', 'destruct02', '_anim'), [P('piece02', 'destruct02'), P('piece03', 'destruct02')])
setup(); load(P('piece01', 'destruct03')); [load(P(pc, 'destruct02')) for pc in ('piece02', 'piece03')]; load(*col(G['A'])); load(*col(G['B'])); still(2 * n1)
print('IMAGES', frame[0]); sys.stdout.flush(); os._exit(0)

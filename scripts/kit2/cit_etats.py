# -*- coding: utf-8 -*-
"""Render sheet of the damaged and destroyed states of a citadel wall from the DELIVERY files (livraison_murs): state 2 = piece01/02/03 destruct02,
state 3 = piece01 destruct03 + its two bridging columns (state 1) placed at the ends. Flat colours by texture type; read-only.
usage: KIT=<kit> python cit_etats.py"""
import sys, os, math
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector, Matrix
sys.path.insert(0, '/root/w/geo/kit2'); import kit2_cfg as CF
W = '/root/w/geo/kit2'; K = CF.KEY; L = f'{W}/livraison_murs'; HL = CF.CFG['half']; fam, suf = CF.fam_suf(K)
OPTS = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
def flat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = 1; return m
def load(path, M=None):
    root, _ = import_rmv2.import_file(bpy.context, path, OPTS); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render = True
    for o in lods[0].objects:
        t = [s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear()
        o.data.materials.append(MAT['bois' if 'BOIS' in t else 'pierre' if 'stonewall' in t else 'chemin' if 'walkway' in t else 'cassure' if 'damage' in t else 'gravats'])
        if M is not None: o.data.transform(M)
for etat in ('destruct02', 'destruct03'):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    MAT = dict(pierre=flat('p', (0.62, 0.58, 0.5, 1)), chemin=flat('c', (0.55, 0.53, 0.5, 1)), cassure=flat('k', (0.42, 0.36, 0.28, 1)), gravats=flat('g', (0.5, 0.45, 0.37, 1)), bois=flat('b', (0.3, 0.2, 0.1, 1)))
    if etat == 'destruct02':
        for pc in ('piece01', 'piece02', 'piece03'): load(f'{L}/{K}/{K}_{pc}_destruct02.rigid_model_v2')
    else:
        load(f'{L}/{K}/{K}_piece01_destruct03.rigid_model_v2')
        r = f'{fam}_bridgingcolumn{suf}_right'; l = f'{fam}_bridgingcolumn{suf}_left'
        load(f'{L}/colonnes/{r}/{r}_piece01_destruct01.rigid_model_v2', Matrix.Translation((HL, 0, 0)))
        load(f'{L}/colonnes/{l}/{l}_piece01_destruct01.rigid_model_v2', Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((HL, 0, 0)))
    gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go); gm.materials.append(flat('sol', (0.33, 0.29, 0.22, 1)))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.render.resolution_x = 1050; sc.render.resolution_y = 600
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1000
    d = HL * 1.9; VW = (('ext', (d * 0.75, d * 1.3, 15), (0, 2, 7), 200), ('cour', (-d * 0.75, -d * 1.3, 17), (0, -3, 7), 20))
    if CF.CFG.get('cit_L'): VW = (('ext', (50, 46, 22), (6, -4, 7), 235), ('cour', (-30, -52, 24), (4, -8, 7), 20))
    for nm, pos, tgt, saz in VW:
        cam.location = pos; cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (math.radians(52), 0, math.radians(saz))
        sc.render.filepath = f'{W}/r_{CF.R}{etat}_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

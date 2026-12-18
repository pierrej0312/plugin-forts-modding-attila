# -*- coding: utf-8 -*-
"""Assembly render of several rebuilt citadel buildings at their place (render help only, nothing is saved or delivered).
Each building is appended from its dirty blend file and moved by its pose: world origin (x, z) and angle of its game frame (see docs 23x).
A grey prism can stand for a building that is not rebuilt yet (footprint read in its draft tech, height given).
A wall can be shown in its destroyed state (delivery files: piece01 destruct03 + its two bridging columns), in flat colours.
usage: python cit_ensemble.py -- <name> (edit SCENES below)"""
import sys, os, math, json
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector, Matrix
sys.path.insert(0, '/root/w'); import cs2rw
W = '/root/w/geo/kit2'; NAME = sys.argv[sys.argv.index('--') + 1]; P = 'jerusalem_citadel_fort_'
PT = json.load(open('/root/w/cit/destr/final/table_de_pose.json'))
POSE = {'m6a': ('citadel_m6a2_sale.blend', (-4.5, -124.49), 0.0), 'm6b': ('citadel_m6b2_sale.blend', (-9.3, -96.75), 270.0), 'm6c': ('citadel_m6c2_sale.blend', (-9.3, -75.5), 270.0),
        't4_minaret': ('citadel_t4m2_sale.blend', (21.0, -126.0), 0.0), 'bastion': ('citadel_bastion2_sale.blend', (20.5, -100.5), 0.0)}
SCENES = {'bastion': dict(parts=['m6a', 'm6b', 'm6c', 't4_minaret', 'bastion'], blocks=[], centre=(6.0, -100.0),
                          views=(('ouest', (-75, 8, 38), (0, 0, 10), 280), ('sud_ouest', (-62, -62, 40), (0, 0, 10), 215), ('dessus', (-10, -6, 120), (0, 0, 10), 215), ('nord_ouest', (-58, 62, 38), (0, 0, 10), 330), ('rampe', (-52, -22, 22), (-4, 4, 8), 250), ('rampe_haut', (-30, 26, 44), (-6, 4, 6), 300), ('trou', (-22, -6, 46), (4, -17, 15), 215), ('est', (62, 20, 44), (4, 0, 12), 60), ('pied_t4', (-14, -50, 10), (2, -26, 3), 215), ('pied_t4_large', (-30, -62, 26), (4, -22, 8), 215)))}
# 8 Dec: every rebuilt building, poses of cit_plan_logique.py (origin in the draft frame + angle of the game x axis)
_NEW = {'m1': ((1.55, 0.5), 90.0), 'm3a': ((1.7, -0.175), 90.0), 'm3b': ((7.7, 0.0), 90.0), 'e2': ((2.9, 0.0), 90.0), 't1': ((-5.55, -1.63), 26.58), 't2': ((0, 0), 0), 't3': ((0, 0), 0), 't6': ((1.81, -1.15), 238.83), 'm10b': ((-10.646, 2.450), 204.8), 'm10': ((-1.421, 3.195), 204.8), 'm7': ((4.320, -0.077), 280.224), 'e1': ((-4.47, -0.225), 270.0), 'm12': ((0, 0), 0), 'massif': ((0, 0), 0), 'p1': ((0.050, 0.154), 90.0)}
for _k, (_o, _a) in _NEW.items(): POSE[_k] = ('citadel_%s2_sale.blend' % _k, (PT[P + _k]['x'] + _o[0], PT[P + _k]['z'] + _o[1]), _a)
POSE['m4'] = ('citadel_m42_sale.blend', (44.0, -103.35), 0.0)
POSE['p2'] = ('straight_arches2_sale.blend', (10.0 - 0.167 - 0.006, -29.5 - 0.074 - 0.100), 267.3)          # 15 Dec evening (author): the place of p2 is taken by the KIT wall jerusalem_fort_straight_arches, same module of 20 m, same pose; the gate is in the massif. The slot keeps the name p2 in the dirt tools (its mask there = the kit mask, FIXED). Before: ('citadel_p12_sale.blend', ...)   #          # p2 = the model of p1 (cit_portes.py), kit origin and angle of doc 23s, moved 0.1 m along the axis of m7 on 14 Dec (wedge crack m7 / p2, doc 23v)
POSE['p2'] = (POSE['p2'][0], (12.073, -29.526), 280.224); [POSE.__setitem__(_k, (POSE[_k][0], (POSE[_k][1][0] + 11.0, POSE[_k][1][1]), POSE[_k][2])) for _k in ('m6a', 'm6b', 'm6c', 'bastion', 'e1', 't4_minaret')]; POSE['m4'] = (POSE['m4'][0], (49.5, -103.35), 0.0); POSE['coin_m7_sud'] = ('citadel_coin7s2_sale.blend', (25.0, -66.4), 0.0); POSE['coin_m7_nord'] = ('citadel_coin7n2_sale.blend', (20.2, -19.0), 0.0)      # 18 Dec (author, doc 32): south-west block 11 m east, m4 shortened from the west (36.7 -> 25.7 m). t4 +9 m north and m7: not yet ; p2 turned about its north end (10.298, -19.685) in line with m7; p2 turned about its north end (10.298, -19.685), in line with m7 (one line massif -> m6c); fixed filling blocks at the ends of the p2-m7 line (cit_coin.py)
_V = os.environ.get('VUE_LIBRE')          # "name:px,pz,py:tx,tz,ty:sun" separated by ';' (world x east, z north, height)
SCENES['tout'] = dict(parts=os.environ['PARTS'].split(',') if os.environ.get('PARTS') else list(POSE), blocks=[], centre=(40.0, -45.0), views=tuple((q.split(':')[0], tuple(float(c) - (40.0, -45.0, 0)[i] for i, c in enumerate(q.split(':')[1].split(','))), tuple(float(c) - (40.0, -45.0, 0)[i] for i, c in enumerate(q.split(':')[2].split(','))), float(q.split(':')[3])) for q in _V.split(';')) if _V else (('dessus', (0, -1, 260), (0, 0, 0), 215),))
SC = SCENES[NAME]; CX, CZ = SC['centre']; DESTR = os.environ.get('DETRUIT', '').split(',') if os.environ.get('DETRUIT') else []
def M(org, ang): return Matrix.Translation((-(org[0] - CX), -(org[1] - CZ), 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')      # Blender frame of a building (X = -x, Y = -z) -> scene (X = -(world x - cx), Y = -(world z - cz))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def flat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = 1; return m
MAT = dict(pierre=flat('p', (0.62, 0.58, 0.5, 1)), chemin=flat('c', (0.55, 0.53, 0.5, 1)), cassure=flat('k', (0.42, 0.36, 0.28, 1)), gravats=flat('g', (0.5, 0.45, 0.37, 1)), bois=flat('b', (0.3, 0.2, 0.1, 1)), bloc=flat('bloc', (0.45, 0.5, 0.6, 1)))
OPTS = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
def load_rmv2(path, Mx):
    root, _ = import_rmv2.import_file(bpy.context, path, OPTS); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render = True
    for o in lods[0].objects:
        t = [s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear()
        o.data.materials.append(MAT['bois' if 'BOIS' in t else 'pierre' if 'stonewall' in t or 'stones' in t else 'chemin' if 'walkway' in t or 'floor' in t else 'cassure' if 'damage' in t else 'gravats'])
        o.data.transform(Mx)
for k in SC['parts']:
    fb, org, ang = POSE[k]; Mx = M(org, ang)
    if k in DESTR:
        K = P + k; L = f'{W}/livraison_murs'; HL = 11.0
        load_rmv2(f'{L}/{K}/{K}_piece01_destruct03.rigid_model_v2', Mx)
        r = f'{P}bridgingcolumn_{k}_right'; l = f'{P}bridgingcolumn_{k}_left'
        load_rmv2(f'{L}/colonnes/{r}/{r}_piece01_destruct01.rigid_model_v2', Mx @ Matrix.Translation((HL, 0, 0)))
        load_rmv2(f'{L}/colonnes/{l}/{l}_piece01_destruct01.rigid_model_v2', Mx @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((HL, 0, 0)))
        continue
    with bpy.data.libraries.load(f'{W}/{fb}') as (src, dst): dst.objects = list(src.objects)
    for o in dst.objects:
        if o is not None and o.type == 'MESH': sc.collection.objects.link(o); o.matrix_world = Mx @ o.matrix_world
for k, hgt in SC.get('blocks', []):
    K = P + k; d = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read()); px, pz = PT[K]['x'], PT[K]['z']
    hl = next(l for l in d['pieces'][0]['destructs'][0]['lines'] if l['type'] == 5); pts = [(-(v[0] + px - CX), -(v[2] + pz - CZ)) for v in hl['verts']]; n = len(pts)
    me = bpy.data.meshes.new('bloc'); me.from_pydata([(x, y, 0) for x, y in pts] + [(x, y, hgt) for x, y in pts], [], [list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    o = bpy.data.objects.new('bloc_' + k, me); sc.collection.objects.link(o); me.materials.append(MAT['bloc'])
gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go); gm.materials.append(flat('sol', (0.33, 0.29, 0.22, 1)))
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 24)); sc.cycles.device = 'CPU'; sc.render.resolution_x = 1500; sc.render.resolution_y = 950; sc.render.resolution_percentage = int(os.environ.get('PCT', 70))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1000
suf = '_detruit' if DESTR else ''
for nm, pos, tgt, saz in SC['views']:
    if os.environ.get('VUES') and nm not in os.environ['VUES'].split(','): continue
    # view positions are given in world-like terms (x east, z north, height): scene X = -x, Y = -z
    cam.location = (-pos[0], -pos[1], pos[2]); t = Vector((-tgt[0], -tgt[1], tgt[2])); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (math.radians(52), 0, math.radians(saz))
    sc.render.filepath = f"{W}/r_ensemble_{os.environ.get('NOM', NAME)}{suf}_{nm}.png"; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

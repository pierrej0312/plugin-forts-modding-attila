# -*- coding: utf-8 -*-
"""Frame-by-frame check of a building animation (wall collapse, joint end, door leaves).
Imports the animated model and its .anim clip, steps through EVERY frame and measures each animated piece:
  - pop        : one frame moves far more than the frames before and after explain (teleport)
  - faster than gravity : downward speed gained in one frame above 2.5 g
  - rebound    : height regained after the lowest point (bounce); rises above start = the piece flies up
  - dips below rest : the piece goes lower than where it ends by more than 0.5 m (passes through the ground or rubble)
  - end height : lowest point of the piece on the last frame (below ground / left hanging in the air)
  - late       : the piece is still moving in the last 3 frames (the next state would pop)
  - turn       : largest rotation in one frame; above 60 degrees while in view it reads as a jump (vanilla maximum measured: 54)
  - end fit    : on the last frame, largest distance from any vertex of a piece still in view to the next state's model
  - dead tail  : seconds at the end of the clip where nothing moves any more
  - frozen     : an animated piece that never moves (should be static, costs for nothing)
  - together   : share of the pieces that start to move within the same 2 frames (reads as a rigid drop)
  - end_gap    : distance between the last frame and the next state's static model, when that model is given
Writes a JSON report and prints a summary. With env SHEET=<png> it also renders one small image every STEP frames (default 10)
into a contact sheet (SIDE=1 or -1 chooses the face seen). Read-only on the inputs.

usage : python anim_frames.py -- <anim_model.rigid_model_v2> <clip.anim> [<next_state.rigid_model_v2>] [<report.json>]
Needs Blender's Python with the rmv2 import add-on on sys.path (set RMV2_ADDON to its folder)."""
import sys, os, json, math
ADD = os.environ.get('RMV2_ADDON', '/root/w/rmv2_anim_blender_import_export-1.22.4'); sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OPTS = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
MODEL, CLIP = args[0], args[1]; NEXT = next((a for a in args[2:] if a.endswith('.rigid_model_v2')), None); OUT = next((a for a in args[2:] if a.endswith('.json')), None)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
root, _ = import_rmv2.import_file(bpy.context, MODEL, OPTS)
lod0 = sorted([c for c in root.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)[0]
meshes = [o for o in lod0.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(False)
for o in meshes: o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
import_anim.import_file(bpy.context, CLIP, {'global_scale': 1.0})
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
act = arm.animation_data.action if arm and arm.animation_data else None
f0, f1 = (int(act.frame_range[0]), int(act.frame_range[1])) if act else (sc.frame_start, sc.frame_end)
fps = sc.render.fps / max(sc.render.fps_base, 1e-6)
nxt = None
if NEXT:
    r2, _ = import_rmv2.import_file(bpy.context, NEXT, OPTS); l2 = sorted([c for c in r2.children if hasattr(c, 'rmv2')], key=lambda c: c.rmv2.camera_distance)[0]
    V = []; T = []
    for o in l2.objects:
        if o.type != 'MESH': continue
        b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles(); T += [tuple(b + i for i in t.vertices) for t in o.data.loop_triangles]
    nxt = BVHTree.FromPolygons(V, T) if T else None
track = {o.name: [] for o in meshes}; low = {o.name: [] for o in meshes}; size = {}
axe = {}; dirs = {o.name: [] for o in meshes}; last = {}
for f in range(f0, f1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices)
        if n == 0: e.to_mesh_clear(); continue
        xs = [e.matrix_world @ v.co for v in me.vertices]; c = sum(xs, Vector()) / n
        if o.name not in size: size[o.name] = max(max(p[i] for p in xs) - min(p[i] for p in xs) for i in range(3))
        if o.name not in axe:                                # deux sommets eloignes : leur vecteur donne l'orientation du morceau
            i0 = 0; i1 = max(range(n), key=lambda i: (xs[i] - xs[0]).length_squared); i2 = max(range(n), key=lambda i: (xs[i] - xs[i1]).length_squared); axe[o.name] = (i1, i2)
        i1, i2 = axe[o.name]; dirs[o.name].append((xs[i2] - xs[i1]).normalized() if (xs[i2] - xs[i1]).length > 1e-6 else Vector((1, 0, 0)))
        if f == f1: last[o.name] = xs
        track[o.name].append(c); low[o.name].append(min(p.z for p in xs)); e.to_mesh_clear()
N = f1 - f0 + 1; rep = dict(model=os.path.basename(MODEL), clip=os.path.basename(CLIP), frames=N, fps=round(fps, 2), seconds=round(N / fps, 2), meshes=len(meshes)); P = []; starts = []; ends = []
G = 9.81 / fps / fps                                   # gravity, metres per frame squared
for name, tr in track.items():
    if len(tr) < 2: continue
    d = [(tr[i + 1] - tr[i]).length for i in range(len(tr) - 1)]; total = sum(d); s = size.get(name, 1.0)
    p = dict(piece=name, size_m=round(s, 2), travel_m=round(total, 2))
    if total < 0.02: p['frozen'] = True; P.append(p); continue
    st = next(i for i, x in enumerate(d) if x > 0.005); en = max(i for i, x in enumerate(d) if x > 0.005) + 1
    starts.append(st); ends.append(en); p['start_frame'] = f0 + st; p['rest_frame'] = f0 + en
    # pop: one frame moves far more than the frames around it explain (teleport), not an impact or a fall
    pops = [f0 + i + 1 for i in range(1, len(d) - 1) if d[i] > 3 * max(d[i - 1], d[i + 1]) + 0.3]
    if pops: p['pop_frames'] = pops[:6]
    # fall faster than gravity allows: downward speed gained in one frame above 2.5 g
    fast = [f0 + i + 1 for i in range(1, len(tr) - 1) if (tr[i].z - tr[i + 1].z) - (tr[i - 1].z - tr[i].z) > 2.5 * G + 0.02]
    if fast: p['faster_than_gravity_frames'] = fast[:6]
    # rebound: height regained after the lowest point reached so far (a bounce); above the start height = flying up
    lo = tr[st].z; reb = 0.0
    for i in range(st + 1, len(tr)):
        if tr[i].z < lo: lo = tr[i].z
        else: reb = max(reb, tr[i].z - lo)
    p['rebound_m'] = round(reb, 2)
    if max(c.z for c in tr) - tr[0].z > 0.3: p['rises_above_start_m'] = round(max(c.z for c in tr) - tr[0].z, 2)
    lz = low[name]
    p['lowest_point_end_m'] = round(lz[-1], 2)
    dip = min(lz) - lz[-1]
    if dip < -0.5: p['dips_below_rest_m'] = round(dip, 2)
    tail = sum(d[-3:])
    if tail > 0.05: p['late_motion_m'] = round(tail, 3)
    dd = dirs[name]; turn = [math.degrees(dd[i].angle(dd[i + 1], 0.0)) for i in range(len(dd) - 1)]
    p['max_turn_deg'] = round(max(turn), 1) if turn else 0.0
    # un tour brusque ne compte que s'il est en vue (point bas au-dessus de -1 m)
    big = [f0 + i + 1 for i, a_ in enumerate(turn) if a_ > 60.0 and low[name][i + 1] > -1.0]
    if big: p['turn_over_60deg_frames'] = big[:6]
    if nxt:
        hit = nxt.find_nearest(tr[-1]); p['end_gap_m'] = round(hit[3], 2) if hit and hit[3] is not None else None
        # ecart de TOUS les sommets a l'etat suivant sur la derniere image (le centre seul trompe sur une piece creuse) ; sans objet si le morceau a disparu sous le sol
        if low[name][-1] > -3.0 and name in last:
            step = max(1, len(last[name]) // 400); p['end_fit_max_m'] = round(max(nxt.find_nearest(q)[3] for q in last[name][::step]), 2)
    P.append(p)
moving = [p for p in P if not p.get('frozen')]
rep['animated_pieces'] = len(moving); rep['frozen_pieces'] = len(P) - len(moving)
if starts:
    from collections import Counter
    c = Counter(starts); best = max(c[k] + c.get(k + 1, 0) for k in c); rep['start_together_share'] = round(best / len(starts), 2); rep['start_spread_frames'] = max(starts) - min(starts)
if ends: rep['last_motion_frame'] = f0 + max(ends); rep['dead_tail_seconds'] = round((N - max(ends)) / fps, 2)
KEYS = ('pop_frames', 'turn_over_60deg_frames', 'faster_than_gravity_frames', 'rises_above_start_m', 'dips_below_rest_m', 'late_motion_m')
for k in KEYS: rep['pieces_with_' + k] = sum(1 for p in moving if k in p)
rep['pieces_rebound_over_1m'] = sum(1 for p in moving if p['rebound_m'] > 1.0)
rep['max_rebound_m'] = max([p['rebound_m'] for p in moving] or [0])
rep['pieces_ending_below_ground_0.5m'] = sum(1 for p in moving if p['lowest_point_end_m'] < -0.5)
rep['pieces_ending_above_3m'] = sum(1 for p in moving if p['lowest_point_end_m'] > 3.0)
if nxt: rep['pieces_ending_over_0.5m_from_next_state'] = sum(1 for p in moving if (p.get('end_gap_m') or 0) > 0.5)
if nxt:
    vis = [p for p in moving if 'end_fit_max_m' in p]; rep['pieces_in_view_on_last_frame'] = len(vis); rep['pieces_in_view_not_on_next_state_0.5m'] = sum(1 for p in vis if p['end_fit_max_m'] > 0.5); rep['worst_end_fit_m'] = max([p['end_fit_max_m'] for p in vis] or [0])
rep['pieces'] = P
if os.environ.get("TRACK"):
    for n in os.environ["TRACK"].split(","): print(n, [(round(c.x, 2), round(c.y, 2), round(c.z, 2)) for c in track[n][::5]])
print(json.dumps({k: v for k, v in rep.items() if k != 'pieces'}, indent=1))
for p in moving:
    bad = {k: p[k] for k in KEYS if k in p}
    if p['rebound_m'] > 1.0: bad['rebound_m'] = p['rebound_m']
    if p['lowest_point_end_m'] < -0.5 or p['lowest_point_end_m'] > 3.0: bad['lowest_point_end_m'] = p['lowest_point_end_m']
    if bad: print('  ', p['piece'], bad)
SHEET = os.environ.get('SHEET')
if SHEET:                                               # contact sheet: one small render every STEP frames, for the eye
    STEP = int(os.environ.get('STEP', '10')); tmp = os.path.splitext(SHEET)[0] + '_frames'; os.makedirs(tmp, exist_ok=True)
    pts = [c for tr in track.values() for c in tr[:1]]; cx = sum(p.x for p in pts) / len(pts); cy = sum(p.y for p in pts) / len(pts)
    ext = max(max(p.x for p in pts) - min(p.x for p in pts), 16.0); side = float(os.environ.get('SIDE', '1'))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (cx + ext * 0.9, cy + side * ext * 1.5, 14.0); cam.data.lens = 28
    tgt = Vector((cx, cy, 6.0))
    if os.environ.get('CAM'):          # CAM="x,y,z,tx,ty,tz" (Blender) : camera et cible imposees
        q = [float(v) for v in os.environ['CAM'].split(',')]; cam.location = q[:3]; tgt = Vector(q[3:6])
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.9, 0.2, 0.6 * side); sun.data.energy = 3
    gm = bpy.data.meshes.new('g'); gm.from_pydata([(cx - 80, cy - 80, 0), (cx + 80, cy - 80, 0), (cx + 80, cy + 80, 0), (cx - 80, cy + 80, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', gm))
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.6, 0.65, 0.7)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in meshes and o.name != 'g': o.hide_render = True
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 400, 250
    TEX = os.environ.get('TEX')          # TEX=<folder of the atlas .png files>: every mesh gets its atlas (read from its texture path); without it, clay override
    if TEX:
        NAMES = (('walkway_BOIS', 'bois_atlas'), ('bois_atlas', 'bois_atlas'), ('stonewall', 'pierre_atlas'), ('pierre_atlas', 'pierre_atlas'), ('walkway', 'chemin_atlas'), ('chemin_atlas', 'chemin_atlas'),
                 ('damage_bricks', 'cassure'), ('cassure', 'cassure'), ('wall_rubble', 'gravats'), ('gravats', 'gravats'), ('vantaux', 'vantaux_atlas'), ('calques', 'calques'))
        mats = {}
        for o in meshes:
            d = next((t.path for t in o.rmv2.textures if t.path and 'diffuse' in t.path), ''); key = next((v for k, v in NAMES if k in d), 'pierre_atlas')
            if key not in mats:
                m = bpy.data.materials.new('atlas_' + key); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.9
                ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{TEX}/jerusalem_citadel_{key}_diffuse.png'); nt.links.new(ti.outputs['Color'], bs.inputs['Base Color']); mats[key] = m
            o.data.materials.clear(); o.data.materials.append(mats[key])
        gmat = bpy.data.materials.new('ground'); gmat.diffuse_color = (0.33, 0.29, 0.22, 1); gmat.use_nodes = True; gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(gmat)
        sc.cycles.samples = 12; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    else:
        clay = bpy.data.materials.new('clay'); clay.diffuse_color = (0.7, 0.62, 0.5, 1); bpy.context.view_layer.material_override = clay
    fr = list(range(f0, f1 + 1, STEP)); files = []
    for f in fr:
        sc.frame_set(f); sc.render.filepath = '%s/f%04d.png' % (tmp, f); bpy.ops.render.render(write_still=True); files.append(sc.render.filepath)
    from PIL import Image, ImageDraw
    cols = 6; rows = -(-len(files) // cols); sheet = Image.new('RGB', (cols * 400, rows * 250), 'black'); dr = ImageDraw.Draw(sheet)
    for i, fn in enumerate(files):
        x, y = (i % cols) * 400, (i // cols) * 250; sheet.paste(Image.open(fn).convert('RGB'), (x, y)); dr.text((x + 6, y + 4), 'frame %d  %.2f s' % (fr[i], (fr[i] - f0) / fps), fill='white')
    sheet.save(SHEET); print('sheet', SHEET, len(files), 'frames')
if OUT: json.dump(rep, open(OUT, 'w'), indent=1)
os._exit(0)

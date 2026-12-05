# -*- coding: utf-8 -*-
"""Broken gate leaves (author decision of 5 Dec 2026: gate bodies and towers have no destruction state, the leaves do).
Input: the piece02 leaves of a rebuilt gate (KIT=gateway | gate_damascus | ...), object `piece02_vantaux` with vertex groups
vantail_gauche / vantail_droit / barre. Output, in the gate's test folder:
  <key>_piece02_destruct01_anim.rigid_model_v2 + .anim : the ram breaks the gate (one bone per leaf, one for the bar);
  <key>_piece02_destruct02.rigid_model_v2             : broken state = last frame of the clip (no pop at the state change).
Design: the bar snaps and drops; one leaf bursts open inward on its hinges, rebounds and stays hanging open; the other is torn off,
falls flat inward and slides. Frame: game (x, y up, z depth, city = +z); Blender X = -x, Y = -z, Z = y. Not tested in game."""
import sys, os, json, math
sys.path.insert(0, '/root/w'); sys.argv = sys.argv[:1]
import kit_destruction as KD
sys.path.insert(0, '/root/w/geo/kit2'); import kit2_cfg as CF, bois_anim as BA
import bpy, bmesh
from mathutils import Matrix, Vector
KEY = CF.KEY; O = f"{CF.W}/jeu_test_{KEY.replace('jerusalem_fort_', '')}/{KEY}"; os.makedirs(O, exist_ok=True)
OLD = '/root/w/out/jerusalem_wall_tower/jerusalem_wall_tower_piece01_destruct01.rigid_model_v2'
bpy.ops.wm.open_mainfile(filepath=CF.SALE)
troot, tobjs = KD.import_intact(OLD); tvan = next(o for o in tobjs if any('stonewall' in t.path for t in o.rmv2.textures))
for t in tvan.rmv2.textures:
    if t.path: t.path = t.path.replace('eastern_fort_stonewall_atlas', 'jerusalem_citadel_vantaux_atlas')
src = bpy.data.objects['piece02_vantaux']; gi = {g.index: g.name.split('.')[0] for g in src.vertex_groups}
def part(nom):
    bm = bmesh.new(); bm.from_mesh(src.data); bm.transform(src.matrix_world); dl = bm.verts.layers.deform.active
    keep = {v for v in bm.verts if any(gi.get(k) == nom for k in v[dl].keys())}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in keep for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new('vantaux_' + nom); bm.to_mesh(me); bm.free()
    for m in src.data.materials: me.materials.append(m)
    o = bpy.data.objects.new('vantaux_' + nom, me); bpy.context.scene.collection.objects.link(o); return [(o, tvan)]
G, D, B = part('vantail_gauche'), part('vantail_droit'), part('barre')
N = BA.N; FPS = BA.FPS; Ry = BA.Ry; Rx = BA.Rx
def bornes(objs):
    p = BA.pts_jeu(objs); return [(min(q[i] for q in p), max(q[i] for q in p)) for i in range(3)]
def ouvre(objs, f0):
    """leaf that bursts open inward on its hinges (vertical axis at its outer edge), overshoots, rebounds and stays, sagging a little"""
    (x0, x1), (y0, y1), (z0, z1) = bornes(objs); xh = x0 if abs(x0) > abs(x1) else x1; P = Vector((xh, 0.0, z1)); sg = 1.0 if xh > 0 else -1.0; out = []
    for f in range(N):
        t = max(0.0, (f - f0) / FPS)
        t = t * min(1.0, t / 0.15)                                                              # 5 Dec (animation review v9): three frames of ease-in (the leaf went from 0 to 17 m/s in one frame)
        a = 78.0 * (1.0 - math.exp(-5.0 * t) * math.cos(7.0 * t)) if t > 0 else 0.0            # damped swing around 78 degrees, peak under 90 (the passage wall is at the hinge)
        R = Ry(math.radians(sg * a)) @ BA.Rz(math.radians(sg * 3.0 * min(1.0, t / 0.8)))     # sags on its lower hinge
        R_, t_ = BA.autour(R, P); out.append(BA.vers_blender(R_, t_))
    return out
def arrache(objs, f0):
    """leaf torn off: pushed inward, falls flat on the ground (rotation about its bottom edge), short slide, stops"""
    (x0, x1), (y0, y1), (z0, z1) = bornes(objs); P = Vector(((x0 + x1) / 2, y0, z1)); ep = z1 - z0; out = []; T = 1.35
    for f in range(N):
        t = max(0.0, (f - f0) / FPS); u = min(1.0, t / T)
        a = 90.0 * u * u * (1.0 + 0.0) if u < 1.0 else 90.0 - 4.0 * math.exp(-6.0 * (t - T)) * abs(math.sin(10.0 * (t - T)))      # accelerates, lands, small rebound
        gl = 0.9 * (1.0 - math.exp(-3.0 * max(0.0, t - 0.15)))                                 # slides 0.9 m inward
        enf = 0.58 * min(1.0, max(0.0, (t - T - 0.5) / 1.2)) ** 2 * (3 - 2 * min(1.0, max(0.0, (t - T - 0.5) / 1.2)))      # 5 Dec (animation review v9): the flat leaf was a 0.8 m slab over half the passage; it settles until 0.22 m shows
        R_, t_ = BA.autour(Rx(math.radians(a)), P); out.append(BA.vers_blender(R_, t_ + Vector((0.0, 0.02 * u - enf, gl))))
    return out
cust = [(G, ouvre(G, 6)), (D, arrache(D, 4)), (B, BA.tournoie(B, 3, (0.3, 0.0, 1.6), math.radians(35.0), 0.6, sol=0.05))]
# rotation test: the opened leaf must end on the city side (z greater than at rest), the torn one must lie flat
def fin(objs, M): return [BA.b2g(M @ v.co) for o, _ in objs for v in o.data.vertices]
pG = fin(G, cust[0][1][-1]); pD = fin(D, cust[1][1][-1]); z_rest = bornes(G)[2]
rep = dict(key=KEY, leaf_open_z=[round(min(p.z for p in pG), 2), round(max(p.z for p in pG), 2)], rest_z=[round(z_rest[0], 2), round(z_rest[1], 2)],
           leaf_torn_height=[round(min(p.y for p in pD), 2), round(max(p.y for p in pD), 2)], leaf_torn_z=[round(min(p.z for p in pD), 2), round(max(p.z for p in pD), 2)])
assert rep['leaf_open_z'][1] > z_rest[1] + 3.0, ('the opened leaf does not swing toward the city', rep)
rep['leaf_open_x'] = [round(min(p.x for p in pG), 2), round(max(p.x for p in pG), 2)]
assert max(abs(v) for v in rep['leaf_open_x']) <= 4.52, ('the opened leaf enters the passage wall', rep)
assert rep['leaf_torn_height'][1] < 1.5, ('the torn leaf does not lie flat', rep)
stem = f'{O}/{KEY}_piece02'
n, _, _ = KD.export_anim_model(stem + '_destruct01_anim.rigid_model_v2', stem + '_destruct01_anim.anim', [], troot, tvan, [], 7, customs=cust)
KD.export_static(stem + '_destruct02.rigid_model_v2', list(KD.export_anim_model.fallen_customs), troot, 'piece02_destruct02', lods=False)
rep['files'] = [os.path.basename(stem + s) for s in ('_destruct01_anim.rigid_model_v2', '_destruct01_anim.anim', '_destruct02.rigid_model_v2')]
json.dump(rep, open(f'{O}/vantaux_casses_report.json', 'w'), indent=1); print('VANTAUX', rep)
if os.environ.get('RENDER'):
    # contact sheet of the clip (render aid only, nothing is added to the delivered files): RENDER="x,y,z,tx,ty,tz" in Blender coordinates
    from PIL import Image
    sc = bpy.context.scene; src.hide_render = True
    for o in list(troot.children_recursive) + [troot]: o.hide_render = True
    for o in bpy.data.objects:
        if o.name.endswith('_tombe'): o.hide_render = True
    keep = set(bpy.data.collections[CF.COLL].all_objects) | {o for objs, _ in cust for o, _ in objs}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in keep: o.hide_render = True
    src.hide_render = True
    gm = bpy.data.meshes.new('ground'); gm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('ground', gm); sc.collection.objects.link(go)
    sm = bpy.data.materials.new('ground'); sm.use_nodes = True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(sm)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.render.resolution_x = 750; sc.render.resolution_y = 520; sc.render.resolution_percentage = 100
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.5; sun.rotation_euler = (math.radians(52), 0, math.radians(20))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 28; cam.data.clip_start = 0.05
    c = [float(v) for v in os.environ['RENDER'].split(',')]; cam.location = c[:3]; cam.rotation_euler = (Vector(c[3:]) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    frames = [0, 5, 9, 14, 20, 28, 40, N - 1]; ims = []
    for f in frames:
        for objs, mats in cust:
            for o, _ in objs: o.matrix_world = mats[f]
        sc.render.filepath = f'/tmp/audit/vc_{KEY}_{f:03d}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(sc.render.filepath).convert('RGB'))
    sh = Image.new('RGB', (750 * 4, 520 * 2))
    for i, im in enumerate(ims): sh.paste(im, (750 * (i % 4), 520 * (i // 4)))
    out = f"{CF.W}/planche_vantaux_casses_{KEY.replace('jerusalem_fort_', '')}_{os.environ.get('SIDE', 'ville')}.png"; sh.save(out); print('SHEET', out, frames)
sys.stdout.flush(); os._exit(0)

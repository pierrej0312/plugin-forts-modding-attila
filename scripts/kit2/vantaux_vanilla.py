# -*- coding: utf-8 -*-
"""Broken gate leaves, COPIED FROM VANILLA (author, 9 Dec 2026 06:55: 'Regarde plutot l'animation du vanilla et reproduit l'animation a notre porte').
Reference measured: eastern_fort_gateway_e_piece02_destruct01_gate_closed_destruct_anim (.rigid_model_v2 + .anim), dumped by tools in /tmp/van (dump.py) to
vanilla_gate_closed_destruct.json: 167 frames at 20 fps, 19 bones, 29 meshes, 856 triangles. Each leaf is ONE rigid body on its hinge (thrown open to 84 degrees in
6 frames, swings back shut, then opens slowly to 87 degrees by frame 114); 23 pieces of wood (17 trajectories) leave a hole around the meeting edge between
2 and 4.4 m, fly towards the city at 2 to 19 m/s and FALL THROUGH THE GROUND (no collision; under ground between frames 13 and 29).
This script cuts the same hole in our leaves and gives every piece the trajectory of the nearest vanilla piece, and each leaf the vanilla angle curve. No physics.
Output (vanilla names): <key>_piece02_destruct01_gate_closed_destruct_anim.rigid_model_v2 + .anim, <key>_piece02_destruct02_gate_closed.rigid_model_v2. Not tested in game."""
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

N = BA.N; FPS = BA.FPS; import random; rnd = random.Random(1212 + sum(map(ord, KEY)))
def bb(o):
    c = [v.co for v in o.data.vertices]; return [(min(q[i] for q in c), max(q[i] for q in c)) for i in range(3)]
def coupe(bm, co, no, garde_plus):
    """keeps the side of the plane (co, no) the normal points to (garde_plus) or the other one; the cut section is closed with faces that take the material
    and a UV of the face they touch (streaks of the same wood)"""
    r = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=co, plane_no=no, clear_outer=not garde_plus, clear_inner=garde_plus)
    no = Vector(no).normalized(); co = Vector(co)
    ed = [e for e in bm.edges if e.is_boundary and all(abs((v.co - co).dot(no)) < 1e-4 for v in e.verts)]
    if not ed: return
    old = set(bm.faces); bmesh.ops.holes_fill(bm, edges=ed, sides=0); uvs = [bm.loops.layers.uv[i] for i in range(len(bm.loops.layers.uv))]
    for f in bm.faces:
        if f in old: continue
        for lp in f.loops:
            ref = next((l2 for l2 in lp.vert.link_loops if l2.face in old), None)
            if ref is None: continue
            f.material_index = ref.face.material_index
            for u in uvs: lp[u].uv = ref[u].uv
def morceau(src_o, plans, nom):
    bm = bmesh.new(); bm.from_mesh(src_o.data)
    for co, no, plus in plans:
        coupe(bm, co, no, plus)
        if not bm.faces: break
    if len(bm.faces) < 4: bm.free(); return None
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in src_o.data.materials: me.materials.append(m)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
def joint(objs, nom):
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in objs[0].data.materials: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
VAN = json.load(open(os.environ.get('VANILLA', '/root/w/geo/kit2/vanilla_gate_closed_destruct.json'))); NV = VAN['frames']
cust = []; rep = dict(key=KEY, vanilla_frames=NV, leaves=[], debris=[]); DEB = []; sc = bpy.context.scene
HOLE = ((0.7, 1.5, 0.25, 1, 1), (1.5, 2.2, 0.6, 1, 2), (2.2, 3.0, 1.05, 2, 2), (3.0, 3.8, 1.2, 2, 2), (3.8, 4.6, 0.8, 1, 2), (4.6, 5.3, 0.45, 1, 2), (5.3, 5.9, 0.2, 1, 1))          # rows of the hole: z0, z1, width from the meeting edge, columns, layers. Shape measured on vanilla: a tall splintered tear along the meeting edge (inner parts of the vanilla leaf: 1.36 x 5.27 m and 1.09 x 2.73 m), widest around 3 m
ob = B[0][0]; (BX0, BX1), (BY0, BY1), (BZ0, BZ1) = bb(ob); bzm = 0.5 * (BZ0 + BZ1); BC = 0.7; barre = {}
for nom, L in (('gauche', G), ('droit', D)):
    o = L[0][0]; (X0, X1), (Y0, Y1), (Z0, Z1) = bb(o); Xh = X0 if abs(X0) > abs(X1) else X1; s = 1.0 if Xh > 0 else -1.0; Xc = X1 if s < 0 else X0; ym = 0.5 * (Y0 + Y1); yl = Y0 + 0.55 * (Y1 - Y0)
    zp = [(Vector((Xc, ym, Z0 + z)), Vector((s * math.tan(math.radians(rnd.uniform(-14, 14))), 0.0, 1.0))) for z in [h[0] for h in HOLE] + [HOLE[-1][1]]]          # the 4 row planes, a little slanted
    rest = [morceau(o, [(zp[0][0], zp[0][1], False)], 'r'), morceau(o, [(zp[-1][0], zp[-1][1], True)], 'r')]
    for r, (z0, z1, w, ncol, nlay) in enumerate(HOLE):
        w += rnd.uniform(-0.1, 0.1); up = (Vector((Xc + s * w, ym, Z0 + 0.5 * (z0 + z1))), Vector((s, 0.0, math.tan(math.radians(rnd.uniform(-32, 32))))))          # jagged edge of the hole
        rows = [(zp[r][0], zp[r][1], True), (zp[r + 1][0], zp[r + 1][1], False)]
        rest.append(morceau(o, rows + [(up[0], up[1], True)], 'r'))
        um = (Vector((Xc + s * w * rnd.uniform(0.4, 0.6), ym, Z0 + 0.5 * (z0 + z1))), Vector((s, 0.0, math.tan(math.radians(rnd.uniform(-20, 20))))))
        for iu in range(ncol):
            for iy in range(nlay):
                m = morceau(o, rows + [(up[0], up[1], False)] + ([(um[0], um[1], iu == 1)] if ncol > 1 else []) + ([(Vector((Xc, yl, Z0)), Vector((0.0, 1.0, 0.0)), iy == 1)] if nlay > 1 else []), 'debris_%s_%d%d%d' % (nom, r, iu, iy))
                if m is not None: DEB.append(m)
    side = -1.0 if Xh < 0 else 1.0          # the half of the bar that lies on this leaf follows it
    bh = morceau(ob, [(Vector((side * BC, 0, bzm)), Vector((side, 0.0, math.tan(math.radians(rnd.uniform(-30, 30))))), True)], 'barre_' + nom); barre[side] = (Vector((side * BC, 0, bzm)), None)
    lv = min(VAN['leaves'], key=lambda l: abs(l['hinge_x'] - Xh)); ang = lv['angle']; T = Matrix.Translation((Xh, Y0, 0.0))
    mats = [T @ Matrix.Rotation(a_, 4, 'Z') @ T.inverted() for a_ in ang]
    objs = [(q, tvan) for q in rest if q is not None] + ([(bh, tvan)] if bh is not None else [])
    for q, _ in objs: q.name = 'vantail_%s_%s' % (nom, q.name)
    cust.append((objs, mats)); bpy.data.objects.remove(o)
    rep['leaves'].append(dict(nom=nom, hinge=[round(Xh, 2), round(Y0, 2)], vanilla_hinge_x=round(lv['hinge_x'], 2), peak_deg=round(math.degrees(max(ang, key=abs)), 1), end_deg=round(math.degrees(ang[-1]), 1), meshes=len(objs), tris=sum(len(q.data.polygons) for q, _ in objs)))
# middle of the bar: two pieces that fly with the wood
for k_, (x0, x1) in enumerate(((-BC, 0.0), (0.0, BC))):
    m = morceau(ob, [(Vector((x0, 0, bzm)), Vector((1.0, 0.0, 0.0)), True), (Vector((x1, 0, bzm)), Vector((1.0, 0.0, 0.0)), False)], 'debris_barre_%d' % k_)
    if m is not None: DEB.append(m)
bpy.data.objects.remove(ob)
# every piece takes the trajectory of the nearest vanilla piece (start positions compared; a vanilla trajectory is used at most twice)
YV = sum(d['start'][1] for d in VAN['debris']) / len(VAN['debris']); used = {}
for m in DEB:
    pts = [v.co for v in m.data.vertices]; p = sum(pts, Vector()) / len(pts); ymo = p.y
    cand = sorted(VAN['debris'], key=lambda d: (Vector((d['start'][0], 0.0, d['start'][2])) - Vector((p.x, 0.0, p.z))).length + 0.3 * abs((d['start'][1] - YV) - (p.y - (-1.9))))
    d = next(c for c in cand if used.get(c['name'], 0) < 3); used[d['name']] = used.get(d['name'], 0) + 1; pv = Vector(d['start']); A = Matrix.Translation(p - pv); Ai = Matrix.Translation(pv - p)
    mats = [A @ Matrix(q) @ Ai for q in d['mats']]; cust.append(([(m, tvan)], mats))
    under = next((f for f in range(NV) if (mats[f] @ p).z < -0.5), None); v0 = ((mats[4] @ p) - (mats[2] @ p)).length * 10
    rep['debris'].append(dict(name=m.name, vanilla=d['name'], dist=round((Vector((pv.x, 0, pv.z)) - Vector((p.x, 0, p.z))).length, 2), tris=len(m.data.polygons), speed_f2_4=round(v0, 1), under_ground_frame=under))
rep['bones'] = len(cust); rep['meshes'] = sum(len(o_) for o_, _ in cust); rep['tris'] = sum(len(q.data.polygons) for o_, _ in cust for q, _ in o_); rep['vanilla_trajectories_used'] = len(used)
O = ('/tmp/vv_noexp_%d' % os.getpid()) if os.environ.get('NOEXP') else O + '_comme_vanilla'; os.makedirs(O, exist_ok=True); stem = f'{O}/{KEY}_piece02'
KD.DUR = (NV - 1) / float(FPS)          # same length as vanilla (167 frames)
n, _, _ = KD.export_anim_model(stem + '_destruct01_gate_closed_destruct_anim.rigid_model_v2', stem + '_destruct01_gate_closed_destruct_anim.anim', [], troot, tvan, [], 7, customs=cust)
KD.export_static(stem + '_destruct02_gate_closed.rigid_model_v2', [(c, t) for c, t in KD.export_anim_model.fallen_customs if 'debris' not in c.name], troot, 'piece02_destruct02', lods=False)
rep['files'] = [os.path.basename(stem + q) for q in ('_destruct01_gate_closed_destruct_anim.rigid_model_v2', '_destruct01_gate_closed_destruct_anim.anim', '_destruct02_gate_closed.rigid_model_v2')]; rep['frames_exported'] = n
json.dump(rep, open(f'{O}/vantaux_comme_vanilla_report.json', 'w'), indent=1); print('VANILLA-LIKE', {k: v for k, v in rep.items() if k != 'debris'}); print('DEBRIS', [(d['name'][7:], d['vanilla'], d['dist'], d['speed_f2_4'], d['under_ground_frame']) for d in rep['debris']])
if os.environ.get('FILM'):
    # film of the clip (render aid only): FILM="x,y,z,tx,ty,tz" in Blender coordinates, one image every 2 frames, workbench with textures
    sc = bpy.context.scene; src.hide_render = True
    for o in list(troot.children_recursive) + [troot]: o.hide_render = True
    keep = set(bpy.data.collections[CF.COLL].all_objects) | {o for objs, _ in cust for o, _ in objs}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in keep: o.hide_render = True
    src.hide_render = True
    for m_ in bpy.data.materials:            # the viewport shows the ACTIVE image of a material: the colour atlas, not the dirt mask
        if not m_.use_nodes: continue
        im_ = [n_ for n_ in m_.node_tree.nodes if n_.type == 'TEX_IMAGE' and n_.image is not None]; col_ = [n_ for n_ in im_ if not any(q in n_.image.name.lower() for q in ('dirt', 'mask', 'normal', 'spec', 'gloss', 'tmp', 'ao', 'pos', 'nor'))]
        if col_: m_.node_tree.nodes.active = col_[0]
        print('FILM material', m_.name, [n_.image.name for n_ in im_], '->', col_[0].image.name if col_ else None)
    gm = bpy.data.meshes.new('ground'); gm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('ground', gm); sc.collection.objects.link(go)
    sm = bpy.data.materials.new('ground'); sm.use_nodes = True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(sm)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 10)); sc.cycles.device = 'CPU'; sc.render.resolution_x = 800; sc.render.resolution_y = 500; sc.render.resolution_percentage = 100
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.5; sun.rotation_euler = (math.radians(52), 0, math.radians(20))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 28; cam.data.clip_start = 0.05
    c = [float(v) for v in os.environ['FILM'].split(',')]; cam.location = c[:3]; cam.rotation_euler = (Vector(c[3:]) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    D_ = os.environ.get('FILM_DIR', '/tmp/film/portes_' + KEY); os.makedirs(D_, exist_ok=True)
    _pas = int(os.environ.get('FILM_PAS', 2))
    for f in range(0, int(os.environ.get('FILM_FIN', 140)), _pas):
        for objs, mats in cust:
            for o, _ in objs: o.matrix_world = mats[f]
        sc.frame_set(f)
        sc.render.filepath = f'{D_}/f_{f // _pas:04d}.png'; bpy.ops.render.render(write_still=True)
    print('FILM', D_)
sys.stdout.flush(); os._exit(0)

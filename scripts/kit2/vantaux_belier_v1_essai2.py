# -*- coding: utf-8 -*-
"""Broken gate leaves, SIMULATED (author, 8 Dec 2026: 'simulation physique pour toutes les portes (imagine que le belier casse la porte au milieu, du coup les
portes explosent au milieu et s'ouvrent violemment)'). Replaces the hand-written clip of vantaux_casses.py (kept). Author decision of 5 Dec 2026: gate bodies and towers have no destruction state, the leaves do.
Input: the piece02 leaves of a rebuilt gate (KIT=gateway | gate_damascus | ...), object `piece02_vantaux` with vertex groups
vantail_gauche / vantail_droit / barre. Output, in the gate's test folder:
  <key>_piece02_destruct01_anim.rigid_model_v2 + .anim : the ram breaks the gate (one bone per leaf, one for the bar);
  <key>_piece02_destruct02.rigid_model_v2             : broken state = last frame of the clip (no pop at the state change).
Design: the ram hits the middle. Around the meeting edge, at ram height, each leaf is cut into splinters (free rigid bodies thrown inward); what is left
of each leaf stays on its hinges (hinge constraint, vertical axis at its outer edge) and is thrown open, hits the passage wall and rebounds; the bar
snaps in two halves. Bullet, written frame by frame into one bone per body. Frame: game (x, y up, z depth, city = +z); Blender X = -x, Y = -z, Z = y. Not tested in game."""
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
BODIES = []          # (export object, kind, data): kind 'vantail' (hinge), 'eclat' (free), 'barre' (free)
ZONE_U, ZONE_Z0, ZONE_Z1 = float(os.environ.get('ZONE_U', 1.6)), 0.45, float(os.environ.get('ZONE_H', 3.3))
for nom, L in (('gauche', G), ('droit', D)):
    o = L[0][0]; (X0, X1), (Y0, Y1), (Z0, Z1) = bb(o); print('LEAF', nom, 'X', round(X0, 2), round(X1, 2), 'Y', round(Y0, 2), round(Y1, 2), 'Z', round(Z0, 2), round(Z1, 2), 'faces', len(o.data.polygons)); Xh = X0 if abs(X0) > abs(X1) else X1; s = 1.0 if Xh > 0 else -1.0; Xc = X1 if s < 0 else X0          # hinge side, meeting edge
    ym = (Y0 + Y1) / 2
    def pu(u, a): return (Vector((Xc + s * u, ym, Z0 + 0.5 * (ZONE_Z0 + ZONE_Z1))), Vector((s * math.cos(a), 0.0, math.sin(a))))          # 'vertical' cut at distance u from the meeting edge, leaning by a
    def pz(z, b): return (Vector((Xc + s * 0.5 * ZONE_U, ym, Z0 + z)), Vector((s * math.sin(b), 0.0, math.cos(b))))                        # 'horizontal' cut at height z, leaning by b
    t = lambda d: math.radians(rnd.uniform(-d, d))
    # 8 Dec, second version: long splinters (planks) instead of blocks. The leaf is 0.78 m thick: four columns, two rows, two layers in the thickness
    us = [None] + [pu(ZONE_U * k_ / 4.0 + rnd.uniform(-0.06, 0.06), t(7)) for k_ in (1, 2, 3)] + [pu(ZONE_U, t(5))]
    dz = ZONE_Z1 - ZONE_Z0; zs = [pz(ZONE_Z0, t(6)), pz(ZONE_Z0 + dz * 0.5 + rnd.uniform(-0.3, 0.3), t(14)), pz(ZONE_Z1, t(6))]
    py = (Vector((Xc, ym + rnd.uniform(-0.05, 0.05), Z0)), Vector((0.0, 1.0, 0.0)))
    # what stays on the hinges: beyond the last 'vertical' cut, plus above and below the zone
    reste = [morceau(o, [(us[4][0], us[4][1], True)], 'r'), morceau(o, [(us[4][0], us[4][1], False), (zs[2][0], zs[2][1], True)], 'r'), morceau(o, [(us[4][0], us[4][1], False), (zs[0][0], zs[0][1], False)], 'r')]
    corps = joint([r for r in reste if r is not None], 'vantail_' + nom); BODIES.append((corps, 'vantail', dict(Xh=Xh, Yh=Y0, Y1=Y1, Xc=Xc, s=s, nom=nom)))
    for i in range(4):
        for j in range(2):
            for k_ in range(2):
                pl = [(us[4][0], us[4][1], False), (zs[j][0], zs[j][1], True), (zs[j + 1][0], zs[j + 1][1], False), (py[0], py[1], k_ == 1)]
                if us[i] is not None: pl.append((us[i][0], us[i][1], True))
                if i < 3: pl.append((us[i + 1][0], us[i + 1][1], False))
                m = morceau(o, pl, 'eclat_%s_%d%d%d' % (nom, i, j, k_))
                if m is not None: BODIES.append((m, 'eclat', dict(s=s, near=(3 - i) / 3.0, f0=4, id=(nom, i, j, k_))))
    bpy.data.objects.remove(o)
ob = B[0][0]; (X0, X1), _, _ = bb(ob); xm = 0.5 * (X0 + X1) + rnd.uniform(-0.2, 0.2); a = math.radians(rnd.uniform(-20, 20))
for k_, plus in enumerate((True, False)):
    m = morceau(ob, [(Vector((xm, 0, 0)), Vector((math.cos(a), 0.0, math.sin(a))), plus)], 'barre_%d' % k_)
    if m is not None: BODIES.append((m, 'barre', dict(s=1.0 if plus else -1.0, f0=3)))
bpy.data.objects.remove(ob)
# ---- simulation: a ram really hits the gate (author, 8 Dec 18:22: 'imagine et simule la porte qui se fait enfoncer par un belier')
E = lambda k, d: float(os.environ.get(k, d))
sc = bpy.context.scene
if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world; coll = bpy.data.collections.new('phys_portes'); sc.collection.children.link(coll); rw.collection = coll
ccol = bpy.data.collections.new('phys_portes_c'); sc.collection.children.link(ccol); rw.constraints = ccol
rw.substeps_per_frame = int(E('SUB', 40)); rw.solver_iterations = 60; rw.point_cache.frame_start = 0; rw.point_cache.frame_end = N - 1; sc.render.fps = int(FPS); sc.frame_start = 0; sc.frame_end = N - 1; sc.frame_set(0)
def rb(o, kind, shape, layers):
    coll.objects.link(o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.rigidbody.object_add(type=kind)
    b = o.rigid_body; b.collision_shape = shape; b.collision_collections = [i in layers for i in range(20)]; b.use_margin = True; b.collision_margin = 0.01; return b
def boite(nom, x0, x1, y0, y1, z0, z1, layers, rest=0.1, kind='PASSIVE'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = (v.co.x * (x1 - x0), v.co.y * (y1 - y0), v.co.z * (z1 - z0))
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    b = rb(o, kind, 'BOX', layers); b.friction = 0.8; b.restitution = rest; return o
def lien(nom, pos, o1, o2, typ, seuil=None):
    e = bpy.data.objects.new(nom, None); e.location = pos; ccol.objects.link(e)
    with bpy.context.temp_override(object=e, active_object=e, selected_objects=[e], selected_editable_objects=[e]): bpy.ops.rigidbody.constraint_add(type=typ)
    c = e.rigid_body_constraint; c.type = typ; c.object1 = o1; c.object2 = o2; c.disable_collisions = True          # the operator ignores its type argument: set it
    if seuil is not None: c.use_breaking = True; c.breaking_threshold = seuil
    return c
LV = [d for _, k, d in BODIES if k == 'vantail']; XH = max(abs(d['Xh']) for d in LV); YH = min(d['Yh'] for d in LV); YF = max(d['Y1'] for d in LV)
sol = boite('sol', -60, 60, -60, 60, -20.0, 0.0, (0,))          # layers: 0 = ground, walls; 1 = leaves; splinters, bar and ram are on both. The leaves hang on their hinges and do not touch ground or walls
if not os.environ.get('SANS_MUR'): boite('mur_a', XH + 0.02, XH + 3.0, YH - 14.0, YH + 3.0, 0.0, 12.0, (0,)); boite('mur_b', -XH - 3.0, -XH - 0.02, YH - 14.0, YH + 3.0, 0.0, 12.0, (0,))
PROX = []; PH = {}
for o, kind, d in BODIES:
    pts = [v.co.copy() for v in o.data.vertices]
    if kind == 'vantail':
        # body of a leaf = the solid part beyond the broken zone, real thickness, origin on the hinge line
        org = Vector((d['Xh'], d['Yh'], 0.0)); zc = [q.z for q in pts]; Wl = max(abs(q.x - d['Xh']) for q in pts) - ZONE_U; bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1.0)
        for v_ in bm_.verts: v_.co = (-d['s'] * Wl * (v_.co.x + 0.5), (d['Y1'] - d['Yh']) * (v_.co.y + 0.5), min(zc) + 0.05 + (max(zc) - min(zc) - 0.1) * (v_.co.z + 0.5))
        me_ = bpy.data.meshes.new('ph_' + o.name); bm_.to_mesh(me_); bm_.free(); p = bpy.data.objects.new('ph_' + o.name, me_); p.location = org
        b = rb(p, 'ACTIVE', 'CONVEX_HULL', (1,)); b.mass = E('M_V', 900.0); b.friction = 0.6; b.restitution = E('REBOND', 0.3); b.angular_damping = E('AMORTI', 0.6); b.linear_damping = 0.05; b.use_deactivation = False
        c = lien('charniere_' + o.name, org, p, sol, 'HINGE'); c.disable_collisions = False; c.use_limit_ang_z = True; L_ = math.radians(E('LIM', 80))
        c.limit_ang_z_lower = 0.0 if d['s'] > 0 else -L_; c.limit_ang_z_upper = L_ if d['s'] > 0 else 0.0
        if E('FROT', 6000) > 0:          # friction of the hinges: a viscous brake about the vertical axis (Blender's angular damping had no measurable effect on the leaf)
            c2 = lien('frein_' + o.name, org, p, sol, 'GENERIC_SPRING'); c2.disable_collisions = False; c2.use_spring_ang_z = True; c2.spring_stiffness_ang_z = 0.0; c2.spring_damping_ang_z = E('FROT', 6000)
        PH[('v', d['nom'])] = (p, org)
    else:
        c0 = sum(pts, Vector()) / len(pts); p = bpy.data.objects.new('ph_' + o.name, o.data.copy()); p.data.transform(Matrix.Translation(-c0)); p.location = c0
        p.data.transform(Matrix.Scale(E('RETRAIT', 0.85), 4))
        b = rb(p, 'ACTIVE', 'CONVEX_HULL', (0, 1)); b.mass = E('M_E', 25.0) if kind == 'eclat' else E('M_B', 60.0); b.friction = 0.9; b.restitution = 0.08; b.angular_damping = E('AD_E', 0.6) if kind == 'eclat' else E('AD_B', 0.8); b.linear_damping = 0.04; b.use_deactivation = False
        PH[d['id'] if kind == 'eclat' else ('b', d['s'])] = (p, c0)
    PROX.append(p)
# breakable joints: splinter to its neighbours and to its leaf (weaker near the meeting edge, where the ram hits), bar halves to each other and to the leaves
S0, S1 = E('SEUIL0', 150.0), E('SEUIL1', 4000.0); nl = 0
def mid(a, b): return (PH[a][1] + PH[b][1]) / 2
for key in [k for k in PH if len(k) == 4]:
    nom, i, j, k_ = key; se = S0 + (S1 - S0) * i / 3.0
    for other in ((nom, i + 1, j, k_), (nom, i, j + 1, k_), (nom, i, j, k_ + 1)):
        if other in PH: lien('l', mid(key, other), PH[key][0], PH[other][0], 'FIXED', se); nl += 1
    if i == 3 or (nom, i + 1, j, k_) not in PH: lien('l', PH[key][1], PH[key][0], PH[('v', nom)][0], 'FIXED', S1); nl += 1          # outer column: to the leaf
    lien('l', PH[key][1], PH[key][0], PH[('v', nom)][0], 'FIXED', se * E('HB', 0.6)); nl += 1                                           # row above / below the zone belongs to the leaf
bk = [k for k in PH if k[0] == 'b']
if len(bk) == 2: lien('barre', mid(bk[0], bk[1]), PH[bk[0]][0], PH[bk[1]][0], 'FIXED', E('SEUIL_B', 300.0))
for k in bk:
    v_ = min(LV, key=lambda d: abs(d['Xh'] - PH[k][1].x)); lien('barre_v', PH[k][1], PH[k][0], PH[('v', v_['nom'])][0], 'FIXED', E('SEUIL_BV', 1500.0))
# the ram: a log, head at 1.3 m, swung from outside (+Y) through the meeting edge, then pulled back. Kinematic: it is not slowed by the gate
RR, RZ, RV, PEN = E('R_BELIER', 0.45), E('Z_BELIER', 1.3), E('V_BELIER', 6.0), E('PEN', 1.0); RL = 6.0
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=RR, radius2=RR, depth=RL); bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
me = bpy.data.meshes.new('belier'); bm.to_mesh(me); bm.free(); belier = bpy.data.objects.new('belier', me); xr = 0.5 * sum(d['Xc'] for d in LV)
b = rb(belier, 'ACTIVE', 'CONVEX_HULL', (0, 1)); b.kinematic = True; b.friction = 0.5; b.restitution = 0.0
F_HIT = int(E('F_HIT', 4)); y_hit = YF + RL / 2; y_end = YH - PEN + RL / 2; nf = max(1, int(round((y_hit - y_end) / (RV / FPS))))
for f, y in ((0, y_hit + F_HIT * RV / FPS), (F_HIT, y_hit), (F_HIT + nf, y_end), (F_HIT + nf + 4, y_end), (F_HIT + nf + 4 + int(FPS), y_hit + 2.5)):
    belier.location = (xr, y, RZ); belier.keyframe_insert('location', frame=f)
for fc in belier.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
print('BELIER x', round(xr, 2), 'hit frame', F_HIT, 'stroke frames', nf, 'links', nl, 'FPS', FPS)
rec = [[] for _ in PROX]
for f in range(N):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for k_, p in enumerate(PROX): rec[k_].append(p.evaluated_get(dg).matrix_world.copy())
cust = []; rep = dict(key=KEY, bodies=len(BODIES), leaves=[], splinters=0)
for k_, (o, kind, d) in enumerate(BODIES):
    P0 = rec[k_][0].inverted(); mats = [rec[k_][f] @ P0 for f in range(N)]; cust.append(([(o, tvan)], mats))
    if kind == 'vantail':
        ang = [math.degrees(m.to_euler().z) for m in mats]; print('ANGLES', [round(q) for q in ang[:60:2]]); pk = max(ang, key=abs); rep['leaves'].append(dict(peak_deg=round(pk, 1), end_deg=round(ang[-1], 1), peak_frame=ang.index(pk), max_deg_per_frame=round(max(abs(ang[i + 1] - ang[i]) for i in range(N - 1)), 1)))
    else:
        rep['splinters'] += 1
_lv = {d['nom']: k_ for k_, (o, kind, d) in enumerate(BODIES) if kind == 'vantail'}
def _rel(k_, f): return rec[_lv[BODIES[k_][2]['id'][0]]][f].inverted() @ rec[k_][f]
rep['detached'] = sum(1 for k_, (o, kind, d) in enumerate(BODIES) if kind == 'eclat' and (_rel(k_, N - 1).translation - _rel(k_, 0).translation).length > 0.3)
sp = [max((rec[k_][f + 1].translation - rec[k_][f].translation).length * FPS for f in range(N - 1)) for k_ in range(len(PROX))]; rep['max_speed'] = round(max(sp), 1)
rep['lowest'] = round(min(min((rec[k_][f] @ Vector((0, 0, 0))).z for f in range(N)) for k_ in range(len(PROX))), 2)
rep['max_spin_deg_per_frame'] = round(max(math.degrees((rec[k_][f + 1].to_3x3() @ rec[k_][f].to_3x3().inverted()).to_quaternion().angle) for k_ in range(len(PROX)) for f in range(N - 1)), 1)
_sp = sorted(((math.degrees((rec[k_][f + 1].to_3x3() @ rec[k_][f].to_3x3().inverted()).to_quaternion().angle), f, BODIES[k_][0].name, round(rec[k_][f].translation.z, 2)) for k_ in range(len(PROX)) for f in range(N - 1)), reverse=True)[:8]; print('SPIN', [(round(a_), f_, n_, z_) for a_, f_, n_, z_ in _sp])
rep['moving_at_end'] = sum(1 for k_ in range(len(PROX)) if (rec[k_][-1].translation - rec[k_][-9].translation).length > 0.03 or abs(rec[k_][-1].to_euler().z - rec[k_][-9].to_euler().z) > 0.02)
if os.environ.get('NOEXP'): O = '/tmp/vp_noexp_%d' % os.getpid(); os.makedirs(O, exist_ok=True)
stem = f'{O}/{KEY}_piece02'
n, _, _ = KD.export_anim_model(stem + '_destruct01_anim.rigid_model_v2', stem + '_destruct01_anim.anim', [], troot, tvan, [], 7, customs=cust)
KD.export_static(stem + '_destruct02.rigid_model_v2', list(KD.export_anim_model.fallen_customs), troot, 'piece02_destruct02', lods=False)
rep['files'] = [os.path.basename(stem + s) for s in ('_destruct01_anim.rigid_model_v2', '_destruct01_anim.anim', '_destruct02.rigid_model_v2')]
json.dump(rep, open(f'{O}/vantaux_casses_report.json', 'w'), indent=1); print('VANTAUX', rep)
if os.environ.get('FILM'):
    bm_m = bpy.data.materials.new('belier'); bm_m.use_nodes = True; bm_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.12, 0.08, 0.05, 1); belier.data.materials.append(bm_m); sc.collection.objects.link(belier) if belier.name not in sc.collection.objects else None
    # film of the clip (render aid only): FILM="x,y,z,tx,ty,tz" in Blender coordinates, one image every 2 frames, workbench with textures
    sc = bpy.context.scene; src.hide_render = True
    for o in list(troot.children_recursive) + [troot]: o.hide_render = True
    keep = set(bpy.data.collections[CF.COLL].all_objects) | {o for objs, _ in cust for o, _ in objs} | {belier}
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

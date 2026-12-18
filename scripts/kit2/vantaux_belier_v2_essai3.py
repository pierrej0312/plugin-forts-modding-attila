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
BODIES = []          # (export object, kind, data): 'vantail' = hinge stile of a leaf, 'eclat' = a board segment, 'barre' = a piece of the bar
E = lambda k, d: float(os.environ.get(k, d))
# 8 Dec 22:28, author: 'on doit sentir la force du belier, la poutre qui bloque la porte qui se brise, la porte se deforme et se brise au milieu aussi'.
# The WHOLE leaf is cut into vertical boards, the boards near the middle into segments; every seam is a breakable joint plus a hinge, so the leaf can bow before it breaks.
U_CUTS = (0.55, 1.1, 1.75, 2.5, 3.4); Z_CUTS = {0: (0.5, 1.9, 3.3), 1: (0.5, 1.9, 3.3), 2: (1.2, 3.0), 3: (2.4,), 4: (3.6,), 5: ()}; GEO = {}; LEAF = {}
for nom, L in (('gauche', G), ('droit', D)):
    o = L[0][0]; (X0, X1), (Y0, Y1), (Z0, Z1) = bb(o); print('LEAF', nom, 'X', round(X0, 2), round(X1, 2), 'Y', round(Y0, 2), round(Y1, 2), 'Z', round(Z0, 2), round(Z1, 2), 'faces', len(o.data.polygons)); Xh = X0 if abs(X0) > abs(X1) else X1; s = 1.0 if Xh > 0 else -1.0; Xc = X1 if s < 0 else X0          # hinge side, meeting edge
    ym = (Y0 + Y1) / 2; Wl = abs(Xh - Xc); LEAF[nom] = dict(Xh=Xh, Yh=Y0, Y1=Y1, Xc=Xc, s=s, nom=nom, ym=ym, Z0=Z0, Z1=Z1, W=Wl)
    us = [0.0] + [u + rnd.uniform(-0.05, 0.05) for u in U_CUTS] + [Wl + 1.0]
    for c in range(6):
        zs = [-1.0] + [z + rnd.uniform(-0.15, 0.15) for z in Z_CUTS[c]] + [Z1 - Z0 + 1.0]
        for r in range(len(zs) - 1):
            pl = []
            if c > 0: pl.append((Vector((Xc + s * us[c], ym, Z0)), Vector((s, 0.0, 0.0)), True))
            if c < 5: pl.append((Vector((Xc + s * us[c + 1], ym, Z0)), Vector((s, 0.0, 0.0)), False))
            if r > 0: pl.append((Vector((Xc, ym, Z0 + zs[r])), Vector((s * math.sin(math.radians(rnd.uniform(-12, 12))), 0.0, 1.0)), True))
            if r < len(zs) - 2: pl.append((Vector((Xc, ym, Z0 + zs[r + 1])), Vector((0.0, 0.0, 1.0)), False))
            m = morceau(o, pl, ('vantail_%s' % nom) if c == 5 else 'planche_%s_%d%d' % (nom, c, r))
            if m is None: continue
            key = (nom, c, r); GEO[key] = dict(u0=us[c], u1=min(us[c + 1], Wl), z0=max(zs[r], 0.0) + Z0, z1=min(zs[r + 1] + Z0, Z1))
            BODIES.append((m, 'vantail', dict(LEAF[nom], id=key)) if c == 5 else (m, 'eclat', dict(s=s, id=key)))
    bpy.data.objects.remove(o)
ob = B[0][0]; (BX0, BX1), (BY0, BY1), (BZ0, BZ1) = bb(ob); NB = 6; bx = [BX0 - 1.0] + [BX0 + (BX1 - BX0) * k_ / NB + (rnd.uniform(-0.08, 0.08) if k_ != NB // 2 else 0.0) for k_ in range(1, NB)] + [BX1 + 1.0]
for k_ in range(NB):
    pl = []
    if k_ > 0: pl.append((Vector((bx[k_], 0, 0)), Vector((1.0, 0.0, math.tan(math.radians(rnd.uniform(-25, 25))))), True))
    if k_ < NB - 1: pl.append((Vector((bx[k_ + 1], 0, 0)), Vector((1.0, 0.0, 0.0)), False))
    m = morceau(ob, pl, 'barre_%d' % k_)
    if m is not None: BODIES.append((m, 'barre', dict(s=1.0, id=('b', k_), xc=0.5 * (max(bx[k_], BX0) + min(bx[k_ + 1], BX1)))))
bpy.data.objects.remove(ob); print('BAR X', round(BX0, 2), round(BX1, 2), 'Z', round(BZ0, 2), round(BZ1, 2), 'Y', round(BY0, 2), round(BY1, 2))
# ---- simulation: a ram really hits the gate
sc = bpy.context.scene
if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world; coll = bpy.data.collections.new('phys_portes'); sc.collection.children.link(coll); rw.collection = coll
ccol = bpy.data.collections.new('phys_portes_c'); sc.collection.children.link(ccol); rw.constraints = ccol
rw.substeps_per_frame = int(E('SUB', 40)); rw.solver_iterations = 60; rw.point_cache.frame_start = 0; rw.point_cache.frame_end = N - 1; sc.render.fps = int(FPS); sc.frame_start = 0; sc.frame_end = N - 1; sc.frame_set(0)
def rb(o, kind, shape, layers):
    coll.objects.link(o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.rigidbody.object_add(type=kind)
    b = o.rigid_body; b.collision_shape = shape; b.collision_collections = [i in layers for i in range(20)]; b.use_margin = True; b.collision_margin = 0.01; return b
def boite(nom, x0, x1, y0, y1, z0, z1, layers, rest=0.1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = (v.co.x * (x1 - x0), v.co.y * (y1 - y0), v.co.z * (z1 - z0))
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    b = rb(o, 'PASSIVE', 'BOX', layers); b.friction = 0.8; b.restitution = rest; return o
def lien(nom, pos, o1, o2, typ, seuil=None, rot=None):
    e = bpy.data.objects.new(nom, None); e.location = pos; ccol.objects.link(e)
    if rot is not None: e.rotation_euler = rot
    with bpy.context.temp_override(object=e, active_object=e, selected_objects=[e], selected_editable_objects=[e]): bpy.ops.rigidbody.constraint_add(type=typ)
    c = e.rigid_body_constraint; c.type = typ; c.object1 = o1; c.object2 = o2; c.disable_collisions = True          # the operator ignores its type argument: set it
    if seuil is not None: c.use_breaking = True; c.breaking_threshold = seuil
    return c
LV = list(LEAF.values()); XH = max(abs(d['Xh']) for d in LV); YH = min(d['Yh'] for d in LV); YF = max(d['Y1'] for d in LV)
sol = boite('sol', -60, 60, -60, 60, -20.0, 0.0, (0, 2))          # layers: 0 = boards, 2 = bar (the bar lies inside the thickness of the leaf: it must not collide with the boards, only hang on its brackets)
if not os.environ.get('SANS_MUR'):
    boite('mur_a', XH + 0.05, XH + 3.0, YH - 14.0, YH + 3.0, 0.0, 12.0, (0, 2)); boite('mur_b', -XH - 3.0, -XH - 0.05, YH - 14.0, YH + 3.0, 0.0, 12.0, (0, 2))
PROX = []; PH = {}; M_V = E('M_V', 900.0)
for o, kind, d in BODIES:
    pts = [v.co.copy() for v in o.data.vertices]; c0 = sum(pts, Vector()) / len(pts); p = bpy.data.objects.new('ph_' + o.name, o.data.copy()); p.data.transform(Matrix.Translation(-c0)); p.location = c0
    p.data.transform(Matrix.Scale(E('RETRAIT', 0.9), 4)); b = rb(p, 'ACTIVE', 'CONVEX_HULL', (2,) if kind == 'barre' else (0,)); b.friction = 0.8; b.restitution = 0.1; b.linear_damping = 0.04; b.angular_damping = E('AD_E', 0.3); b.use_deactivation = False
    if kind == 'barre': b.mass = E('M_B', 120.0) / NB
    else:
        g = GEO[d['id']]; lf = LEAF[d['id'][0]]; b.mass = M_V * (g['u1'] - g['u0']) * (g['z1'] - g['z0']) / (lf['W'] * (lf['Z1'] - lf['Z0']))
    PH[d['id']] = (p, c0); PROX.append(p)
    if kind == 'vantail':
        org = Vector((d['Xh'], d['Yh'], c0.z)); c = lien('charniere_' + o.name, org, p, sol, 'HINGE'); c.disable_collisions = False; c.use_limit_ang_z = True; L_ = math.radians(E('LIM', 100))
        c.limit_ang_z_lower = 0.0 if d['s'] > 0 else -L_; c.limit_ang_z_upper = L_ if d['s'] > 0 else 0.0
        c2 = lien('frein_' + o.name, org, p, sol, 'GENERIC_SPRING'); c2.disable_collisions = False; c2.use_spring_ang_z = True; c2.spring_stiffness_ang_z = 0.0; c2.spring_damping_ang_z = E('FROT', 6000)          # hinge friction
# seams: a stiff joint that breaks first (the wood cracks) and a hinge that holds longer (ledges, straps, fibres): the leaf folds on its seams before the pieces come off
SF0, SF1, KH, PLI = E('SF0', 60.0), E('SF1', 2000.0), E('KH', 12.0), math.radians(E('PLI', 50)); nl = 0
def seuil(c): return SF0 + (SF1 - SF0) * (c / 4.0) ** 2
for key, g in GEO.items():
    nom, c, r = key; lf = LEAF[nom]
    for k2, g2 in GEO.items():
        if k2[0] != nom: continue
        if k2[1] == c + 1 and min(g['z1'], g2['z1']) - max(g['z0'], g2['z0']) > 0.3:          # neighbour board: seam = vertical line
            pos = Vector((lf['Xc'] + lf['s'] * g['u1'], lf['ym'], 0.5 * (max(g['z0'], g2['z0']) + min(g['z1'], g2['z1'])))); se = seuil(c)
            lien('f', pos, PH[key][0], PH[k2][0], 'FIXED', se); h = lien('h', pos, PH[key][0], PH[k2][0], 'HINGE', se * KH); h.use_limit_ang_z = True; h.limit_ang_z_lower = -PLI; h.limit_ang_z_upper = PLI; nl += 1
        if k2[1] == c and k2[2] == r + 1:                                                       # segment above in the same board: seam = horizontal line
            pos = Vector((lf['Xc'] + lf['s'] * 0.5 * (g['u0'] + g['u1']), lf['ym'], g['z1'])); se = seuil(c) * E('KV', 0.7)
            lien('f', pos, PH[key][0], PH[k2][0], 'FIXED', se); h = lien('h', pos, PH[key][0], PH[k2][0], 'HINGE', se * KH, rot=(0.0, math.radians(90), 0.0)); h.use_limit_ang_z = True; h.limit_ang_z_lower = -PLI; h.limit_ang_z_upper = PLI; nl += 1
# the bar: weakest in the middle, held to the boards behind it by its brackets (two outer pieces on each side)
SB = (E('SB_EXT', 2500.0), E('SB_MOY', 1500.0), E('SB_MIL', 300.0), E('SB_MOY', 1500.0), E('SB_EXT', 2500.0)); bz = 0.5 * (BZ0 + BZ1); by = 0.5 * (BY0 + BY1)
for k_ in range(NB - 1):
    if ('b', k_) in PH and ('b', k_ + 1) in PH: lien('barre', Vector((bx[k_ + 1], by, bz)), PH[('b', k_)][0], PH[('b', k_ + 1)][0], 'FIXED', SB[k_])
for o, kind, d in BODIES:
    if kind != 'barre' or d['id'][1] in (NB // 2 - 1, NB // 2): continue
    best = min((k for k, g in GEO.items() if g['z0'] <= bz <= g['z1']), key=lambda k: abs(LEAF[k[0]]['Xc'] + LEAF[k[0]]['s'] * 0.5 * (GEO[k]['u0'] + GEO[k]['u1']) - d['xc']))
    lien('ferrure', PH[d['id']][1], PH[d['id']][0], PH[best][0], 'FIXED', E('S_FERRURE', 2500.0)); print('BRACKET', d['id'], '->', best)
# the ram: a log swung from outside (+Y) into the meeting edge, then pulled back. Kinematic: the gate does not slow it down
RR, RZ, RV, PEN = E('R_BELIER', 0.45), E('Z_BELIER', 1.3), E('V_BELIER', 11.0), E('PEN', 2.5); RL = 6.0
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=RR, radius2=RR, depth=RL); bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
me = bpy.data.meshes.new('belier'); bm.to_mesh(me); bm.free(); belier = bpy.data.objects.new('belier', me); xr = 0.5 * sum(d['Xc'] for d in LV)
b = rb(belier, 'ACTIVE', 'CONVEX_HULL', (0, 2)); b.kinematic = True; b.friction = 0.5; b.restitution = 0.0
F_HIT = int(E('F_HIT', 3)); y_hit = YF + RL / 2; y_end = YH - PEN + RL / 2; nf = max(1, int(round((y_hit - y_end) / (RV / FPS))))
for f, y in ((0, y_hit + F_HIT * RV / FPS), (F_HIT, y_hit), (F_HIT + nf, y_end), (F_HIT + nf + 3, y_end), (F_HIT + nf + 3 + int(FPS), y_hit + 2.5)):
    belier.location = (xr, y, RZ); belier.keyframe_insert('location', frame=f)
for fc in belier.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
print('BELIER x', round(xr, 2), 'hit frame', F_HIT, 'stroke frames', nf, 'seams', nl, 'bodies', len(BODIES), 'FPS', FPS)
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
rep['max_bend_deg'] = round(max(math.degrees((_rel(k_, f).to_3x3() @ _rel(k_, 0).to_3x3().inverted()).to_quaternion().angle) for k_, (o, kind, d) in enumerate(BODIES) if kind == 'eclat' for f in range(0, N, 2)), 1)
_bi = {d['id'][1]: k_ for k_, (o, kind, d) in enumerate(BODIES) if kind == 'barre'}
rep['bar_breaks'] = [i for i in range(NB - 1) if i in _bi and i + 1 in _bi and ((rec[_bi[i]][-1].inverted() @ rec[_bi[i + 1]][-1]).translation - (rec[_bi[i]][0].inverted() @ rec[_bi[i + 1]][0]).translation).length > 0.15]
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

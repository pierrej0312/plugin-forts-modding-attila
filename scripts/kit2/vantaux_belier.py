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
BODIES = []          # (export object, kind, data): 'vantail' = hinge stile of a leaf, 'eclat' = a piece of board, 'barre' = a piece of the bar
E = lambda k, d: float(os.environ.get(k, d))
# 9 Dec 01:22, author: 'on veut aussi des debris de la poutre, la porte doit etre egalement plus tordue et debris, explose a l'endroit de l'impact du belier'.
# Whole leaf in boards and segments; the segments hit by the ram are cut again into small shards (class 'impact': they fly), the ones around them fold and tear (class 'pres').
U_CUTS = (0.4, 1.1, 1.75, 2.5, 3.4); Z_CUTS = {0: (0.5, 1.9, 3.3), 1: (0.5, 1.9, 3.3), 2: (1.2, 3.0), 3: (2.4,), 4: (3.6,), 5: ()}
SUB = {(0, 0): (1, 1, 2, 'impact'), (0, 1): (1, 3, 2, 'impact'), (0, 2): (1, 2, 1, 'pres'), (1, 0): (1, 1, 1, 'pres'), (1, 1): (2, 2, 1, 'pres'), (1, 2): (1, 1, 1, 'pres'), (2, 0): (1, 1, 1, 'pres')}          # (columns, rows, layers, class)
GEO = {}; LEAF = {}
for nom, L in (('gauche', G), ('droit', D)):
    o = L[0][0]; (X0, X1), (Y0, Y1), (Z0, Z1) = bb(o); Xh = X0 if abs(X0) > abs(X1) else X1; s = 1.0 if Xh > 0 else -1.0; Xc = X1 if s < 0 else X0          # hinge side, meeting edge
    ym = (Y0 + Y1) / 2; Wl = abs(Xh - Xc); LEAF[nom] = dict(Xh=Xh, Yh=Y0, Y1=Y1, Xc=Xc, s=s, nom=nom, ym=ym, Z0=Z0, Z1=Z1, W=Wl); yl = Y0 + 0.55 * (Y1 - Y0)
    us = [0.0] + list(U_CUTS) + [Wl]
    for c in range(6):
        zs = [0.0] + list(Z_CUTS[c]) + [Z1 - Z0]
        for r in range(len(zs) - 1):
            nu, nz, ny, cl = SUB.get((c, r), (1, 1, 1, 'plein'))
            for iu in range(nu):
                for iz in range(nz):
                    for iy in range(ny):
                        u0 = us[c] + (us[c + 1] - us[c]) * iu / nu; u1 = us[c] + (us[c + 1] - us[c]) * (iu + 1) / nu; z0 = zs[r] + (zs[r + 1] - zs[r]) * iz / nz; z1 = zs[r] + (zs[r + 1] - zs[r]) * (iz + 1) / nz
                        y0, y1 = (Y0, Y1) if ny == 1 else ((Y0, yl) if iy == 0 else (yl, Y1)); pl = []; t = lambda a_: math.sin(math.radians(rnd.uniform(-a_, a_)))
                        if u0 > 0.01: pl.append((Vector((Xc + s * u0, ym, Z0 + 0.5 * (z0 + z1))), Vector((s, 0.0, 0.0)), True))
                        if u1 < Wl - 0.01: pl.append((Vector((Xc + s * u1, ym, Z0 + 0.5 * (z0 + z1))), Vector((s, 0.0, 0.0)), False))
                        if z0 > 0.01: pl.append((Vector((Xc + s * 0.5 * (u0 + u1), ym, Z0 + z0)), Vector((0.0, 0.0, 1.0)), True))
                        if z1 < Z1 - Z0 - 0.01: pl.append((Vector((Xc + s * 0.5 * (u0 + u1), ym, Z0 + z1)), Vector((0.0, 0.0, 1.0)), False))
                        if ny > 1: pl.append((Vector((Xc, yl, Z0)), Vector((0.0, 1.0, 0.0)), iy == 1))
                        key = (nom, c, r, iu, iz, iy); m = morceau(o, pl, ('vantail_%s' % nom) if c == 5 else 'planche_%s_%d%d%d%d%d' % (nom, c, r, iu, iz, iy))
                        if m is None: continue
                        GEO[key] = dict(u0=u0, u1=u1, z0=z0 + Z0, z1=z1 + Z0, y0=y0, y1=y1, cl=cl, c=c)
                        BODIES.append((m, 'vantail', dict(LEAF[nom], id=key)) if c == 5 else (m, 'eclat', dict(s=s, id=key)))
    bpy.data.objects.remove(o)
# the bar: long pieces on the brackets, short slanted splinters where it snaps (the four central pieces are also split along their length)
ob = B[0][0]; (BX0, BX1), (BY0, BY1), (BZ0, BZ1) = bb(ob); FR = (0.0, 0.2, 0.36, 0.44, 0.5, 0.56, 0.64, 0.8, 1.0); NB = len(FR) - 1; bx = [BX0 + (BX1 - BX0) * f for f in FR]; bzm = 0.5 * (BZ0 + BZ1); BGEO = {}
for k_ in range(NB):
    for h in ((0, 1) if 2 <= k_ <= 5 else (None,)):
        pl = []
        if k_ > 0: pl.append((Vector((bx[k_], 0, bzm)), Vector((1.0, 0.0, math.tan(math.radians(rnd.uniform(-35, 35))) if k_ != NB // 2 else 0.0)), True))
        if k_ < NB - 1: pl.append((Vector((bx[k_ + 1], 0, bzm)), Vector((1.0, 0.0, 0.0)), False))
        if h is not None: pl.append((Vector((0.5 * (bx[k_] + bx[k_ + 1]), 0, bzm)), Vector((math.tan(math.radians(rnd.uniform(-6, 6))), 0.0, 1.0)), h == 1))
        m = morceau(ob, pl, 'barre_%d%s' % (k_, '' if h is None else 'ab'[h]))
        if m is not None: key = ('b', k_, h); BGEO[key] = 0.5 * (bx[k_] + bx[k_ + 1]); BODIES.append((m, 'barre', dict(s=1.0, id=key, xc=BGEO[key])))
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
sol = boite('sol', -60, 60, -60, 60, -20.0, 0.0, (0,))
if not os.environ.get('SANS_MUR'):
    boite('mur_a', XH + 0.05, XH + 3.0, YH - 14.0, YH + 3.0, 0.0, 12.0, (0,)); boite('mur_b', -XH - 3.0, -XH - 0.05, YH - 14.0, YH + 3.0, 0.0, 12.0, (0,))
PROX = []; PH = {}; M_V = E('M_V', 900.0); YB = BY1 + 0.03
for o, kind, d in BODIES:
    pts = [v.co.copy() for v in o.data.vertices]; c0 = sum(pts, Vector()) / len(pts); p = bpy.data.objects.new('ph_' + o.name, o.data.copy())
    if kind != 'barre':          # collision shape of a board: the planks only, without the ledges on the city face, so that the bar lies against the boards without overlapping them and is pushed by them
        for v in p.data.vertices: v.co.y = max(v.co.y, YB)
        c0 = sum((v.co for v in p.data.vertices), Vector()) / len(p.data.vertices)
    p.data.transform(Matrix.Translation(-c0)); p.location = c0
    p.data.transform(Matrix.Scale(E('RETRAIT', 0.9), 4)); b = rb(p, 'ACTIVE', 'CONVEX_HULL', (0,)); b.friction = 0.8; b.restitution = 0.1; b.linear_damping = 0.04; b.angular_damping = E('AD_E', 0.6); b.use_deactivation = False
    if kind == 'barre': b.mass = E('M_B', 120.0) * (0.5 if d['id'][2] is not None else 1.0) * (FR[d['id'][1] + 1] - FR[d['id'][1]])
    else:
        g = GEO[d['id']]; lf = LEAF[d['id'][0]]; b.mass = max(2.0, M_V * (g['u1'] - g['u0']) * (g['z1'] - g['z0']) * (g['y1'] - g['y0']) / (lf['W'] * (lf['Z1'] - lf['Z0']) * (lf['Y1'] - lf['Yh'])))
    PH[d['id']] = (p, c0); PROX.append(p)
    if kind == 'vantail':
        org = Vector((d['Xh'], d['Yh'], c0.z)); c = lien('charniere_' + o.name, org, p, sol, 'HINGE'); c.disable_collisions = False; c.use_limit_ang_z = True; L_ = math.radians(E('LIM', 100))
        c.limit_ang_z_lower = 0.0 if d['s'] > 0 else -L_; c.limit_ang_z_upper = L_ if d['s'] > 0 else 0.0
        c2 = lien('frein_' + o.name, org, p, sol, 'GENERIC_SPRING'); c2.disable_collisions = False; c2.use_spring_ang_z = True; c2.spring_stiffness_ang_z = 0.0; c2.spring_damping_ang_z = E('FROT', 6000)          # hinge friction
# seams: a stiff joint that breaks first (the wood cracks) and a hinge that holds longer (ledges, straps, fibres): the leaf folds on its seams before the pieces come off
SF0, SF1, PLI = E('SF0', 60.0), E('SF1', 1200.0), math.radians(E('PLI', 80)); nl = 0
KHC = {'impact': E('KH_IMPACT', 1.5), 'pres': E('KH_PRES', 5.0), 'plein': E('KH', 12.0)}; SFI = E('SF_IMPACT', 25.0); ORD = ('impact', 'pres', 'plein')
def seuil(c): return SF0 + (SF1 - SF0) * (c / 4.0) ** 2
def touche(a0, a1, b0, b1): return abs(a1 - b0) < 0.02
def recouvre(a0, a1, b0, b1): return min(a1, b1) - max(a0, b0) > 0.1
keys = list(GEO)
for i_, key in enumerate(keys):
    g = GEO[key]; lf = LEAF[key[0]]
    for k2 in keys:
        if k2 == key or k2[0] != key[0]: continue
        g2 = GEO[k2]; cl = ORD[min(ORD.index(g['cl']), ORD.index(g2['cl']))]; se = SFI if cl == 'impact' else seuil(min(g['c'], g2['c'])); kh = KHC[cl]
        ou, oz, oy = recouvre(g['u0'], g['u1'], g2['u0'], g2['u1']), recouvre(g['z0'], g['z1'], g2['z0'], g2['z1']), recouvre(g['y0'], g['y1'], g2['y0'], g2['y1'])
        if touche(g['u0'], g['u1'], g2['u0'], g2['u1']) and oz and oy:          # vertical seam
            pos = Vector((lf['Xc'] + lf['s'] * g['u1'], lf['ym'], 0.5 * (max(g['z0'], g2['z0']) + min(g['z1'], g2['z1']))))
            lien('f', pos, PH[key][0], PH[k2][0], 'FIXED', se); h = lien('h', pos, PH[key][0], PH[k2][0], 'HINGE', se * kh); h.use_limit_ang_z = True; h.limit_ang_z_lower = -PLI; h.limit_ang_z_upper = PLI; nl += 1
        elif touche(g['z0'], g['z1'], g2['z0'], g2['z1']) and ou and oy:        # horizontal seam
            pos = Vector((lf['Xc'] + lf['s'] * 0.5 * (max(g['u0'], g2['u0']) + min(g['u1'], g2['u1'])), lf['ym'], g['z1'])); se *= E('KV', 0.7)
            lien('f', pos, PH[key][0], PH[k2][0], 'FIXED', se); h = lien('h', pos, PH[key][0], PH[k2][0], 'HINGE', se * kh, rot=(0.0, math.radians(90), 0.0)); h.use_limit_ang_z = True; h.limit_ang_z_lower = -PLI; h.limit_ang_z_upper = PLI; nl += 1
        elif touche(g['y0'], g['y1'], g2['y0'], g2['y1']) and ou and oz:        # two layers of the same plank
            lien('f', 0.5 * (PH[key][1] + PH[k2][1]), PH[key][0], PH[k2][0], 'FIXED', se * 1.5); nl += 1
# the bar: weakest in the middle, held to the boards behind it by its brackets (the two long pieces on each side)
SBX = {1: E('SB_EXT', 2500.0), 2: E('SB_MOY', 250.0), 3: E('SB_ECL', 200.0), 4: E('SB_MIL', 100.0), 5: E('SB_ECL', 200.0), 6: E('SB_MOY', 250.0), 7: E('SB_EXT', 2500.0)}; by = 0.5 * (BY0 + BY1)
bks = [k for k in PH if k[0] == 'b']
for ka in bks:
    for kb in bks:
        if kb[1] == ka[1] + 1 and (ka[2] is None or kb[2] is None or ka[2] == kb[2]):
            lien('barre', Vector((bx[kb[1]], by, bzm)), PH[ka][0], PH[kb][0], 'FIXED', SBX[kb[1]] * (0.5 if (ka[2] is not None or kb[2] is not None) else 1.0))
        if kb[1] == ka[1] and ka[2] == 0 and kb[2] == 1: lien('barre_fil', 0.5 * (PH[ka][1] + PH[kb][1]), PH[ka][0], PH[kb][0], 'FIXED', E('SB_FIL', 40.0))
for o, kind, d in BODIES:
    if kind != 'barre' or d['id'][2] is not None: continue
    best = min((k for k, g in GEO.items() if g['z0'] <= bzm <= g['z1'] and g['cl'] == 'plein'), key=lambda k: abs(LEAF[k[0]]['Xc'] + LEAF[k[0]]['s'] * 0.5 * (GEO[k]['u0'] + GEO[k]['u1']) - d['xc']))
    lien('ferrure', PH[d['id']][1], PH[d['id']][0], PH[best][0], 'FIXED', E('S_FERRURE', 2500.0)); print('BRACKET', d['id'], '->', best[:3])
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
print('BELIER x', round(xr, 2), 'hit frame', F_HIT, 'stroke frames', nf, 'links', nl, 'bodies', len(BODIES), 'FPS', FPS)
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
rep['max_bend_deg'] = round(max(math.degrees((_rel(k_, f).to_3x3() @ _rel(k_, 0).to_3x3().inverted()).to_quaternion().angle) for k_, (o, kind, d) in enumerate(BODIES) if kind == 'eclat' and GEO[d['id']]['cl'] != 'impact' for f in range(0, N, 2)), 1)
rep['door_pieces_on_ground'] = sum(1 for k_, (o, kind, d) in enumerate(BODIES) if kind == 'eclat' and rec[k_][-1].translation.z < PH[d['id']][1].z - 0.3 and (_rel(k_, N - 1).translation - _rel(k_, 0).translation).length > 0.3)
rep['bar_pieces_fallen'] = sum(1 for k_, (o, kind, d) in enumerate(BODIES) if kind == 'barre' and rec[k_][-1].translation.z < 1.5)
print('BARZ', [(o.name[-2:], round(rec[k_][-1].translation.z, 1), round(rec[k_][-1].translation.y, 1)) for k_, (o, kind, d) in enumerate(BODIES) if kind == 'barre'])
rep['bar_pieces'] = sum(1 for o, kind, d in BODIES if kind == 'barre')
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

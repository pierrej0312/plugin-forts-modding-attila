# -*- coding: utf-8 -*-
"""The other game files of the gate leaves (piece02) with OUR leaves, copied from vanilla (eastern_fort_gateway_e, curves dumped by vanilla_gate_open_close_dump.py
to vanilla_gate_open_close.json). Author, 9 Dec 2026: 'c'est parfait ! on peut passer a la suite' after the closed-gate destruction (vantaux_vanilla.py).
Writes, with the vanilla names, one LOD each like vanilla:
  _piece02_destruct01_gate_closed, _gate_open (static), _gate_opening_anim, _gate_closing_anim (115 frames, 2 bones),
  _gate_open_destruct_anim (7 frames, 2 bones: the open leaves shake by 8-9 degrees and come back), _piece02_destruct02_gate_open (open leaves with a small notch).
Measured on vanilla: open = 94 degrees. Ours opens to OUVERT (default 88, the angle reached in the validated destruction) and the vanilla curves are scaled to it.
The bar (vanilla has none): one piece when shut; cut in the middle, each half follows its leaf when the gate opens. Not tested in game."""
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
OC = json.load(open(os.environ.get('VANILLA_OC', '/root/w/geo/kit2/vanilla_gate_open_close.json'))); OUVERT = float(os.environ.get('OUVERT', 88.0)); V_OPEN = 94.0; K = OUVERT / V_OPEN
def unwrap(a):
    out = [a[0]]
    for x in a[1:]:
        d = x - out[-1]
        while d > 180: d -= 360
        while d < -180: d += 360
        out.append(out[-1] + d)
    return out
def rel(name, side, ref):          # angle of the vanilla leaf on that side, relative to its closed position, per frame (degrees, signed)
    lv = min(OC[name]['leaves'], key=lambda l: abs(l['hinge_x'] - side * 4.5)); d = unwrap(lv['dir_deg'])
    closed = d[0] if ref == 'first' else (d[-1] if ref == 'last' else None)
    if closed is None:          # open-gate file: closed direction taken from the opening animation of the same side
        lo = min(OC['destruct01_gate_opening_anim']['leaves'], key=lambda l: abs(l['hinge_x'] - side * 4.5)); do = unwrap(lo['dir_deg']); return [x - d[0] + (do[-1] - do[0]) for x in d]
    return [x - closed for x in d]
LE = {}; ob = B[0][0]; (BX0, BX1), (BY0, BY1), (BZ0, BZ1) = bb(ob); bzm = 0.5 * (BZ0 + BZ1)
for nom, L in (('gauche', G), ('droit', D)):
    o = L[0][0]; (X0, X1), (Y0, Y1), (Z0, Z1) = bb(o); Xh = X0 if abs(X0) > abs(X1) else X1; s = 1.0 if Xh > 0 else -1.0; Xc = X1 if s < 0 else X0; side = 1.0 if Xh > 0 else -1.0
    bh = morceau(ob, [(Vector((0.0, 0, bzm)), Vector((side, 0.0, 0.0)), True)], 'barre_' + nom)
    # the leaf with a small notch on the meeting edge, for the broken open state (vanilla destruct02_gate_open: 164 triangles against 132, a dent on the edge)
    ym = 0.5 * (Y0 + Y1); p0 = (Vector((Xc, ym, Z0 + 2.5)), Vector((s * 0.25, 0.0, 1.0))); p1 = (Vector((Xc, ym, Z0 + 3.5)), Vector((-s * 0.3, 0.0, 1.0))); pu = (Vector((Xc + s * 0.32, ym, Z0 + 3.0)), Vector((s, 0.0, 0.2)))
    ent = [q for q in (morceau(o, [(p0[0], p0[1], False)], 'e'), morceau(o, [(p1[0], p1[1], True)], 'e'), morceau(o, [(p0[0], p0[1], True), (p1[0], p1[1], False), (pu[0], pu[1], True)], 'e')) if q is not None]
    LE[nom] = dict(o=o, bh=bh, ent=ent, Xh=Xh, Y0=Y0, side=side)
def pose(d, a_deg): T = Matrix.Translation((d['Xh'], d['Y0'], 0.0)); return T @ Matrix.Rotation(math.radians(a_deg), 4, 'Z') @ T.inverted()
def copie(o, M=None, nom=None):
    c = bpy.data.objects.new(nom or o.name, o.data.copy()); bpy.context.scene.collection.objects.link(c)
    if M is not None: c.data.transform(M)
    return c
O = ('/tmp/ve_noexp_%d' % os.getpid()) if os.environ.get('NOEXP') else O + '_comme_vanilla'; os.makedirs(O, exist_ok=True); stem = f'{O}/{KEY}_piece02'; rep = dict(key=KEY, open_deg=OUVERT, vanilla_open_deg=V_OPEN, files={})
def tri(objs): return sum(len(q.data.polygons) for q in objs)
# 1. shut, intact: the two leaves and the whole bar
parts = [copie(LE[n_]['o'], nom='vantail_' + n_) for n_ in LE] + [copie(ob, nom='barre')]
KD.export_static(stem + '_destruct01_gate_closed.rigid_model_v2', [(q, tvan) for q in parts], troot, 'piece02_destruct01', lods=False); rep['files']['destruct01_gate_closed'] = dict(meshes=len(parts), faces=tri(parts))
# 2. open, intact  /  6. open, broken (notched leaves)
for suffix, key, st in (('_destruct01_gate_open', 'o', 'piece02_destruct01'), ('_destruct02_gate_open', 'ent', 'piece02_destruct02')):
    parts = []
    for n_, d in LE.items():
        M = pose(d, rel('destruct01_gate_opening_anim', d['side'], 'first')[-1] * K)
        parts += [copie(q, M, 'vantail_' + n_) for q in ([d['o']] if key == 'o' else d['ent'])] + ([copie(d['bh'], M, 'barre_' + n_)] if d['bh'] is not None else [])
    KD.export_static(stem + suffix + '.rigid_model_v2', [(q, tvan) for q in parts], troot, st, lods=False); rep['files'][suffix[1:]] = dict(meshes=len(parts), faces=tri(parts))
# 3-5. animations: one bone per leaf (its half of the bar rides on it)
for name, ref in (('destruct01_gate_opening_anim', 'first'), ('destruct01_gate_closing_anim', 'last'), ('destruct01_gate_open_destruct_anim', None)):
    cust = []; info = []
    for n_, d in LE.items():
        ang = [a_ * K for a_ in rel(name, d['side'], ref)]
        if ref is None:          # the open leaves start from OUR open angle and take the vanilla shake
            base = rel('destruct01_gate_opening_anim', d['side'], 'first')[-1]; rr = rel(name, d['side'], None); ang = [base * K + (x - rr[0]) for x in rr]
        objs = [(copie(d['o'], nom='vantail_' + n_), tvan)] + ([(copie(d['bh'], nom='barre_' + n_), tvan)] if d['bh'] is not None else [])
        cust.append((objs, [pose(d, a_) for a_ in ang])); info.append(dict(leaf=n_, first=round(ang[0], 1), last=round(ang[-1], 1), extreme=round(max(ang, key=abs), 1), max_step=round(max(abs(ang[i + 1] - ang[i]) for i in range(len(ang) - 1)), 2)))
    nfr = OC[name]['frames']; KD.DUR = (nfr - 1) / float(FPS)
    KD.export_anim_model(stem + '_' + name + '.rigid_model_v2', stem + '_' + name + '.anim', [], troot, tvan, [], 7, customs=cust)
    rep['files'][name] = dict(frames=nfr, bones=len(cust), meshes=sum(len(o_) for o_, _ in cust), leaves=info)
json.dump(rep, open(f'{O}/vantaux_etats_report.json', 'w'), indent=1); print('ETATS', json.dumps(rep))
os._exit(0)

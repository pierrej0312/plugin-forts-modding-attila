# -*- coding: utf-8 -*-
"""Rigid-body simulation (Bullet, Blender) of the blocks of a wall fall. 7 Dec, author: 'on a pas l'impression d'avoir un eboulement realiste,
ca tombe tout droit. Il faut simuler un eboulement avec une vraie physique'.
Called by kit_destruction.export_anim_model when KD.PHYS is set. Nothing is exported from here: it returns, for each block, one Blender world
matrix per frame (pose of the block relative to its place in the wall), and the list of first impacts (time s, game x, y, z) for the sounds.
- each block = a proxy (convex hull of its vertices, shrunk a little so that neighbours do not start inside each other), ACTIVE body;
  it is held (kinematic) until its release frame, top and front first, then it is free; a small outward speed is given at release;
- what stays (static parts), the ground, the boxes of the neighbours (settings) = PASSIVE bodies;
- the scripted groups (specials: scree that slides out, foot that sinks...) = animated PASSIVE bodies that follow their script;
- second fall (collapse): once at rest, a block sinks into the heap, one after the other (the destroyed state does not have them)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def g2b(p): return (-p[0], -p[2], p[1])
def b2g(c): return (-c[0], c[2], -c[1])
def _hull(name, pts, shrink):
    c = sum(pts, Vector()) / len(pts); bm = bmesh.new()
    for p in pts: bm.verts.new((p - c) * shrink)
    r = bmesh.ops.convex_hull(bm, input=list(bm.verts)); junk = [e for e in r.get('geom_interior', []) + r.get('geom_unused', []) if isinstance(e, bmesh.types.BMVert)]
    if junk: bmesh.ops.delete(bm, geom=list(set(junk)), context='VERTS')
    vol = abs(bm.calc_volume()) if bm.faces else 0.0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); o.location = c; return o, c, vol
def _rb(o, kind, shape, coll):
    coll.objects.link(o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.rigidbody.object_add(type=kind)
    o.rigid_body.collision_shape = shape; return o.rigid_body
FORCED = set()        # names of the bones made by merge_buried: buried whatever their centre
def _heap(spec):
    V = []; F = []
    nm, cg, objs, dys = spec[0]
    if callable(dys): return None
    dy = dys[-1]; d = Vector(g2b(tuple(dy) if isinstance(dy, (tuple, list)) else (0.0, dy, 0.0)))
    for o_, _ in objs:
        n0 = len(V); V += [v.co + d for v in o_.data.vertices]; F += [tuple(n0 + i for i in q.vertices) for q in o_.data.polygons]
    return BVHTree.FromPolygons(V, F) if V else None
def _under(bvh, pts, tol=0.3):
    """True when the WHOLE block is under the final surface of the heap (every vertex, 0.3 m of tolerance). 7 Dec: the first test looked at the centre only;
    under a low heap (3.4 m, kit walls) a 5 m block has its centre under the surface and its top well above it: 'buried', merged with its neighbours and
    stripped of their shared faces, it showed as open shells (m4, m10b)."""
    for p in pts[::max(1, len(pts) // 60)]:
        h = bvh.ray_cast(Vector((p.x, p.y, 200.0)), Vector((0, 0, -1)))
        if h[0] is None or p.z > h[0].z + tol: return False
    return True
def merge_buried(groups, spec, kmax, dmg_tm):
    """groups = [(bone, game centre or None, [(object, settings)])]. The moving groups whose centre is under the final heap are merged into at most kmax groups
    (bands along the wall); faces of break shared by two merged blocks (same centre, same area, never seen) are removed. Returns (groups, bones to delete)."""
    FORCED.clear(); bvh = _heap(spec)
    if bvh is None: return groups, []
    bur = []
    for g in groups:
        if g[1] is None: continue
        pts = [o.matrix_world @ v.co for o, _ in g[2] for v in o.data.vertices]
        if not pts: continue
        c = sum(pts, Vector()) / len(pts)
        if _under(bvh, pts): bur.append((c.x, g))
    if len(bur) <= kmax: return groups, []
    bur.sort(key=lambda t: t[0]); per = int(math.ceil(len(bur) / float(kmax))); rm = []; keep_of = {}; tri0 = tri1 = 0
    seen = {}
    for _, g in bur:                                   # faces of break present twice among the buried blocks
        for o, tm in g[2]:
            if tm is not dmg_tm: continue
            for q in o.data.polygons:
                k = (round(q.center.x, 2), round(q.center.y, 2), round(q.center.z, 2), round(q.area, 2)); seen[k] = seen.get(k, 0) + 1
    for i in range(0, len(bur), per):
        band = [g for _, g in bur[i:i + per]]; head = band[0]; objs = []
        for g in band:
            for o, tm in g[2]:
                if tm is dmg_tm:
                    bm = bmesh.new(); bm.from_mesh(o.data); tri0 += sum(len(f.verts) - 2 for f in bm.faces)
                    kill = [f for f in bm.faces if seen.get((round(f.calc_center_median().x, 2), round(f.calc_center_median().y, 2), round(f.calc_center_median().z, 2), round(f.calc_area(), 2)), 0) >= 2]
                    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
                    tri1 += sum(len(f.verts) - 2 for f in bm.faces); bm.to_mesh(o.data); bm.free()
                objs.append((o, tm))
            if g is not head: rm.append(g[0])
        keep_of[head[0]] = objs; FORCED.add(head[0])
    out = []
    for g in groups:
        if g[0] in rm: continue
        out.append((g[0], g[1], keep_of[g[0]]) if g[0] in keep_of else g)
    print('PHYS buried merged', len(bur), '->', len(keep_of), 'groups ; break triangles', tri0, '->', tri1)
    return out, rm
def run(gm, statics, spec, collapse, seed, P, n, fps):
    sc = bpy.context.scene; rnd = random.Random(seed + 4242); made = []
    if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    rw = sc.rigidbody_world; coll = bpy.data.collections.new('phys'); sc.collection.children.link(coll); rw.collection = coll
    rw.substeps_per_frame = P.get('substeps', 12); rw.solver_iterations = P.get('iterations', 20); rw.point_cache.frame_start = 0; rw.point_cache.frame_end = n - 1
    sc.render.fps = int(fps); sc.frame_start = 0; sc.frame_end = n - 1; sc.frame_set(0)
    fr = P.get('friction', 0.85)
    # ---- passive: ground, neighbours, what stays
    gz = P.get('sol', 0.0)             # a thick box, not a plane: blocks went through a single 600 m quad (first run: 743 m of travel)
    o, _, _ = _hull('ph_sol', [Vector((x, y, z)) for x in (-300, 300) for y in (-300, 300) for z in (gz - 20.0, gz)], 1.0); b = _rb(o, 'PASSIVE', 'BOX', coll); b.friction = P.get('friction_sol', fr); b.restitution = 0.05; made.append(o)
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(P.get('boites', [])):
        c = [g2b((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; pts = [Vector(q) for q in c]
        o, _, _ = _hull('ph_boite%d' % i, pts, 1.0); b = _rb(o, 'PASSIVE', 'CONVEX_HULL', coll); b.friction = fr; made.append(o)
    for i, pts_ in enumerate(P.get('coques', [])):          # 18 Dec (terre-plein): passive convex hulls given by their points (game coordinates), e.g. the sloping ground outside
        o, _, _ = _hull('ph_coque%d' % i, [Vector(g2b(tuple(q))) for q in pts_], 1.0); b = _rb(o, 'PASSIVE', 'CONVEX_HULL', coll); b.friction = P.get('friction_sol', fr); made.append(o)
    for i, s in enumerate(statics):
        if len(s.data.polygons) == 0: continue
        o = bpy.data.objects.new('ph_stat%d' % i, s.data); o.matrix_world = s.matrix_world.copy(); b = _rb(o, 'PASSIVE', 'MESH', coll); b.friction = fr; b.use_margin = True; b.collision_margin = 0.0; made.append(o)
    # 7 Dec, second version. The scripted groups are NOT moving colliders any more: a mesh that slides or sinks through free blocks squeezed them against
    # what stays and threw them away (measured: 120 m/s, 829 m of travel). They are fixed: the first group of a second fall (the heap) at its FINAL place,
    # from the first frame (it is the slope the blocks roll down, even before it is seen); the others where they start.
    nk = 0; heap_bvh = None
    for idx, (nm, cg, objs, dys) in enumerate(spec):
        if callable(dys): continue
        if idx > 0 and P.get('sans_scriptes'): continue          # columns: their own remains (talus, lying slabs) are where the blocks start; as obstacles they threw 10 to 12 blocks out of 19
        dy = dys[-1] if (collapse and idx == 0) else dys[0]; d = Vector(g2b(tuple(dy) if isinstance(dy, (tuple, list)) else (0.0, dy, 0.0))); V = []; F = []
        for o_, _ in objs:
            if len(o_.data.polygons) == 0: continue
            o = bpy.data.objects.new('ph_fixe%d' % nk, o_.data); nk += 1; o.location = d; b = _rb(o, 'PASSIVE', 'MESH', coll); b.friction = fr; b.use_margin = True; b.collision_margin = 0.0; made.append(o)
            if collapse and idx == 0:
                n0 = len(V); V += [v.co + d for v in o_.data.vertices]; F += [tuple(n0 + i for i in q.vertices) for q in o_.data.polygons]
        if V: heap_bvh = BVHTree.FromPolygons(V, F)
    # ---- active: the blocks
    prox = []; info = []; clipped = set(); blk_bvh = []; serres = set()
    fix_bvh = [BVHTree.FromPolygons([(o_.matrix_world @ v.co if o_.name.startswith('ph_stat') else v.co + o_.location) for v in o_.data.vertices], [tuple(q.vertices) for q in o_.data.polygons]) for o_ in made if o_.name.startswith(('ph_stat', 'ph_fixe')) and len(o_.data.polygons)]
    for k, (nm, cg, objs) in enumerate(gm):
        pts = [o_.matrix_world @ v.co for o_, _ in objs for v in o_.data.vertices]
        if heap_bvh is not None:          # the body of a block that straddles the surface of the heap = only what is ABOVE it (a body that starts inside a mesh is thrown out: 180 m/s measured)
            up = []
            for p_ in pts:
                h = heap_bvh.ray_cast(Vector((p_.x, p_.y, 200.0)), Vector((0, 0, -1)))
                if h[0] is None or p_.z > h[0].z + 0.25: up.append(p_)
            if len(up) < len(pts):
                clipped.add(k)
                if len(up) >= 6 and max(q.z for q in up) - min(q.z for q in up) > 0.4: pts = up
                else: pts = None
        if pts is None:
            c = sum((o_.matrix_world @ v.co for o_, _ in objs for v in o_.data.vertices), Vector()) / sum(len(o_.data.vertices) for o_, _ in objs)
            o = bpy.data.objects.new('ph_bloc%d' % k, None); o.location = c; coll.objects.link(o); prox.append(o); made.append(o); info.append((c, -1.0)); continue
        # 7 Dec: the body of a block is the convex hull of its stone, shrunk. A block that is not convex (piece of an arch, L-shaped piece) has a hull that bites into
        # its neighbours or into what stays standing, and two bodies that start inside each other are thrown apart at release (m10b: 20 to 26 blocks out of 76 sent
        # to the plain fall). The hull is shrunk further (down to half of the usual size) until it touches neither the fixed meshes nor the bodies already made.
        s_ = P.get('retrait', 0.94)
        for essai in range(4):
            o, c, vol = _hull('ph_bloc%d' % k, pts, s_)
            if len(o.data.polygons) < 4: break
            tr = BVHTree.FromPolygons([v.co + c for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])
            if essai == 3 or not any(tr.overlap(t_) for t_ in fix_bvh + blk_bvh): blk_bvh.append(tr); break
            bpy.data.meshes.remove(o.data); s_ *= 0.8; serres.add(k)
        prox.append(o); made.append(o); info.append((c, vol))
    hs = [c.z for c, _ in info]; ys = [c.y for c, _ in info]; h0, h1 = min(hs), max(hs) + 1e-6; y0, y1 = min(ys), max(ys) + 1e-6
    r0, r1 = P.get('depart', (2, 45)); v0a, v0b = P.get('pousse', (0.6, 1.8)); rel = []
    buried = set()                     # blocks whose centre is under the final surface of the heap: they ARE the heap, they do not fall; they stay in place and are swallowed
    if heap_bvh is not None:
        for k, (c, vol) in enumerate(info):
            if vol < 0 or gm[k][0] in FORCED or _under(heap_bvh, [o_.matrix_world @ v.co for o_, _ in gm[k][2] for v in o_.data.vertices]): buried.add(k)
    for k, o in enumerate(prox):
        if k in buried: rel.append(0); continue
        c, vol = info[k]; u = 0.65 * (1.0 - (c.z - h0) / (h1 - h0)) + 0.15 * (1.0 - (c.y - y0) / (y1 - y0)) + 0.2 * rnd.random()      # top first, front (outside = Blender +Y) first, some disorder
        r = int(round(r0 + (r1 - r0) * min(1.0, max(0.0, u)))); r = max(3, r); rel.append(r)
        b = _rb(o, 'ACTIVE', 'CONVEX_HULL', coll); b.mass = max(50.0, 2200.0 * max(vol, 0.02)); b.friction = fr; b.restitution = P.get('rebond', 0.08)
        b.use_margin = True; b.collision_margin = 0.01; b.linear_damping = 0.03; b.angular_damping = P.get('amorti_rot', 0.12); b.use_deactivation = True
        v = Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(v0a, v0b), rnd.uniform(-0.2, 0.3)))                                            # outward push at release
        if gm[k][0].startswith('building.c'):           # 8 Dec: timber (roof strips, hoarding). Pushed harder, to the nearer side of the wall, so that it lands at the foot and not on what stays
            vb = rnd.uniform(*P.get('pousse_bois', (2.2, 3.6))); v = Vector((rnd.uniform(-0.6, 0.6), vb if c.y >= 0.5 * (y0 + y1) else -vb, rnd.uniform(0.0, 0.4)))
        o.location = c; o.keyframe_insert('location', frame=max(0, r - 3)); o.location = c + v * (2.0 / fps); o.keyframe_insert('location', frame=r - 1)
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        b.kinematic = True; b.keyframe_insert('kinematic', frame=r - 1); b.kinematic = False; b.keyframe_insert('kinematic', frame=r)
    # ---- run
    P0 = []; rec = [[] for _ in prox]
    for f in range(n):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for k, o in enumerate(prox):
            M = o.evaluated_get(dg).matrix_world.copy()
            if f == 0: P0.append(M.inverted())
            rec[k].append(M)
    mats = [[rec[k][f] @ P0[k] for f in range(n)] for k in range(len(prox))]
    # 14 Dec (m7 rebuilt): a 5.4 m walkway slab carried by a block moved 2.75 m in one frame at its release, a jump for
    # the frame control (anim_controle.py: 2.5 m) that the three tests below do not see (they follow the centre of the body). Fourth test: the largest move
    # in one frame of the corners of the box of the block.
    def _dmax(k):
        pts = [o_.matrix_world @ v.co for o_, _ in gm[k][2] for v in o_.data.vertices]
        if not pts: return 0.0
        lo = [min(p_[i_] for p_ in pts) for i_ in range(3)]; hi = [max(p_[i_] for p_ in pts) for i_ in range(3)]
        cs = [Vector((x_, y_, z_)) for x_ in (lo[0], hi[0]) for y_ in (lo[1], hi[1]) for z_ in (lo[2], hi[2])]
        return max(((mats[k][f + 1] @ c_) - (mats[k][f] @ c_)).length for f in range(n - 1) for c_ in cs)
    _DM = {k: _dmax(k) for k in range(len(prox)) if k not in buried}
    fous = [k for k in range(len(prox)) if k not in buried and (_DM[k] > P.get('deplacement_max', 2.2) or max((rec[k][f + 1].translation - rec[k][f].translation).length * fps for f in range(n - 1)) > P.get('vitesse_max', 30.0)
            or max(rec[k][f].translation.z for f in range(n)) > rec[k][0].translation.z + P.get('saut_max', 1.0)
            or max(math.degrees((rec[k][f + 1].to_3x3() @ rec[k][f].to_3x3().inverted()).to_quaternion().angle) for f in range(n - 1)) > P.get('rotation_max', 50.0))]      # ...or spun by more than 50 degrees in one frame (measured: 155)      # ...or thrown UP by more than 1 m (a stone does not jump)
    _why = {'speed': 0, 'up': 0, 'spin': 0, 'corner': 0}
    for k in fous:
        if max((rec[k][f + 1].translation - rec[k][f].translation).length * fps for f in range(n - 1)) > P.get('vitesse_max', 30.0): _why['speed'] += 1
        elif max(rec[k][f].translation.z for f in range(n)) > rec[k][0].translation.z + P.get('saut_max', 1.0): _why['up'] += 1
        elif max(math.degrees((rec[k][f + 1].to_3x3() @ rec[k][f].to_3x3().inverted()).to_quaternion().angle) for f in range(n - 1)) > P.get('rotation_max', 50.0): _why['spin'] += 1
        else: _why['corner'] += 1
    print('PHYS thrown, by reason', _why, 'release frames of the thrown', sorted(rel[k] for k in fous))
    gz_ = P.get('sol', 0.0)
    for k in fous:                       # safety: a block thrown faster than a free fall of 45 m, upwards, or spun like a top, is not shown that way. It gets a plain fall instead:
        r = max(rel[k], 3); c = info[k][0]; ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3), 0.0)).normalized(); w = rnd.uniform(0.6, 1.4)      # pushed outward, slow roll, down to the ground
        pts = [o_.matrix_world @ v.co for o_, _ in gm[k][2] for v in o_.data.vertices]; half = 0.35 * max(max(p_[i_] for p_ in pts) - min(p_[i_] for p_ in pts) for i_ in range(3))
        zmin = gz_ + half; hb = None
        if heap_bvh is not None: hb = heap_bvh
        seq = []; last = Matrix.Identity(4)
        for f in range(n):
            t = max(0.0, (f - r) / float(fps)); pos = c + Vector((0.0, 1.6 * t, -4.905 * t * t)); floor = zmin
            if hb is not None:
                h = hb.ray_cast(Vector((pos.x, pos.y, 200.0)), Vector((0, 0, -1)))
                if h[0] is not None: floor = max(floor, h[0].z + half)
            if pos.z <= floor and t > 0: seq.append(last); continue
            last = Matrix.Translation(pos) @ Matrix.Rotation(w * t, 4, ax) @ Matrix.Translation(-c); seq.append(last)
        mats[k] = seq; rec[k] = [m @ Matrix.Translation(c) for m in seq]
    # ---- impacts: first time a block that has fallen at least 1 m stops going down
    hits = []
    for k in range(len(prox)):
        zs = [rec[k][f].translation.z for f in range(n)]
        for f in range(rel[k] + 1, n - 1):
            if zs[0] - zs[f] > 1.0 and zs[f + 1] >= zs[f] - 0.01: t = rec[k][f].translation; g = b2g(tuple(t)); hits.append((f / float(fps), g[0], g[1], g[2])); break
    hits.sort()
    # ---- second fall: the blocks at rest sink into the heap, one after the other
    rest = []
    for k in range(len(prox)):
        fr_ = n - 1
        if k in buried: rest.append(0); continue
        for f in range(rel[k] + 8, n - 10):
            if (rec[k][f + 8].translation - rec[k][f].translation).length < 0.04: fr_ = f; break
        rest.append(fr_)
    if collapse:
        s0, s1 = P.get('enfonce', (120, 165)); dur = P.get('enfonce_duree', 30); c0, c1 = P.get('avale', (70, 110)); order = sorted(range(len(prox)), key=lambda k: rest[k])
        for i, k in enumerate(order):
            if k in buried: s = int(c0 + (c1 - c0) * rnd.random())                 # swallowed while the heap slides over it
            else: s = int(s0 + (s1 - s0) * i / max(1, len(order) - 1)); s = min(max(s, min(rest[k] + 6, s1)), n - 1 - dur)
            pts = [o_.matrix_world @ v.co for o_, _ in gm[k][2] for v in o_.data.vertices]; size = max(max(p[i_] for p in pts) - min(p[i_] for p in pts) for i_ in range(3))
            Ms = mats[k][s]
            # 7 Dec: deep enough to go under the ground wherever the block stopped. 'Its size + 1 m' left the top of large blocks in view at the end
            # (m10b: two blocks of 8 m still 1.8 m above the heap on the last frame, a pop at the change of state)
            depth = max(size + 1.0, max((Ms @ p).z for p in pts) - P.get('sol', 0.0) + 0.5)
            for f in range(s, n):
                u = min(1.0, (f - s) / float(dur)); mats[k][f] = Matrix.Translation((0, 0, -depth * u * u * (3 - 2 * u))) @ Ms
    moved = [(rec[k][-1].translation - rec[k][0].translation).length for k in range(len(prox))]
    spd = max((rec[k][f + 1].translation - rec[k][f].translation).length * fps for k in range(len(prox)) for f in range(n - 1)) if prox else 0.0
    low = [min(rec[k][f].translation.z for f in range(n)) for k in range(len(prox))]; print('PHYS under the ground (centre < -2 m)', sum(1 for z in low if z < -2.0), 'lowest', round(min(low), 1), 'max speed at frame 60', round(max((rec[k][61].translation - rec[k][60].translation).length * fps for k in range(len(prox))), 1))
    print('PHYS blocks', len(prox), 'buried', len(buried), 'bodies clipped by the heap', len(clipped), 'bodies shrunk further (overlap at start)', len(serres), 'thrown (plain fall instead)', len(fous), 'passive', len(made) - len(prox), 'release frames', min(rel), max(rel), 'rest frame median', sorted(rest)[len(rest) // 2], 'not at rest at the end', sum(1 for r in rest if r >= n - 11),
          'travel m min/median/max', round(min(moved), 2), round(sorted(moved)[len(moved) // 2], 2), round(max(moved), 2), 'max speed m/s', round(spd, 1), 'impacts', len(hits))
    # ---- clean up: nothing of the simulation stays in the scene that is exported
    sc.frame_set(0)
    for o in made:
        for c in list(o.users_collection): c.objects.unlink(o)
        bpy.data.objects.remove(o)
    bpy.ops.rigidbody.world_remove(); bpy.data.collections.remove(coll)
    return mats, hits

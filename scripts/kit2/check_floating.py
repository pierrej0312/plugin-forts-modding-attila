"""real floating test: every mesh island of a static model, rays cast down (and sideways) from its vertices against all the OTHER islands; an island floats when no vertex is within 0.12 m of other geometry or of the ground"""
import sys, os, json; sys.path.insert(0, '/root/w'); files = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import kit_destruction as KD, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, objs = KD.import_intact(f); V = []; T = []; isl = []
    for o in objs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002); bm.verts.ensure_lookup_table()
        base = len(V); V += [v.co.copy() for v in bm.verts]; seen = set()
        for f_ in bm.faces: T.append(tuple(base + v.index for v in f_.verts))
        for v in bm.verts:
            if v.index in seen: continue
            st = [v]; comp = []; seen.add(v.index)
            while st:
                a = st.pop(); comp.append(base + a.index)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b.index not in seen: seen.add(b.index); st.append(b)
            isl.append((o.name, comp))
        bm.free()
    owner = {}
    for i, (_, c) in enumerate(isl):
        for k in c: owner[k] = i
    out = []
    kd = KDTree(len(V))
    for i, p in enumerate(V): kd.insert(p, i)
    kd.balance()
    for i, (nm, c) in enumerate(isl):
        zs = [V[k].z for k in c]
        if min(zs) < 0.15: continue                     # touches the ground
        near = False
        for k in c:
            for _, j, d in kd.find_range(V[k], 0.12):
                if owner[j] != i: near = True; break
            if near: break
        if near: continue
        # not vertex-close: closest surface of the other islands
        tris = [t for t in T if owner[t[0]] != i]; mine = [t for t in T if owner[t[0]] == i]
        bvh = BVHTree.FromPolygons(V, tris, epsilon=0.05); bme = BVHTree.FromPolygons(V, mine, epsilon=0.05)
        if bme.overlap(bvh): continue                                  # faces touch or cross within 0.1 m: resting on / sunk into other geometry
        dmin = 9e9
        for k in c:
            r = bvh.find_nearest(V[k])
            if r[0] is not None: dmin = min(dmin, r[3])
        if dmin > 0.12:
            xs = [V[k].x for k in c]; ys = [V[k].y for k in c]
            out.append(dict(mesh=nm, verts=len(c), x=round(-(min(xs) + max(xs)) / 2, 2), y=round((min(zs) + max(zs)) / 2, 2), z=round(-(min(ys) + max(ys)) / 2, 2), size=round(max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)), 2), gap=round(dmin, 2)))
    print('FLOAT', os.path.basename(f), 'islands', len(isl), 'floating', len(out), json.dumps(sorted(out, key=lambda d: -d['size'])[:6]))
os._exit(0)

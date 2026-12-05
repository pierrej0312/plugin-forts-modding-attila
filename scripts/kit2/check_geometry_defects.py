"""measures on a rebuilt kit blend (LOD 0 as exported: triangulated): sliver triangles, open edges per object, coplanar overlapping faces"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict
f = sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f); dg = bpy.context.evaluated_depsgraph_get()
col = next(c for c in bpy.data.collections if c.name.endswith('_reconstruction')); out = {}
allT = []
for o in [o for o in col.all_objects if o.type == 'MESH']:
    bm = bmesh.new(); bm.from_object(o, dg); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    sl = []
    for t in bm.faces:
        e = sorted(x.calc_length() for x in t.edges); a = t.calc_area()
        if a < 1e-7: continue
        h = 2 * a / e[2]
        if h < 0.01 and e[2] > 0.5: sl.append((round(e[2], 2), round(h * 1000, 1), [round(c, 2) for c in (-t.calc_center_median().x, t.calc_center_median().z, -t.calc_center_median().y)]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    op = [e for e in bm.edges if len(e.link_faces) == 1]; e3 = [e for e in bm.edges if len(e.link_faces) > 2]
    zs = Counter(round((e.verts[0].co.z + e.verts[1].co.z) / 2) for e in op)
    out[o.name] = dict(tris=len(bm.faces), slivers=len(sl), worst=sorted(sl, key=lambda s: s[1])[:3], open_edges=len(op), open_len=round(sum(e.calc_length() for e in op), 1), open_by_height=dict(sorted(zs.items())[:12]), edges_3_faces=len(e3))
    for t in bm.faces: allT.append((o.name, [v.co.copy() for v in t.verts], t.normal.copy(), t.calc_area()))
    bm.free()
# coplanar overlapping faces (z-fighting risk): same plane within 3 mm, normals same direction, centres of one inside the other
V = []; T = []
for nm, vs, n, a in allT: T.append((len(V), len(V) + 1, len(V) + 2)); V += vs
bvh = BVHTree.FromPolygons(V, T); zf = Counter(); ex = {}
for i, (nm, vs, n, a) in enumerate(allT):
    if a < 0.02: continue
    c = (vs[0] + vs[1] + vs[2]) / 3
    for sgn in (1, -1):
        r = bvh.ray_cast(c + n * 0.004 * sgn + n * 1e-5 * sgn, -n * sgn, 0.0075)   # another face within 3.5 mm on either side
        if r[0] is not None and r[2] != i and abs(allT[r[2]][2].dot(n)) > 0.999 and allT[r[2]][2].dot(n) > 0:
            k = tuple(sorted((nm, allT[r[2]][0]))); zf[k] += 1; ex.setdefault(k, [round(q, 2) for q in (-c.x, c.z, -c.y)])
print('GEO', os.path.basename(f)); 
for k, v in out.items(): print('GEO  ', k, json.dumps(v))
print('GEO   coplanar same-facing faces within 3.5 mm:', {' / '.join(k): (v, ex[k]) for k, v in zf.items()})
os._exit(0)

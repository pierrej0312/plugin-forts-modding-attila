# Review, in the assembled citadel, of the faces listed by uv_scale_scan / uv_collapsed_scan: which ones can be seen once the neighbours are in place
import sys, os, math, json, random
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
W = '/root/w/geo/kit2'; random.seed(1)
src = open(f'{W}/cit_ensemble.py').read().split('\n'); sys.argv = ['x', '--', 'tout']
ns = {}; 
code = '\n'.join(l for l in src[6:24] if not l.startswith(('REPO', 'import bpy, io_scene', 'from io_scene')))
exec(code, ns); POSE = ns['POSE']
def M(org, ang): return Matrix.Translation((-org[0], -org[1], 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
K = 2.5; vs = []; tris = []; cand = []; owner = []
for k in POSE:
    fb, org, ang = POSE[k]; Mx = M(org, ang)
    with bpy.data.libraries.load(f'{W}/{fb}') as (s_, d_): d_.objects = list(s_.objects)
    for o in d_.objects:
        if o is None or o.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(Mx @ o.matrix_world); L = bm.loops.layers.uv.get('UVMap'); pierre = 'pierre' in o.name
        for fa in bm.faces:
            b = len(vs); pts = [v.co.copy() for v in fa.verts]; vs += pts; tris.append(list(range(b, b + len(pts)))); owner.append(k)
            if L is None or 'vantaux' in o.name or 'bois' in o.name: continue
            a = fa.calc_area(); zs = [p.z for p in pts]
            if a < 0.2: continue
            us = [l[L].uv for l in fa.loops]; du = max(u.x for u in us) - min(u.x for u in us); dv = max(u.y for u in us) - min(u.y for u in us)
            kind = None; w = []
            if (du < 1e-5) != (dv < 1e-5): kind = 'collapsed'
            elif pierre and a >= 0.3 and max(zs) >= 0.3:
                ls = list(fa.loops)
                for i in range(len(ls)):
                    p = ls[i]; q = ls[(i + 1) % len(ls)]; d3 = (p.vert.co - q.vert.co).length
                    if d3 < 0.25: continue
                    w.append(math.hypot(abs(p[L].uv.x - q[L].uv.x) * 2048, abs(p[L].uv.y - q[L].uv.y) * 4096) / d3)
                if w and max(w) > 0 and (min(w) < 100 / K or max(w) > 100 * K): kind = 'scale'
            if kind:
                # per-loop data to find WHERE the face is stretched: uv v (px) and height of each corner
                tl = [[t_.vert.co.copy() for t_ in tri] for tri in bm.calc_loop_triangles() if tri[0].face == fa] if False else None
                cand.append(dict(part=k, obj=o.name, kind=kind, area=a, n=fa.normal.copy(), c=fa.calc_center_median(), pts=pts, z=(min(zs), max(zs)), px=(min(w), max(w)) if w else (0, 0),
                                 uvz=sorted({(round(p.z, 2), round(l[L].uv.y * 4096, 1)) for p, l in zip(pts, fa.loops)})))
        bm.free()
b = len(vs); vs += [Vector((-400, -400, 0)), Vector((400, -400, 0)), Vector((400, 400, 0)), Vector((-400, 400, 0))]; tris.append([b, b + 1, b + 2, b + 3]); owner.append('sol')
T = BVHTree.FromPolygons(vs, tris)
dirs = []
for i in range(16):
    for el in (3, 12, 25, 40, 60, 80):
        a = math.radians(i * 22.5 + el); e = math.radians(el); dirs.append(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))))
out = []
for cd in cand:
    pts = cd['pts']; n = cd['n']; c = cd['c']; S = []
    for i in range(len(pts)):      # fan sampling
        p, q = pts[i], pts[(i + 1) % len(pts)]
        for _ in range(max(2, min(40, int(cd['area'] / len(pts) * 3)))):
            r1, r2 = random.random(), random.random()
            if r1 + r2 > 1: r1, r2 = 1 - r1, 1 - r2
            S.append(c + (p - c) * r1 + (q - c) * r2)
    seen = []; block = {}
    for p in S:
        if p.z < 0.05: continue
        o = p + n * 0.03; ok = False
        for d in dirs:
            if d.dot(n) <= 0.05: continue
            h = T.ray_cast(o, d, 600)
            if h[0] is None: ok = True; break
        if ok: seen.append(p.z)
        else:
            h = T.ray_cast(o, n, 600)
            if h[0] is not None: block[owner[h[2]]] = block.get(owner[h[2]], 0) + 1
    cd2 = dict(part=cd['part'], obj=cd['obj'], kind=cd['kind'], area=round(cd['area'], 2), n=[round(x, 2) for x in n], world=[round(-c.x, 2), round(-c.y, 2), round(c.z, 2)], scene=[round(x, 2) for x in c], z=[round(x, 2) for x in cd['z']], px=[round(x) for x in cd['px']],
               vis=round(len(seen) / max(1, len(S)), 2), vis_z=[round(min(seen), 2), round(max(seen), 2)] if seen else None, uvz=cd['uvz'][:12], hidden_by=block)
    out.append(cd2)
json.dump(out, open('/tmp/relec/faces.json', 'w'), indent=0)
print('candidates', len(out), 'visible', sum(1 for o in out if o['vis'] > 0))
os._exit(0)

# m10b (built on 6 Dec with straight2.py, not rebuilt): the two wall end faces left by the seat cuts carry the role 'dessus' (no texture height).
# Geometry untouched apart from one cut of those faces at the walkway level; UVs rewritten as kit2_lib does now: wall stone below 15 m, parapet stone above.
import bpy, bmesh, sys, os, math
from mathutils import Vector
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=SRC); n = 0
def vpx(px): return 1.0 - px / 4096.0
for o in bpy.data.objects:
    if o.type != 'MESH' or 'pierre' not in o.name: continue
    bm = bmesh.new(); bm.from_mesh(o.data); L = bm.loops.layers.uv.get('UVMap'); TG = bm.faces.layers.int.new('tg_uv'); todo = []
    for f in bm.faces:
        if abs(f.normal.z) > 0.3 or f.calc_area() < 1.0: continue
        zs = [v.co.z for v in f.verts]; vv = [l[L].uv.y for l in f.loops]
        if max(zs) - min(zs) > 1.0 and (max(vv) - min(vv)) * 4096 < 0.3 * (max(zs) - min(zs)) * 100 and min(zs) > 10.5: todo.append(f)
    if not todo: bm.free(); continue
    for f in todo: f[TG] = 1
    keys = [(f.normal.copy(), f.calc_center_median().dot(f.normal)) for f in todo]
    r = bmesh.ops.bisect_plane(bm, geom=todo + list({e for f in todo for e in f.edges}) + list({v for f in todo for v in f.verts}), plane_co=(0, 0, 15.0), plane_no=(0, 0, 1), clear_inner=False, clear_outer=False)
    bm.normal_update()
    for f in bm.faces:
        if abs(f.normal.z) > 0.3: continue
        if f[TG] != 1: continue
        zs = [v.co.z for v in f.verts]
        if min(zs) < 10.5: continue
        t = Vector((-f.normal.y, f.normal.x, 0)).normalized(); up = min(zs) >= 15.0 - 1e-4
        for l in f.loops:
            z = l.vert.co.z; l[L].uv = (l.vert.co.dot(t) / 20.48, vpx(248 - min(max(z - 15.0, 0.0), 2.4) * 100) if up else vpx(3320 - min(z, 15.2) * 100))
        n += 1; print(o.name, 'face', 'parapet' if up else 'courtine', 'z %.2f..%.2f' % (min(zs), max(zs)), 'area %.2f' % f.calc_area())
    bm.faces.layers.int.remove(TG); bm.to_mesh(o.data); bm.free(); o.data.update()
print('faces rewritten', n)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); os._exit(0)

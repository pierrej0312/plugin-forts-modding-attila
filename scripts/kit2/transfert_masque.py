"""18 Dec evening: m10b dirt baked again with its 18 Dec neighbours (m10b.sh -> trial blend + trial mask), but the trial blend has other dirt UVs than the
compiled m10b model. Instead of re-exporting m10b (destruction states, animations), the fresh dirt is carried over onto the dirt UVs of the compiled model:
every texel covered by a face of the target blend (UVMap_1) gets the 3D point of that face, the nearest face of the trial blend with the same normal,
its dirt UV there, and the trial mask value at that UV (bilinear). Texels not covered keep the target mask. The model is untouched.
usage: blender python transfert_masque.py -- <target_sale.blend> <target_mask.png> <trial_sale.blend> <trial_mask.png> <out_mask.png>"""
import sys, bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
A = sys.argv[sys.argv.index('--') + 1:]; TB, TM, SB, SM, OUT = A
def tris(path):
    bpy.ops.wm.open_mainfile(filepath=path); out = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or len(o.data.uv_layers) < 2: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces); uv = bm.loops.layers.uv[1]
        for f in bm.faces: out.append(([l.vert.co.copy() for l in f.loops], [Vector((l[uv].uv.x, l[uv].uv.y)) for l in f.loops], f.normal.copy()))
        bm.free()
    return out
S = tris(SB); T = tris(TB)
src = np.asarray(Image.open(SM).convert('L'), np.float32); H, W = src.shape
tgt = np.asarray(Image.open(TM).convert('L'), np.float32).copy()
tree = BVHTree.FromPolygons([v for t in S for v in t[0]], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(S))])
def samp(u, v):
    x = u * W - 0.5; y = (1 - v) * H - 0.5; x0 = int(np.floor(x)); y0 = int(np.floor(y)); fx = x - x0; fy = y - y0
    g = lambda xx, yy: src[min(max(yy, 0), H - 1), min(max(xx, 0), W - 1)]
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy
done = np.zeros((H, W), bool); n = 0; far = 0
for P, U, N in T:
    us = [u.x * W for u in U]; vs = [(1 - u.y) * H for u in U]
    x0, x1 = int(max(0, np.floor(min(us)))), int(min(W - 1, np.ceil(max(us)))); y0, y1 = int(max(0, np.floor(min(vs)))), int(min(H - 1, np.ceil(max(vs))))
    a = np.array([us[0], vs[0]]); b = np.array([us[1], vs[1]]); c = np.array([us[2], vs[2]]); den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-9: continue
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px, py = x + 0.5, y + 0.5
            l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den; l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den; l3 = 1 - l1 - l2
            if min(l1, l2, l3) < -0.02 or done[y, x]: continue
            p = P[0] * l1 + P[1] * l2 + P[2] * l3
            best = None
            for (co, nn, i, d) in (tree.find_nearest_range(p, 0.3) or [tree.find_nearest(p)]):
                if i is None: continue
                sc = d - 0.5 * nn.dot(N)
                if best is None or sc < best[0]: best = (sc, i, co, d)
            if best is None: continue
            if best[3] > 0.05: far += 1
            Ps, Us, _ = S[best[1]]; q = best[2]
            from mathutils.geometry import barycentric_transform as bt
            w = bt(q, Ps[0], Ps[1], Ps[2], Vector((Us[0].x, Us[0].y, 0)), Vector((Us[1].x, Us[1].y, 0)), Vector((Us[2].x, Us[2].y, 0)))
            tgt[y, x] = samp(w.x, w.y); done[y, x] = True; n += 1
Image.fromarray(np.clip(np.round(tgt), 0, 255).astype(np.uint8)).save(OUT)
print('TRANSFERT texels', n, '| point source a plus de 5 cm', far, '| ecart moyen avec le masque cible sur les texels repris', round(float(np.abs(tgt[done] - np.asarray(Image.open(TM).convert('L'), np.float32)[done]).mean()), 1))
import os; os._exit(0)

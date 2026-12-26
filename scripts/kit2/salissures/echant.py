# per citadel building, in the citadel frame (scene X = -x world, Y = -z world):
#   pts_<k><SUF>.npz : random samples on the faces (pos, nor, val 0..255 with 255 = clean, vis = not covered by another building within 0.6 m)
#   tex_<k>.npz      : per texel of the dirt mask (2048 x 1024): cover, pos, nor   (written once, the dirt UVs do not change)
import sys, os, math, json
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
W = '/root/w/geo/kit2'
src = open(f'{W}/cit_ensemble.py').read().split('\n'); sys.argv = ['x', '--', 'tout']; ns = {}
exec('\n'.join(l for l in src[6:24] if not l.startswith(('REPO', 'import bpy, io_scene', 'from io_scene'))), ns); POSE = ns['POSE']
def M(org, ang): return Matrix.Translation((-org[0], -org[1], 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
only = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else list(POSE)
SUF = os.environ.get('SUF', ''); MD = os.environ.get('MASKDIR', W)
bpy.ops.wm.read_factory_settings(use_empty=True)
BM = {}
for k, (fb, org, ang) in POSE.items():
    Mx = M(org, ang)
    with bpy.data.libraries.load(f'{W}/{fb}') as (s_, d_): d_.objects = list(s_.objects)
    L = []
    for o in d_.objects:
        if o is None or o.type != 'MESH' or 'chaine' in o.name: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(Mx @ o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces); L.append((bm, 'UVMap_1' in o.data.uv_layers))
    BM[k] = L
def bvh_others(k):
    b = bmesh.new()
    for k2, L in BM.items():
        if k2 == k: continue
        for bm, _ in L:
            me = bpy.data.meshes.new('t'); bm.to_mesh(me); b.from_mesh(me); bpy.data.meshes.remove(me)
    return BVHTree.FromBMesh(b)
def vis(bvh, P, N):
    out = np.ones(len(P), bool)
    for i in range(len(P)):
        p_ = Vector(P[i].tolist()); n_ = Vector(N[i].tolist())
        if bvh.ray_cast(p_ + n_ * 0.03, n_, 0.6)[0] is not None or bvh.ray_cast(p_ + n_ * 0.6, -n_, 0.62)[0] is not None: out[i] = False          # covered within 0.6 m, or flush against a neighbour
    return out
rng = np.random.default_rng(7)
for k in only:
    im = np.asarray(Image.open(f'{MD}/jerusalem_citadel_fort_{k}_dirtmask.png').convert('L'), np.float32); H, Wd = im.shape
    PP, NN, VV = [], [], []; tex = not os.path.exists(f'/tmp/sal0/tex_{k}.npz')
    if tex: TP = np.zeros((H, Wd, 3), np.float32); TN = np.zeros((H, Wd, 3), np.float32); TC = np.zeros((H, Wd), bool)
    for bm, has in BM[k]:
        if not has: continue
        uv = bm.loops.layers.uv['UVMap_1']
        for f in bm.faces:
            a = f.calc_area()
            if a < 1e-5: continue
            co = np.array([l.vert.co[:] for l in f.loops]); u = np.array([l[uv].uv[:] for l in f.loops]); nrm = np.array(f.normal[:])
            n = max(1, int(a * 30)); r = rng.random((n, 2)); m = r.sum(1) > 1; r[m] = 1 - r[m]; w = np.c_[1 - r.sum(1), r]
            p = w @ co; q = w @ u
            x = np.clip((q[:, 0] * Wd).astype(int), 0, Wd - 1); y = np.clip(((1 - q[:, 1]) * H).astype(int), 0, H - 1)
            PP.append(p); NN.append(np.tile(nrm, (n, 1))); VV.append(im[y, x])
            if tex:
                px = u[:, 0] * Wd - 0.5; py = (1 - u[:, 1]) * H - 0.5
                x0, x1 = int(math.floor(px.min())), int(math.ceil(px.max())); y0, y1 = int(math.floor(py.min())), int(math.ceil(py.max()))
                x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, Wd - 1); y1 = min(y1, H - 1)
                if x1 < x0 or y1 < y0: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                den = (py[1] - py[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (py[0] - py[2])
                if abs(den) < 1e-9: continue
                w0 = ((py[1] - py[2]) * (gx - px[2]) + (px[2] - px[1]) * (gy - py[2])) / den; w1 = ((py[2] - py[0]) * (gx - px[2]) + (px[0] - px[2]) * (gy - py[2])) / den; w2 = 1 - w0 - w1
                ins = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
                if not ins.any(): continue
                yy = gy[ins]; xx = gx[ins]; TP[yy, xx] = w0[ins][:, None] * co[0] + w1[ins][:, None] * co[1] + w2[ins][:, None] * co[2]; TN[yy, xx] = nrm; TC[yy, xx] = True
    P = np.concatenate(PP).astype(np.float32); N = np.concatenate(NN).astype(np.float32); V = np.concatenate(VV)
    bvh = bvh_others(k); v = vis(bvh, P, N)
    np.savez_compressed(f'/tmp/sal0/pts_{k}{SUF}.npz', pos=P, nor=N, val=V.astype(np.float32), vis=v)
    if tex: np.savez_compressed(f'/tmp/sal0/tex_{k}.npz', cover=TC, pos=TP, nor=TN)
    print(k, len(P), 'points | visibles', round(float(v.mean()), 3), '| moyenne visible', round(float(V[v].mean()), 1), '| texels', int(TC.sum()) if tex else '-', flush=True)
os._exit(0)

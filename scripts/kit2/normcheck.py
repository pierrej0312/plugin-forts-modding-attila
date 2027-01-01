# 27 Dec 2026: large flat faces whose vertex normals are far from the face normal, per LOD of a rigid_model_v2 (no Blender). usage: python3 normcheck.py <file> ... [AMIN=0.5 ANG=20 in the environment]
import sys, os, math, numpy as np
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2'); import rmv2_format as rf
AMIN = float(os.environ.get('AMIN', '0.5')); COS = math.cos(math.radians(float(os.environ.get('ANG', '20'))))
def check(path):
    out = []
    for l in rf.load(open(path, 'rb').read()).lods:
        n = 0; a = 0.0; t = 0; big = 0.0
        for md in l.models:
            me = md.mesh; P = np.asarray(me.positions, float)[:, :3]; N = np.asarray(me.normals, float)[:, :3]; I = np.asarray(me.indices).reshape(-1, 3); T = P[I]
            g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1) / 2; gn = g / np.maximum(2 * A, 1e-12)[:, None]; nl = np.maximum(np.linalg.norm(N, axis=1), 1e-9)
            c = np.einsum('tij,tj->ti', N[I] / nl[I][:, :, None], gn).min(axis=1); bad = (A >= AMIN) & (c < COS); n += int(bad.sum()); a += float(A[bad].sum()); t += len(I); big = max(big, float(A[bad].max()) if bad.any() else 0.0)
        out.append((t, n, round(a, 1), round(big, 1)))
    return out
if __name__ == '__main__':
    for p in sys.argv[1:]: print(os.path.basename(p)[-52:], '| per LOD (triangles, faces with averaged normals, their area m2, largest m2):', check(p))

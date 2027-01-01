# 27 Dec 2026: top height (game y) of a rigid_model_v2 LOD 0 at sample points (game x, z). usage as a module: H = Top(path); H(x, z)
import sys, numpy as np
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import rmv2_format as rf
class Top:
    def __init__(s, path, skip=()):
        m = rf.load(open(path, 'rb').read()); T = []
        for md in m.lods[0].models:
            tx = ' '.join(str(getattr(t, 'path', '')) for t in getattr(md.material, 'textures', []) or []) if hasattr(md, 'material') else ''
            if any(k in tx for k in skip): continue
            P = np.asarray(md.mesh.positions, dtype=float)[:, :3]; I = np.asarray(md.mesh.indices).reshape(-1, 3); T.append(P[I])
        s.T = np.concatenate(T); s.n = len(s.T)
    def __call__(s, x, z):
        A, B, C = s.T[:, 0], s.T[:, 1], s.T[:, 2]
        d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); ok = np.abs(d) > 1e-9; d = np.where(ok, d, 1.0)
        a = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / d; b = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / d; c = 1 - a - b
        m = ok & (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        if not m.any(): return None
        return float((a * A[:, 1] + b * B[:, 1] + c * C[:, 1])[m].max())

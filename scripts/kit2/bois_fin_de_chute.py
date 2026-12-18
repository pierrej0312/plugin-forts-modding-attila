"""18 Dec evening (author: 'oui' to fixing the timber that jumps at the end of the first fall).
In straight_toit, straight_stairs_door_toit and straight_hourds, some timber pieces of the fall animation (piece01_destruct01_anim) are still in view
on its last frame but do not exist in the damaged state (piece01_destruct02): they vanished when the game swapped to the damaged state.
They are added to the damaged state, at the pose of the last frame of the fall, on every LOD (static copies of the animated meshes:
positions and normal frame turned by the rigid motion of their bone, same UV; the animated format has no dirt UV, which then reads the
white texel (0,0) of the mask, i.e. clean wood). Nothing else changes. Not changed: the second fall (destruct02_anim) does not have them either,
so they disappear when the wall collapses.
usage: python3 bois_fin_de_chute.py <anim model .rigid_model_v2> <last frame json (anim_fin.py)> <damaged state in> <out> <mesh index,...>"""
import sys, types, copy, json
import numpy as np
D = '/root/w/rmv2_anim_blender_import_export-1.22.4/io_scene_rmv2'
pkg = types.ModuleType('io_scene_rmv2'); pkg.__path__ = [D]; sys.modules['io_scene_rmv2'] = pkg
import io_scene_rmv2.rmv2_format as F
AM, FIN, S, OUT, IDX = sys.argv[1:6]; idx = [int(x) for x in IDX.split(',')]
am = F.load(open(AM, 'rb').read()); fin = {f['name']: f for f in json.load(open(FIN))}; st = F.load(open(S, 'rb').read())
def kabsch(A, B):
    ca = A.mean(0); cb = B.mean(0); H = (A - ca).T @ (B - cb); U, S_, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T; t = cb - R @ ca; return R, t, float(np.abs((A @ R.T + t) - B).max())
def wood_template(lod):
    return next(m for m in lod.models if 'wood' in (m.material.get_texture(0) or ''))
new = []
for i in idx:
    src = am.lods[0].models[i]; Q = np.array(fin['building.%03d' % i]['pos'], np.float64); P = src.mesh.positions.astype(np.float64)
    R, t, res = kabsch(P, Q)
    if res > 0.02: raise SystemExit(f'mesh {i}: rigid fit {res:.3f} m, not a rigid piece')
    me = copy.deepcopy(src.mesh); n = len(me.positions)
    me.positions = (P @ R.T + t).astype(np.float32)
    for nm in ('normals', 'tangents', 'binormals'):
        v = getattr(me, nm).astype(np.float64); setattr(me, nm, (v @ R.T).astype(np.float32))
    if me.uv1 is None or len(me.uv1) != n: me.uv1 = np.zeros((n, 2), np.float32)
    me.bone_indices = np.zeros((n, 0), np.uint8); me.bone_weights = np.zeros((n, 0), np.float32); me.raw_block = None; me.extras = {}
    new.append((i, me, res))
for lod in st.lods:
    tpl = wood_template(lod)
    for i, me, res in new:
        m = copy.deepcopy(tpl); m.mesh = copy.deepcopy(me); m.bbox_min = None; m.bbox_max = None; lod.models.append(m)
open(OUT, 'wb').write(F.save(st))
print('BOIS', OUT.split('/')[-1], 'ajoutes', [(i, len(me.positions), round(res, 4)) for i, me, res in new], 'LODs', len(st.lods))

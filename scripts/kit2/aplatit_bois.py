"""18 Dec evening: the roof timbers of the falls (straight_toit, straight_stairs_door_toit, straight_hourds) have normals smoothed across the edges of
the boards (dark gradients, 9.3 m2 per wall). Each listed mesh is unwelded: every triangle gets its own corners, the normal of its face (turned to
the side of the old normals), tangent and binormal from its UV. Works on the rigid_model_v2 bytes, every LOD.
usage: python3 aplatit_bois.py <in> <out> <mesh index in LOD 0 or 'nouveaux:N' for the N last meshes of every LOD> """
import sys, types
import numpy as np
D = '/root/w/rmv2_anim_blender_import_export-1.22.4/io_scene_rmv2'
pkg = types.ModuleType('io_scene_rmv2'); pkg.__path__ = [D]; sys.modules['io_scene_rmv2'] = pkg
import io_scene_rmv2.rmv2_format as F
src, out, spec = sys.argv[1:4]; r = F.load(open(src, 'rb').read())
def flat(me):
    I = me.indices.reshape(-1, 3); k = I.ravel(); n = len(k)
    for nm in ('positions', 'normals', 'tangents', 'binormals', 'uv0', 'uv1', 'colours'):
        a = getattr(me, nm)
        if a is not None and len(a): setattr(me, nm, a[k].copy())
    for nm in ('bone_indices', 'bone_weights'):
        a = getattr(me, nm)
        if a is not None and a.shape[0]: setattr(me, nm, a[k].copy())
        elif a is not None: setattr(me, nm, np.zeros((n, a.shape[1] if a.ndim > 1 else 0), a.dtype))
    P = me.positions.reshape(-1, 3, 3).astype(np.float64); U = me.uv0.reshape(-1, 3, 2).astype(np.float64)
    e1 = P[:, 1] - P[:, 0]; e2 = P[:, 2] - P[:, 0]; fn = np.cross(e1, e2); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    old = me.normals.reshape(-1, 3, 3).astype(np.float64).mean(1); flip = (fn * old).sum(1) < 0
    fn[flip] *= -1.0          # winding against the normals (9.2 m2 of board faces seen from the back): the face keeps its normal and its winding is turned
    me.flipped = int(flip.sum())
    du1 = U[:, 1] - U[:, 0]; du2 = U[:, 2] - U[:, 0]; det = du1[:, 0] * du2[:, 1] - du2[:, 0] * du1[:, 1]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)
    T = (e1 * du2[:, 1:2] - e2 * du1[:, 1:2]) / det[:, None]; Bv = (e2 * du1[:, 0:1] - e1 * du2[:, 0:1]) / det[:, None]
    T -= fn * (T * fn).sum(1, keepdims=True); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    Bv -= fn * (Bv * fn).sum(1, keepdims=True); Bv /= np.maximum(np.linalg.norm(Bv, axis=1, keepdims=True), 1e-12)
    me.normals = np.repeat(fn, 3, 0).astype(np.float32); me.tangents = np.repeat(T, 3, 0).astype(np.float32); me.binormals = np.repeat(Bv, 3, 0).astype(np.float32)
    ix = np.arange(n).reshape(-1, 3); ix[flip] = ix[flip][:, [0, 2, 1]]
    me.indices = ix.ravel().astype(np.uint16); me.raw_block = None; me.extras = {}
    if n > 65535: raise SystemExit('trop de sommets')
cnt = 0
for lod in r.lods:
    if spec.startswith('nouveaux:'):
        sel = lod.models[-int(spec.split(':')[1]):]
    else:
        ids = [int(x) for x in spec.split(',')]; sel = [lod.models[i] for i in ids if i < len(lod.models)] if lod is r.lods[0] else []
    for m in sel: flat(m.mesh); m.bbox_min = None; m.bbox_max = None; cnt += 1
open(out, 'wb').write(F.save(r)); print('APLATI', out.split('/')[-1], cnt, 'maillages', 'faces retournees', sum(getattr(m.mesh, 'flipped', 0) for l in r.lods for m in l.models))

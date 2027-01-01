"""18 Dec evening (author: 'brancher la V4 sur les faces coupees des portes').
The faces that close the cuts of the broken gate leaves (hole of the ram, debris, notch of the open broken state) were made by vantaux_vanilla.py /
vantaux_etats.py with the UV of a neighbouring corner (front, back or edge of the leaf): their texture is smeared (anisotropy up to 10^11).
They now read zone V4 of jerusalem_fort_doors_atlas (splintered wood): u 0.5-1.0, band 968-1024 px (file v 0.9453-1.0, the file v is 1 - Blender v),
113.8 px per metre along the cut, the short side of each cut patch across the band (0.49 m = the leaf thickness).
Works on the rigid_model_v2 bytes (format layer of the add-on, byte-identical round trip checked): only the UV, tangent and binormal of the cut faces change;
a vertex shared with an uncut face is duplicated. Cut faces = UV inconsistent with the geometry (anisotropy > 2 or density outside 0.6-1.7 x 113.8 px/m)
AND UV triangle not found among the flagged faces of the intact leaves (the 72 small faces of the intact leaves with odd UV are original).
usage: python3 v4_faces_coupees.py <intact_closed> <intact_open> <in> <out> [<in> <out> ...]"""
import sys, types, math, random
import numpy as np
D = '/root/w/rmv2_anim_blender_import_export-1.22.4/io_scene_rmv2'
pkg = types.ModuleType('io_scene_rmv2'); pkg.__path__ = [D]; sys.modules['io_scene_rmv2'] = pkg
import io_scene_rmv2.rmv2_format as F
PX = 113.8; V0, V1 = 968 / 1024, 1.0; U0, U1 = 0.5, 1.0; M = 2.0          # margin in px
def faces(me):
    I = me.indices.reshape(-1, 3); P = me.positions[I].astype(np.float64); U = me.uv0[I].astype(np.float64) * np.array([2048, 1024])
    e1 = P[:, 1] - P[:, 0]; e2 = P[:, 2] - P[:, 0]; n = np.cross(e1, e2); A = np.linalg.norm(n, axis=1) / 2
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12); y = np.cross(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12), x)
    a = np.stack([(e1 * x).sum(1), (e1 * y).sum(1)], 1); b = np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], 1)
    du1 = U[:, 1] - U[:, 0]; du2 = U[:, 2] - U[:, 0]; det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)
    i00, i01, i10, i11 = b[:, 1] / det, -b[:, 0] / det, -a[:, 1] / det, a[:, 0] / det
    J00 = du1[:, 0] * i00 + du2[:, 0] * i10; J01 = du1[:, 0] * i01 + du2[:, 0] * i11; J10 = du1[:, 1] * i00 + du2[:, 1] * i10; J11 = du1[:, 1] * i01 + du2[:, 1] * i11
    s = J00 ** 2 + J01 ** 2 + J10 ** 2 + J11 ** 2; d = np.abs(J00 * J11 - J01 * J10); r = np.sqrt(np.maximum(s * s - 4 * d * d, 0))
    s1 = np.sqrt((s + r) / 2); s2 = np.sqrt(np.maximum((s - r) / 2, 0)); return I, P, A, s1, s2
def flag(me):
    I, P, A, s1, s2 = faces(me); an = s1 / np.maximum(s2, 1e-9); dens = np.sqrt(s1 * s2) / PX
    return ((an > 2.0) | (dens < 0.6) | (dens > 1.7)) & (A > 1e-7)
def sig(me, k):
    t = me.uv0[me.indices.reshape(-1, 3)[k]]; return tuple(sorted(tuple(np.round(q, 4)) for q in t))
def doors(r): return [m for l in r.lods for m in l.models if 'doors' in (m.material.get_texture(0) or '') or 'vantaux' in (m.material.get_texture(0) or '')]
REF = set()
for f in sys.argv[1:3]:
    for m in doors(F.load(open(f, 'rb').read())):
        fl = flag(m.mesh); REF |= {sig(m.mesh, k) for k in np.nonzero(fl)[0]}
rnd = random.Random(1212)
for src, dst in zip(sys.argv[3::2], sys.argv[4::2]):
    data = open(src, 'rb').read(); r = F.load(data); st = dict(faces=0, aire=0.0, patchs=0, sommets_dupliques=0, comprime=0)
    for m in doors(r):
        me = m.mesh; fl = flag(me); cut = np.array([fl[k] and sig(me, k) not in REF for k in range(len(fl))])
        if not cut.any(): continue
        I = me.indices.reshape(-1, 3).copy(); n0 = len(me.positions)
        # vertices used by both cut and uncut faces -> duplicated for the cut faces
        used_ok = set(I[~cut].ravel().tolist()); dup = {}
        cols = dict(positions=me.positions, normals=me.normals, tangents=me.tangents, binormals=me.binormals, uv0=me.uv0, uv1=me.uv1, colours=me.colours, bone_indices=me.bone_indices, bone_weights=me.bone_weights)
        add = []
        for k in np.nonzero(cut)[0]:
            for j in range(3):
                v = int(I[k, j])
                if v in used_ok:
                    if v not in dup: dup[v] = n0 + len(add); add.append(v)
                    I[k, j] = dup[v]
        if add:
            for nm, arr in cols.items():
                if arr is not None and len(arr) == n0: setattr(me, nm, np.concatenate([arr, arr[add]], 0))
            for nm, arr in list(me.extras.items()): me.extras[nm] = np.concatenate([arr, arr[add]], 0)
        st['sommets_dupliques'] += len(add)
        # each cut vertex must belong to one patch only: a vertex shared by two cut patches is also duplicated per patch below
        P = me.positions.astype(np.float64); ck = np.nonzero(cut)[0]
        ok_ = np.nonzero(~cut)[0]; cr = np.cross(P[I[ok_, 1]] - P[I[ok_, 0]], P[I[ok_, 2]] - P[I[ok_, 0]]); SGN = 1.0 if (cr * me.normals[I[ok_, 0]]).sum() >= 0 else -1.0          # winding of the file against its stored normals
        nrm = np.cross(P[I[ck, 1]] - P[I[ck, 0]], P[I[ck, 2]] - P[I[ck, 0]]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        # patches: cut faces connected through a shared position, normals within 10 degrees
        key = lambda v: tuple(np.round(P[v], 4)); vf = {}
        for a, k in enumerate(ck):
            for v in I[k]: vf.setdefault(key(v), []).append(a)
        lab = -np.ones(len(ck), int); npch = 0
        for a0 in range(len(ck)):
            if lab[a0] >= 0: continue
            lab[a0] = npch; pile = [a0]
            while pile:
                a = pile.pop()
                for v in I[ck[a]]:
                    for b in vf[key(v)]:
                        if lab[b] < 0 and nrm[a].dot(nrm[b]) > math.cos(math.radians(10)): lab[b] = npch; pile.append(b)
            npch += 1
        st['patchs'] += npch; owner = {}; extra = []
        for p in range(npch):
            fa = ck[lab == p]; vs = sorted(set(I[fa].ravel().tolist()))
            # a vertex already given to another patch is duplicated for this one
            for v in vs:
                if v in owner and owner[v] != p:
                    nv = len(me.positions) + len(extra); extra.append(v); vv = nv
                    for k in fa:
                        I[k][I[k] == v] = vv
            vs = sorted(set(I[fa].ravel().tolist()))
            for v in vs: owner[v] = p
            if extra:
                n1 = len(me.positions); ex = extra[:]
                for nm in ('positions', 'normals', 'tangents', 'binormals', 'uv0', 'uv1', 'colours', 'bone_indices', 'bone_weights'):
                    arr = getattr(me, nm)
                    if arr is not None and len(arr) == n1: setattr(me, nm, np.concatenate([arr, arr[ex]], 0))
                for nm, arr in list(me.extras.items()): me.extras[nm] = np.concatenate([arr, arr[ex]], 0)
                extra = []; P = me.positions.astype(np.float64)
            Q = P[vs]; c = Q.mean(0); nn = nrm[lab == p].mean(0); nn /= np.linalg.norm(nn) + 1e-12
            Qp = (Q - c) - np.outer((Q - c) @ nn, nn)
            w, ev = np.linalg.eigh(Qp.T @ Qp); s_ax = ev[:, 2]; t_ax = np.cross(nn, s_ax)
            s = Qp @ s_ax; t = Qp @ t_ax; ls_ = s.max() - s.min(); lt = t.max() - t.min()
            if lt > ls_: s, t, ls_, lt, s_ax, t_ax = t, s, lt, ls_, t_ax, s_ax
            bw = (V1 - V0) * 1024 - 2 * M; sc_t = min(1.0, bw / max(lt * PX, 1e-6)); st['comprime'] += int(sc_t < 0.999)
            uw = (U1 - U0) * 2048 - 2 * M; sc_s = min(1.0, uw / max(ls_ * PX, 1e-6))
            u0 = U0 * 2048 + M + rnd.uniform(0, max(0.0, uw - ls_ * PX * sc_s))
            uu = (u0 + (s - s.min()) * PX * sc_s) / 2048; vv = (V0 * 1024 + M + (t - t.min()) * PX * sc_t) / 1024
            me.uv0[vs, 0] = uu; me.uv0[vs, 1] = vv
            # tangent frame of the patch: tangent along +u (s), binormal along +v (t), both in the face plane
            Nf = nn * SGN          # flat normal of the cut (the old corners carried the smoothed normal of the face they were copied from)
            for v in vs:
                me.normals[v] = Nf; N = Nf; tg = s_ax - N * (s_ax @ N); tg /= np.linalg.norm(tg) + 1e-12
                bn = t_ax - N * (t_ax @ N); bn /= np.linalg.norm(bn) + 1e-12
                me.tangents[v] = tg; me.binormals[v] = bn
            st['faces'] += len(fa)
        I_all = I; me.indices = I_all.ravel().astype(np.uint16); me.raw_block = None
        A_ = faces(me)[2]; st['aire'] += float(A_[ck].sum())
        if len(me.positions) > 65535: raise SystemExit('trop de sommets')
    open(dst, 'wb').write(F.save(r))
    print('V4', dst.split('/')[-1], st, flush=True)

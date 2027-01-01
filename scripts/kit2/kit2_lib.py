import os
# -*- coding: utf-8 -*-
"""Finition commune des modeles reconstruits (doc 21) : apres les booleens, decoupes, roles, UV par zone d'atlas,
aretes vives, coutures, separation pierre / chemin. Repris de gh2_main.py (tour-porte) et rendu generique."""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, '/root/w/geo/gh2'); sys.path.insert(0, '/root/w/geo/clean')
import gh2_build as G, clean_geo as cg
from PIL import Image
RI, ROLES = G.RI, G.ROLES
ATLAS = '/root/w/atlas/user_v1/jerusalem_citadel_pierre_atlas_diffuse.png'
AW, AH = 2048, 4096

def noir_uv():
    """bloc 64x64 entierement transparent de P9 (RGB noir) : cible des UV des meurtrieres noircies"""
    im = np.asarray(Image.open(ATLAS).convert('RGBA')).astype(float); B = 64; best = None
    for y in range(3848, 4088 - B + 1, 8):
        for x in range(0, 2048 - B + 1, 8):
            blk = im[y:y + B, x:x + B]
            if blk[..., 3].max() > 2: continue
            m = blk[..., :3].mean()
            if best is None or m < best[0]: best = (m, x, y)
    return ((best[1] + B / 2) / AW, 1 - (best[2] + B / 2) / AH)

def finish(me, decor_fn=None, z_parapet_refs=(15.0,), bossage_slices=(10.08, 20.16)):
    """me : maillage issu des booleens (roles = indices de materiau). Renvoie (bm pierre, bm chemin, infos)."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    info = dict(non_manifold_apres_booleens=sum(1 for e in bm.edges if len(e.link_faces) != 2))
    if os.environ.get('NMDBG'): print('NMDBG', [([tuple(round(c, 3) for c in v.co) for v in e.verts], len(e.link_faces)) for e in bm.edges if len(e.link_faces) != 2][:12])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 and f.calc_center_median().z < -1.99], context='FACES')
    bmesh.ops.dissolve_limit(bm, angle_limit=0.004, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
    def role(f): return ROLES[f.material_index]
    def horiz(f): return abs(f.normal.z) > 0.75
    def bisect(faces, co, no):
        faces = [f for f in faces if f.is_valid]
        if not faces: return
        geom = list(set(faces) | {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no, clear_inner=False, clear_outer=False)
    bisect([f for f in bm.faces if not horiz(f) and role(f) not in ('voute', 'noir')], (0, 0, 0), (0, 0, 1))
    for z in bossage_slices: bisect([f for f in bm.faces if role(f) == 'bossage' and not horiz(f)], (0, 0, z), (0, 0, 1))
    # 16 Dec evening (author): plinth + batter of t1 and the m6 in the foundations zone (P8, 4.96 m tall), unfolded without stretch.
    # FOND_PIED = heights where a batter starts above a vertical plinth (comma list). The P8 coordinate s is measured along the profile:
    # s = z on a vertical face, s = zj + (z - zj) / sin(slope) on a batter starting at zj (zj = the largest listed height not above the face).
    # Faces are cut where s crosses a multiple of 4.96 and each slice is mapped on the whole zone. Without FOND_PIED nothing changes.
    FPIED = sorted(float(x) for x in os.environ.get('FOND_PIED', '').split(',') if x.strip())
    def fond_zj(f):
        zmin = min(v.co.z for v in f.verts); c = [z for z in FPIED if z <= zmin + 1e-3]; return max(c) if c else 0.0
    def fond_sin(f): return 1.0 if abs(f.normal.z) < 0.05 else math.sqrt(max(1e-6, 1 - f.normal.z ** 2))
    def fond_s(f, z):
        if abs(f.normal.z) < 0.05: return z
        zj = fond_zj(f); return zj + (z - zj) / fond_sin(f)
    if FPIED:
        for f0 in [f for f in bm.faces if (role(f) == 'fond' or max(v.co.z for v in f.verts) <= 0.001) and not horiz(f)]:
            if not f0.is_valid: continue
            zs = [v.co.z for v in f0.verts]; s0, s1 = fond_s(f0, min(zs)), fond_s(f0, max(zs)); vert = abs(f0.normal.z) < 0.05; zj = fond_zj(f0); sn = fond_sin(f0)
            cur = [f0]
            for k in range(math.floor(s0 / 4.96) + 1, math.ceil(s1 / 4.96)):
                zc = 4.96 * k if vert else zj + (4.96 * k - zj) * sn
                before = set(bm.faces); bisect(cur, (0, 0, zc), (0, 0, 1)); cur = [g for g in bm.faces if g not in before or g in cur]
    # 14 Dec (striped faces, doc 23w): a vertical face with the role 'dessus' has no texture height (end face left by a 'siege' cut): it is wall stone.
    # The 'courtine' zone stops at 15.2 m: a courtine face (or a face declared hidden, 'x', which is unfolded as courtine) that rises higher is cut at the walkway level and its upper part becomes 'parapet'.
    for f in bm.faces:
        if role(f) == 'dessus' and abs(f.normal.z) < 0.3: f.material_index = ROLES.index('courtine')
    zs_ = [z for z in z_parapet_refs if z <= 15.2 + 1e-6]
    if zs_ and os.environ.get('COURTINE_HAUTE', '1') == '1':
        zc = max(zs_)
        bisect([f for f in bm.faces if role(f) in ('courtine', 'x') and not horiz(f) and max(v.co.z for v in f.verts) > 15.2 + 1e-3 and min(v.co.z for v in f.verts) < zc - 1e-3], (0, 0, zc), (0, 0, 1))
        for f in bm.faces:
            if role(f) in ('courtine', 'x') and not horiz(f) and min(v.co.z for v in f.verts) >= zc - 1e-4 and max(v.co.z for v in f.verts) > 15.2 + 1e-3: f.material_index = ROLES.index('parapet')
    for f in [f for f in bm.faces if horiz(f) and role(f) not in ('walk', 'noir', 'voute')]:
        if not f.is_valid: continue
        co = np.array([v.co[:] for v in f.verts]); ex = co.max(0) - co.min(0)
        if min(ex[0], ex[1]) > 2.4:
            ax = 0 if ex[0] < ex[1] else 1; t = co[:, ax].min() + 2.4; cur = [f]
            while t < co[:, ax].max() - 1e-3:
                n = [0, 0, 0]; n[ax] = 1; c = [0, 0, 0]; c[ax] = t
                before = set(bm.faces); bisect(cur, c, n); cur = [g for g in bm.faces if g not in before or g in cur]; t += 2.4
    bm.normal_update()
    uvl = bm.loops.layers.uv.new('UVMap')
    fix = bm.faces.layers.int.new('uvfixe')       # 1 = UV deja poses par le decor (anneaux d'arc deplies en bande droite)
    D = decor_fn(bm) if decor_fn else []
    bm.normal_update()
    for nom, fs in D:
        fs = [f for f in fs if f.is_valid]
        if nom.startswith('fixe_'): continue          # the builder set the facing itself (open single quads: recalc cannot know the outside)
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        bv = [v.co for f in fs for e in f.edges if len(e.link_faces) == 1 for v in e.verts]
        q = sum(bv, Vector()) / max(1, len(bv))
        if sum(f.normal.dot(f.calc_center_median() - q) * f.calc_area() for f in fs) < 0:
            for f in fs: f.normal_flip()
    bm.normal_update()
    dec_of = {f: nom for nom, fs in D for f in fs if f.is_valid}
    RF = {}
    for f in bm.faces:
        r = role(f); zmax = max(v.co.z for v in f.verts)
        if r in ('walk', 'noir', 'voute'): RF[f] = r
        elif horiz(f): RF[f] = 'dessus'
        elif zmax <= 0.001 or r == 'fond': RF[f] = 'fond'
        elif r == 'x': RF[f] = 'courtine'
        else: RF[f] = r
    DARK = noir_uv()
    def vpx(px): return 1 - px / AH
    VERT = ('fond', 'bossage', 'courtine', 'parapet', 'corniche', 'cordon', 'claveaux')
    def tang(f):
        t = Vector((0, 0, 1)).cross(f.normal); t.z = 0
        return t.normalized() if t.length > 1e-6 else Vector((1, 0, 0))
    def pref(zmin):
        r = [z for z in z_parapet_refs if zmin > z - 0.1]
        return max(r) if r else min(z_parapet_refs)
    def vkey(f):
        r = RF[f]; zs = [v.co.z for v in f.verts]; zmin, zmax = min(zs), max(zs)
        if r == 'bossage': return (r, math.floor(((zmin + zmax) / 2) / 10.08))
        if r == 'courtine': return (r,)
        if r == 'fond': return (r, zmax <= 0.001, round(f.normal.z, 2))
        if r == 'parapet': return (r, pref(zmin), abs(f.normal.z) > 0.15, round(zmin, 2) if abs(f.normal.z) > 0.15 else 0)
        return (r, round(zmin, 3))
    T_ = {}; C_ = {}
    cand = [f for f in bm.faces if RF[f] in VERT and not dec_of.get(f, '').startswith('archivolte')]; cs = set(cand)
    for f0 in sorted(cand, key=lambda f: -f.calc_area()):
        if f0 in C_: continue
        T_[f0] = tang(f0); C_[f0] = 0.0; st = [f0]
        while st:
            g = st.pop(); kg = vkey(g)
            for e in g.edges:
                d = e.verts[1].co - e.verts[0].co
                if abs(d.z) < 0.3 * d.length: continue
                for h in e.link_faces:
                    if h in cs and h not in C_ and vkey(h) == kg:
                        T_[h] = tang(h); pt = e.verts[0].co; C_[h] = T_[g].dot(pt) + C_[g] - T_[h].dot(pt); st.append(h)
    vf = [f for f in bm.faces if RF[f] == 'voute']; seen = set(); VS = {}
    for f0 in vf:
        if f0 in seen: continue
        comp = []; st = [f0]; seen.add(f0)
        while st:
            g = st.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen and RF.get(h) == 'voute': seen.add(h); st.append(h)
        co = np.array([v.co[:] for g in comp for v in g.verts])
        nx = np.mean([abs(g.normal.x) for g in comp]); ny = np.mean([abs(g.normal.y) for g in comp]); ax = 0 if nx < ny else 1; cr = 1 - ax
        pts = sorted({(round(c[cr], 4), round(c[2], 4)) for c in co}); s = [0.0]
        for a, b in zip(pts[:-1], pts[1:]): s.append(s[-1] + math.dist(a, b))
        sm = dict(zip(pts, s))
        # 14 Dec (doc 23w): a vault whose axis is oblique in plan (tunnel of t2, bay on an oblique face) was unfolded along x or y and came out distorted.
        # Its axis is the horizontal direction the normals are perpendicular to; when that is x or y nothing changes.
        hn = np.array([[g.normal.x * g.calc_area() ** 0.5, g.normal.y * g.calc_area() ** 0.5] for g in comp]); ev, evec = np.linalg.eigh(hn.T @ hn); tx, ty = evec[:, 0]
        if os.environ.get('VOUTE_OBLIQUE', '1') == '1' and max(abs(tx), abs(ty)) < 0.9995 and ev[0] < 1e-4 * max(ev.sum(), 1e-9):      # one axis only: two vaults that cross (corner tower) keep the old unfolding
            if tx < 0: tx, ty = -tx, -ty
            prof = sorted({(round(float(-c[0] * ty + c[1] * tx), 3), round(float(c[2]), 3)) for c in co}); cl = [prof[0]]
            for q in prof[1:]:
                if math.dist(q, cl[-1]) > 2e-3: cl.append(q)
            s2 = [0.0]
            for q0, q1 in zip(cl[:-1], cl[1:]): s2.append(s2[-1] + math.dist(q0, q1))
            for g in comp: VS[g] = ('obl', (tx, ty), (cl, s2))
            continue
        for g in comp: VS[g] = (ax, cr, sm)
    def sfond(f, p, zmax):
        return p.z + 2.0 if (zmax <= 0.001 or abs(f.normal.z) < 0.05) else 2.0 + p.z / math.sqrt(max(1e-6, 1 - f.normal.z ** 2))
    # la zone P8 fait 4,96 m : si fondation + talus sont plus longs, on decale vers le bas (le pied enterre est ecrase, pas le haut visible)
    smax = max([sfond(f, v.co, max(w.co.z for w in f.verts)) for f in bm.faces if RF[f] == 'fond' for v in f.verts] or [0.0])
    FOFF = max(0.0, smax - 4.96); info['decalage_fond_m'] = round(FOFF, 3)
    FK_ = {}
    for f in bm.faces:
        r = RF[f]; zs = [v.co.z for v in f.verts]; zmin, zmax = min(zs), max(zs)
        if f[fix]: continue
        for l in f.loops:
            p = l.vert.co
            if r == 'noir': l[uvl].uv = DARK; continue
            if r == 'walk': l[uvl].uv = (p.x / 20.48, p.y / 10.24); continue
            if r == 'voute':
                if VS[f][0] == 'obl':
                    (tx, ty), (cl, s2) = VS[f][1], VS[f][2]; q = (-p.x * ty + p.y * tx, p.z); i_ = min(range(len(cl)), key=lambda i: (cl[i][0] - q[0]) ** 2 + (cl[i][1] - q[1]) ** 2)
                    l[uvl].uv = ((p.x * tx + p.y * ty) / 20.48, vpx(3320 - s2[i_] * 100)); continue
                ax, cr, sm = VS[f]; l[uvl].uv = (p[ax] / 20.48, vpx(3320 - sm[(round(p[cr], 4), round(p.z, 4))] * 100)); continue
            if r == 'dessus':
                co = np.array([v.co[:] for v in f.verts]); ex = co.max(0) - co.min(0); a = 0 if ex[0] >= ex[1] else 1; b = 1 - a
                l[uvl].uv = (p[a] / 20.48, vpx(760 - (p[b] - co[:, b].min()) * 100)); continue
            u = ((T_[f].dot(p) + C_[f]) if f in C_ else p.x) / 20.48
            if r == 'fond' and FPIED:
                if f not in FK_: zc_ = sum(v.co.z for v in f.verts) / len(f.verts); FK_[f] = math.floor(fond_s(f, zc_) / 4.96)
                l[uvl].uv = (u, vpx(3832 - (fond_s(f, p.z) - 4.96 * FK_[f]) * 100))
            elif r == 'fond':
                l[uvl].uv = (u, vpx(3832 - max(0.0, sfond(f, p, zmax) - FOFF) * 100))
            elif r == 'bossage':
                k = math.floor(((zmin + zmax) / 2) / 10.08); l[uvl].uv = (u, vpx(1784 - (p.z - 10.08 * k) * 100))
            elif r == 'courtine': l[uvl].uv = (u, vpx(3320 - min(p.z, 15.2) * 100))
            elif r == 'parapet':
                ref = pref(zmin)
                if abs(f.normal.z) > 0.15: ref = zmin if zmin - ref > 0.5 else ref
                l[uvl].uv = (u, vpx(248 - min(max(p.z - ref, 0.0), 2.4) * 100))
            elif r == 'corniche': l[uvl].uv = (u, vpx(376 - (p.z - zmin) * 100))
            elif r == 'cordon': l[uvl].uv = (u, vpx(440 - (p.z - zmin) * 100))
            elif r == 'claveaux': l[uvl].uv = (u, vpx(504 - (p.z - zmin) * 100))
    uv2 = bm.loops.layers.uv.new('UVMap_1')
    for f in bm.faces:
        for l in f.loops: l[uv2].uv = l[uvl].uv
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30))
    for f in bm.faces: f.smooth = True
    info['coutures'] = cg.mark_seams(bm, [uvl])
    walk = [f for f in bm.faces if RF[f] == 'walk']
    bw = bmesh.new(); uvw = bw.loops.layers.uv.new('UVMap'); uvw2 = bw.loops.layers.uv.new('UVMap_1'); vm = {}
    for f in walk:
        for v in f.verts:
            if v not in vm: vm[v] = bw.verts.new(v.co)
        try: nf = bw.faces.new([vm[v] for v in f.verts]); nf.smooth = True
        except ValueError:                                   # deux faces 'walk' sur les memes sommets (lame sans epaisseur) : signalee, la seconde est ignoree
            info.setdefault('walk_en_double', []).append([round(c, 2) for c in f.calc_center_median()] + [round(f.normal.z, 1), round(f.calc_area(), 2)]); continue
        for l, nl in zip(f.loops, nf.loops): nl[uvw].uv = l[uvl].uv; nl[uvw2].uv = l[uvl].uv
    bmesh.ops.delete(bm, geom=walk, context='FACES')
    for f in bm.faces: f.material_index = 0
    return bm, bw, info

def to_object(bm, name, col, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    t = o.modifiers.new('export_triangles', 'TRIANGULATE'); t.min_vertices = 5; t.quad_method = 'BEAUTY'; t.ngon_method = 'BEAUTY'
    return o

def anneau(bm, inn, out, to3d, wall, face, role='claveaux'):
    """anneau d'arc en bande de quads (face avant, chant exterieur, chant interieur), DEPLIE EN BANDE DROITE dans P4 claveaux :
    U = longueur le long de l'intrados, V = travers de l'anneau. inn / out : polylignes 2D ; to3d(p2d, profondeur) -> point 3D ;
    wall / face : profondeur du nu du mur et de la face de l'anneau. Appeler depuis decor_fn (le calque 'uvfixe' existe deja)."""
    uvl = bm.loops.layers.uv['UVMap']; fx = bm.faces.layers.int['uvfixe']; n = len(inn)
    VI0 = [bm.verts.new(to3d(p, wall)) for p in inn]; VI1 = [bm.verts.new(to3d(p, face)) for p in inn]
    VO0 = [bm.verts.new(to3d(p, wall)) for p in out]; VO1 = [bm.verts.new(to3d(p, face)) for p in out]
    S = [0.0]
    for a, b in zip(inn[:-1], inn[1:]): S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    wr = min(0.47, max(math.hypot(o[0] - i[0], o[1] - i[1]) for i, o in zip(inn, out))); ep = abs(face - wall); fs = []
    def put(vs, vals):
        f = bm.faces.new(vs); f.material_index = RI[role]; f[fx] = 1; fs.append(f)
        for l in f.loops: u, px = vals[l.vert]; l[uvl].uv = (u / 20.48, 1 - px / 4096)
    for i in range(n - 1):
        put((VI1[i], VO1[i], VO1[i + 1], VI1[i + 1]), {VI1[i]: (S[i], 504), VO1[i]: (S[i], 504 - wr * 100), VO1[i + 1]: (S[i + 1], 504 - wr * 100), VI1[i + 1]: (S[i + 1], 504)})
        put((VO1[i], VO0[i], VO0[i + 1], VO1[i + 1]), {VO1[i]: (S[i] + 7.3, 504), VO0[i]: (S[i] + 7.3, 504 - ep * 100), VO0[i + 1]: (S[i + 1] + 7.3, 504 - ep * 100), VO1[i + 1]: (S[i + 1] + 7.3, 504)})
        put((VI0[i], VI1[i], VI1[i + 1], VI0[i + 1]), {VI0[i]: (S[i] + 3.1, 504 - ep * 100), VI1[i]: (S[i] + 3.1, 504), VI1[i + 1]: (S[i + 1] + 3.1, 504), VI0[i + 1]: (S[i + 1] + 3.1, 504 - ep * 100)})
    if (Vector(to3d(inn[0], wall)) - Vector(to3d(inn[-1], wall))).length > 1e-4:          # 5 Dec: both ends of an open ring are closed (they were open underneath, seen from below); a closed ring has no end
        for i, rev in ((0, False), (n - 1, True)):
            q = (VI0[i], VO0[i], VO1[i], VI1[i]); put(q[::-1] if rev else q, {VI0[i]: (S[i] + 5.2, 504 - ep * 100), VO0[i]: (S[i] + 5.2 + wr, 504 - ep * 100), VO1[i]: (S[i] + 5.2 + wr, 504), VI1[i]: (S[i] + 5.2, 504)})
    for f in fs[-2:]: f.normal_update()
    return fs

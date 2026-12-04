# Nettoyage de geometrie d'un modele importe (rmv2 -> Blender) : faces enterrees, recouvrements, jonctions en T,
# soudure "manifold seulement" (les pieces qui se touchent restent des pieces distinctes), triangles -> quads,
# aretes vives + coutures UV. Les UV (toutes les couches) sont conserves par face.
# usage : python clean_geo.py -- <in.blend> <collection source> <collection sortie> <out.blend> [decalage_x]
import bpy, bmesh, sys, os, math, json
import numpy as np
from collections import defaultdict
from mathutils import Vector

EPS = 0.001          # 1 mm : meme position
OFF = 0.004          # recul des points d'essai le long de la normale
CACHE = None
NDIR = 600           # directions d'essai sur la sphere

def tri_arrays(objs):
    T = []; owner = []
    for oi, o in enumerate(objs):
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world)
        co = np.empty(len(me.vertices) * 3, 'f8'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        tv = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', tv)
        tp = np.empty(len(me.loop_triangles), 'i4'); me.loop_triangles.foreach_get('polygon_index', tp)
        T.append(co[tv.reshape(-1, 3)]); owner += [(oi, int(p)) for p in tp]
    return np.concatenate(T), owner

def winding(P, T, chunk=400):
    """nombre d'enroulement generalise (angle solide / 4 pi) de chaque point P par rapport aux triangles T"""
    W = np.zeros(len(P))
    for i in range(0, len(P), chunk):
        p = P[i:i + chunk][:, None, :]
        a = T[None, :, 0] - p; b = T[None, :, 1] - p; c = T[None, :, 2] - p
        la = np.linalg.norm(a, axis=2); lb = np.linalg.norm(b, axis=2); lc = np.linalg.norm(c, axis=2)
        det = np.einsum('ijk,ijk->ij', a, np.cross(b, c))
        den = la * lb * lc + np.einsum('ijk,ijk->ij', a, b) * lc + np.einsum('ijk,ijk->ij', b, c) * la + np.einsum('ijk,ijk->ij', c, a) * lb
        W[i:i + chunk] = (2 * np.arctan2(det, den)).sum(1) / (4 * math.pi)
    return W

def samples(tri):
    a, b, c = tri; W = [(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.97, .015, .015), (.015, .97, .015), (.015, .015, .97), (.49, .49, .02), (.02, .49, .49), (.49, .02, .49),
         (.74, .24, .02), (.24, .74, .02), (.02, .74, .24), (.02, .24, .74), (.74, .02, .24), (.24, .02, .74)]
    return [u * a + v * b + w * c for u, v, w in W]

def stats(me):
    bm = bmesh.new(); bm.from_mesh(me)
    pos = np.array([v.co[:] for v in bm.verts]) if bm.verts else np.zeros((0, 3))
    r = dict(sommets=len(bm.verts), positions=len(np.unique(np.round(pos / EPS).astype(np.int64), axis=0)) if len(pos) else 0,
             faces=len(bm.faces), tri=sum(len(f.verts) == 3 for f in bm.faces), quad=sum(len(f.verts) == 4 for f in bm.faces), ngon=sum(len(f.verts) > 4 for f in bm.faces),
             aretes_ouvertes=sum(len(e.link_faces) == 1 for e in bm.edges), aretes_3_faces=sum(len(e.link_faces) > 2 for e in bm.edges),
             aire=round(sum(f.calc_area() for f in bm.faces), 1))
    r['sommets_par_point'] = round(r['sommets'] / max(1, r['positions']), 2)
    # pieces (composantes connexes)
    seen = set(); n = 0; closed = 0
    for f in bm.faces:
        if f.index in seen: continue
        n += 1; st = [f]; seen.add(f.index); ok = True
        while st:
            g = st.pop()
            for e in g.edges:
                if len(e.link_faces) != 2: ok = False
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        closed += ok
    r['pieces'] = n; r['pieces_fermees'] = closed; bm.free(); return r

def pkey(co): return (int(round(co[0] / EPS)), int(round(co[1] / EPS)), int(round(co[2] / EPS)))

def fix_T(bm):
    """coupe les aretes libres aux points ou une autre arete libre s'arrete dessus (jonctions en T)"""
    total = 0
    for _ in range(4):
        pe = defaultdict(list)
        for e in bm.edges:
            k = tuple(sorted((pkey(e.verts[0].co), pkey(e.verts[1].co)))); pe[k].append(e)
        libres = [es[0] for k, es in pe.items() if sum(len(e.link_faces) for e in es) == 1]
        if not libres: break
        P = np.unique(np.array([v.co[:] for e in libres for v in e.verts]).round(4), axis=0)
        n = 0
        for e in libres:
            if not e.is_valid: continue
            a = np.array(e.verts[0].co); b = np.array(e.verts[1].co); d = b - a; L = np.linalg.norm(d)
            if L < 3 * EPS: continue
            t = (P - a) @ d / (L * L); dist = np.linalg.norm(P - a - np.outer(t, d), axis=1)
            sel = np.where((dist < EPS) & (t * L > 2 * EPS) & ((1 - t) * L > 2 * EPS))[0]
            if not len(sel): continue
            ts = sorted(set(round(float(x), 6) for x in t[sel])); va, vb = e.verts[0], e.verts[1]; cur = e; t0 = 0.0
            for ti in ts:
                fac = (ti - t0) / (1 - t0)
                ne, nv = bmesh.utils.edge_split(cur, va, fac)
                nv.co = Vector(a + d * ti); n += 1
                cur = next(ed for ed in nv.link_edges if ed.other_vert(nv) is vb); va = nv; t0 = ti
        total += n
        if n == 0: break
    return total

def weld_manifold(bm):
    """soude les sommets superposes uniquement a travers les aretes partagees par exactement 2 faces de sens coherent"""
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    par = list(range(len(bm.verts)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    pe = defaultdict(list)
    for f in bm.faces:
        for l in f.loops:
            a, b = l.vert, l.link_loop_next.vert; ka, kb = pkey(a.co), pkey(b.co)
            if ka == kb: continue
            pe[(ka, kb) if ka < kb else (kb, ka)].append((a, b, ka < kb))
    multi = 0; incoh = 0
    for k, lst in pe.items():
        if len(lst) == 2:
            (a1, b1, s1), (a2, b2, s2) = lst
            if s1 == s2: incoh += 1; continue
            for x, y in ((a1, b2), (b1, a2)):
                rx, ry = find(x.index), find(y.index)
                if rx != ry: par[rx] = ry
        elif len(lst) > 2: multi += 1
    tm = {}
    for v in bm.verts:
        r = find(v.index)
        if r != v.index: tm[v] = bm.verts[r]
    bmesh.ops.weld_verts(bm, targetmap=tm)
    return dict(aretes_a_3_faces_non_soudees=multi, aretes_sens_incoherent=incoh)

def mark_seams(bm, layers):
    n = 0
    for e in bm.edges:
        s = False
        if len(e.link_faces) == 2:
            l1, l2 = e.link_loops[0], e.link_loops[1]
            for uv in layers:
                # l1 : vert -> next ; l2 parcourt l'arete dans l'autre sens
                if l1.vert is l2.vert: p = (l1, l2), (l1.link_loop_next, l2.link_loop_next)
                else: p = (l1, l2.link_loop_next), (l1.link_loop_next, l2)
                for x, y in p:
                    if (x[uv].uv - y[uv].uv).length > 1e-4: s = True
        e.seam = s; n += s
    return n

def classify(T, occ):
    """classe de chaque triangle : F (vu de face), B (vu seulement de dos = trou en jeu), FB (vu des deux cotes), cache"""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for t in occ for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(occ))])
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    lo = occ.reshape(-1, 3).min(0); hi = occ.reshape(-1, 3).max(0)
    k = np.arange(NDIR) + .5; phi = np.arccos(1 - 2 * k / NDIR); th = math.pi * (1 + 5 ** .5) * k
    SPH = np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)
    k2 = np.arange(2500) + .5; phi2 = np.arccos(1 - 2 * k2 / 2500); th2 = math.pi * (1 + 5 ** .5) * k2
    SPH2 = np.stack([np.cos(th2) * np.sin(phi2), np.sin(th2) * np.sin(phi2), np.cos(phi2)], 1)
    def esc(p, n, sous=False, fin=False):
        c = 0; S = SPH2 if fin else SPH
        for d in S[S @ n > 0.01]:
            if bvh.ray_cast(Vector(p), Vector(d))[0] is None:
                if d[2] < -1e-3 and not sous:
                    t = (lo[2] - p[2]) / d[2]; q = p + d * t
                    if lo[0] < q[0] < hi[0] and lo[1] < q[1] < hi[1]: continue
                c += 1
                if c >= (1 if fin else 3): return True
        return False
    def dense(tri):
        a, b, c = tri; out = samples(tri); L = max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)); m = int(min(14, L / 0.5))
        for i in range(1, m):
            for j in range(1, m - i): out.append(a + (b - a) * (i / m) + (c - a) * (j / m))
        g = (a + b + c) / 3
        for p, q in ((a, b), (b, c), (c, a)):          # le long de chaque bord, a 5 cm et 20 cm a l'interieur
            Le = np.linalg.norm(q - p); n_e = int(min(40, max(1, Le / 0.5)))
            for kk in range(n_e):
                x = p + (q - p) * ((kk + .5) / n_e); v = g - x; lv = np.linalg.norm(v)
                if lv < 1e-6: continue
                for off in (0.05, 0.2):
                    if off < lv: out.append(x + v / lv * off)
        return out
    # rayons venus de l'exterieur (vues orthographiques tout autour) : toute face touchee en premier est visible
    seenF = set(); seenB = set()
    keyT = defaultdict(list)
    for i, t in enumerate(T): keyT[tuple(sorted(tuple(np.round(p, 3)) for p in t))].append(i)
    occ2T = [keyT.get(tuple(sorted(tuple(np.round(p, 3)) for p in t)), []) for t in occ]
    No = np.cross(occ[:, 1] - occ[:, 0], occ[:, 2] - occ[:, 0])
    cen = (lo + hi) / 2; Rr = float(np.linalg.norm(hi - lo))
    for el in (2, 6, 12, 25, 45, 70, 88):
        for az in range(0, 360, 10):
            e = math.radians(el); z = math.radians(az + 3.3); d = -Vector((math.cos(e) * math.cos(z), math.cos(e) * math.sin(z), math.sin(e)))
            r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d).normalized()
            for i in range(90):
                for j in range(90):
                    h = bvh.ray_cast(Vector(cen) - d * Rr * 1.5 + r * (((i + .37) / 90 - .5) * Rr) + u * (((j + .53) / 90 - .5) * Rr), d)
                    if h[0] is None or h[0].z < 0: continue
                    for ti in occ2T[h[2]]:          # jumeaux eventuels : le cote vu depend du sens de chacun
                        (seenB if float(N[ti] @ np.array(d)) > 0 else seenF).add(ti)
    cls = []
    for i in range(len(T)):
        F = i in seenF; B = i in seenB
        if A[i] > 1e-8 and not (F and B):
            sous = T[i][:, 2].max() <= 0.05          # fondations : le terrain peut etre plus bas, on ne suppose pas de sol
            for s in dense(T[i]):
                if not F and esc(s + N[i] * OFF, N[i], sous): F = True
                if not B and esc(s - N[i] * OFF, -N[i]): B = True
                if F and B: break
            if not F and not B:          # avant de declarer une face cachee : second essai, 6000 directions, un seul rayon suffit
                for s in dense(T[i]):
                    if esc(s + N[i] * OFF, N[i], sous, True): F = True; break
                    if esc(s - N[i] * OFF, -N[i], False, True): B = True; break
        cls.append(('F' if F else '') + ('B' if B else '') or 'cache')
    return cls, N, A

def ext_hits(T, occ):
    """nombre de rayons exterieurs (vues orthographiques tout autour, au-dessus du sol) touchant chaque triangle de face / de dos"""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for t in occ for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(occ))])
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    keyT = defaultdict(list)
    for i, t in enumerate(T): keyT[tuple(sorted(tuple(np.round(p, 3)) for p in t))].append(i)
    occ2T = [keyT.get(tuple(sorted(tuple(np.round(p, 3)) for p in t)), []) for t in occ]
    lo = occ.reshape(-1, 3).min(0); hi = occ.reshape(-1, 3).max(0); cen = (lo + hi) / 2; Rr = float(np.linalg.norm(hi - lo))
    HF = np.zeros(len(T), int); HB = np.zeros(len(T), int)
    for el in (2, 6, 12, 25, 45, 70, 88):
        for az in range(0, 360, 10):
            e = math.radians(el); z = math.radians(az + 3.3); d = -Vector((math.cos(e) * math.cos(z), math.cos(e) * math.sin(z), math.sin(e)))
            r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d).normalized(); dn = np.array(d)
            for i in range(80):
                for j in range(80):
                    h = bvh.ray_cast(Vector(cen) - d * Rr * 1.5 + r * (((i + .37) / 80 - .5) * Rr) + u * (((j + .53) / 80 - .5) * Rr), d)
                    if h[0] is None or h[0].z < 0: continue
                    for ti in occ2T[h[2]]:
                        if float(N[ti] @ dn) > 0: HB[ti] += 1
                        else: HF[ti] += 1
    return HF, HB

def clean_piece(objs, report, occ=None, remove_hidden=True):
    """objs : les maillages d'une meme piece (pierre + chemin). Modifie les maillages sur place."""
    T, owner = tri_arrays(objs)
    cf = CACHE + '_' + objs[0].name.split('.')[0] + '_%d.json' % len(T) if CACHE else None
    if cf and os.path.exists(cf):
        cls = json.load(open(cf)); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    else:
        cls, N, A = classify(T, T if occ is None else occ)
        if cf: json.dump(cls, open(cf, 'w'))
    pc = defaultdict(set)
    for i, ow in enumerate(owner): pc[ow].add(cls[i])
    hid = {ow: (c == {'cache'}) and remove_hidden for ow, c in pc.items()}
    ap = defaultdict(float)
    for i, ow in enumerate(owner): ap[ow] += A[i]
    # composantes de sens coherent (faces reliees par une arete commune parcourue en sens opposes)
    ids = {ow: k for k, ow in enumerate(pc)}; par = list(range(len(ids)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    pe = defaultdict(list)
    for oi, o in enumerate(objs):
        me = o.data; M = o.matrix_world
        for pol in me.polygons:
            vs = [pkey(M @ me.vertices[v].co) for v in pol.vertices]
            for x, y in zip(vs, vs[1:] + vs[:1]):
                if x != y: pe[(x, y) if x < y else (y, x)].append(((oi, pol.index), x < y))
    for k, lst in pe.items():
        if len(lst) == 2 and lst[0][1] != lst[1][1] and lst[0][0] in ids and lst[1][0] in ids:
            ra, rb = find(ids[lst[0][0]]), find(ids[lst[1][0]])
            if ra != rb: par[ra] = rb
    HF, HB = ext_hits(T, T if occ is None else occ)
    hf = defaultdict(int); hb = defaultdict(int)
    for i, ow in enumerate(owner): hf[ow] += int(HF[i]); hb[ow] += int(HB[i])
    # face retournee = vue par les rayons exterieurs uniquement de dos, et franchement (>= 5 impacts par m2, pas a travers un petit jour)
    flip = set(ow for ow in pc if hf[ow] == 0 and hb[ow] >= 3 and hb[ow] / max(ap[ow], 1e-6) >= 5.0)
    for oi, o in enumerate(objs):          # sols (materiau chemin) : toujours vers le haut
        if any(m and 'chemin' in m.name for m in o.data.materials):
            for pol in o.data.polygons:
                if (o.matrix_world.to_3x3() @ pol.normal).z < -0.5: flip.add((oi, pol.index))
    report['rayons_exterieurs_sur_un_envers_non_corriges'] = int(sum(hb[ow] for ow in pc if ow not in flip))
    part = {ow: ('cache' in c and c != {'cache'}) for ow, c in pc.items()}
    report['faces_retournees_corrigees'] = len(flip); report['aire_retournee_m2'] = round(sum(ap[o] for o in flip), 1)
    fb = [ow for ow, c in pc.items() if 'FB' in c]
    report['faces_vues_des_deux_cotes_a_revoir'] = len(fb); report['aire_deux_cotes_m2'] = round(sum(ap[o] for o in fb), 1)
    report['_fb'] = [[np.round(T[i].mean(0), 2).tolist(), np.round(N[i], 1).tolist()] for i, ow in enumerate(owner) if cls[i] == 'FB'][:400]
    kill = set(ow for ow, h in hid.items() if h)
    kill = set(ow for ow in kill if hf[ow] + hb[ow] == 0)          # garde-fou : jamais une face touchee par un rayon exterieur
    report['faces_enterrees'] = len(kill); report['faces_partiellement_enterrees_gardees'] = sum(1 for ow in part if part[ow] and ow not in kill)
    area_p = defaultdict(float)
    for i, ow in enumerate(owner): area_p[ow] += A[i]
    report['aire_enterree_m2'] = round(sum(area_p[ow] for ow in kill), 1)
    chem = set(oi for oi, o in enumerate(objs) if any(m and 'chemin' in m.name for m in o.data.materials))
    def in_tri(p, t):
        v0 = t[1] - t[0]; v1 = t[2] - t[0]; v2 = p - t[0]
        d00 = v0 @ v0; d01 = v0 @ v1; d11 = v1 @ v1; d20 = v2 @ v0; d21 = v2 @ v1; den = d00 * d11 - d01 * d01
        if abs(den) < 1e-14: return False
        v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
        return v > -1e-4 and w > -1e-4 and v + w < 1 + 1e-4
    def pk(n, d): return (round(n[0] + 0, 2), round(n[1] + 0, 2), round(n[2] + 0, 2), round(d + 0, 2))
    tri_of = defaultdict(list)
    for i, ow in enumerate(owner): tri_of[ow].append(i)
    def build_planes():
        P = defaultdict(list)
        for i, ow in enumerate(owner):
            if ow in kill or A[i] < 1e-8: continue
            P[pk(N[i], float(N[i] @ T[i, 0]))].append(i)
        return P
    def covered(ow, cand):
        return bool(cand) and all(any(in_tri(sp, T[j]) for j in cand) for i in tri_of[ow] if A[i] > 1e-8 for sp in samples(T[i]))
    # 1) faces "vues de dos" : si une face de sens oppose les recouvre exactement dans le meme plan, ce sont des dos colles
    #    a une face visible (inutiles) -> supprimees. Seuls les sols (chemin) sont retournes. Le reste est signale.
    planes = build_planes(); dos = 0; dos_a = 0.0; reste = []
    for ow in sorted(flip):
        if ow[0] in chem: continue
        i0 = tri_of[ow][0]; opp = [j for j in planes.get(pk(-N[i0], float(-N[i0] @ T[i0, 0])), []) if owner[j] not in kill and owner[j] not in flip]
        if covered(ow, opp): kill.add(ow); dos += 1; dos_a += ap[ow]
        else: reste.append(ow)
    flip = set(ow for ow in flip if ow[0] in chem)
    report['dos_colles_supprimes'] = dos; report['aire_dos_colles_m2'] = round(dos_a, 1)
    report['faces_vues_de_dos_a_revoir'] = len(reste); report['aire_vues_de_dos_a_revoir_m2'] = round(sum(ap[o] for o in reste), 1)
    report['faces_retournees_corrigees'] = len(flip); report['aire_retournee_m2'] = round(sum(ap[o] for o in flip), 1)
    for ow in flip:
        for i in tri_of[ow]: N[i] = -N[i]
    # 2) recouvrements coplanaires de meme sens (scintillement) : la face entierement couverte par d'autres est supprimee ;
    #    le sol (chemin) gagne toujours sur la pierre
    planes = build_planes(); cov = 0; cov_a = 0.0
    for k, idx in planes.items():
        polys = defaultdict(list)
        for i in idx: polys[owner[i]].append(i)
        if len(polys) < 2: continue
        for ow in sorted(polys, key=lambda o: (area_p[o], o)):
            if ow[0] in chem: continue
            others = [j for o2, js in polys.items() if o2 != ow and o2 not in kill for j in js]
            if covered(ow, others): kill.add(ow); cov += 1; cov_a += area_p[ow]
    report['faces_recouvertes_supprimees'] = cov; report['aire_recouverte_m2'] = round(cov_a, 1)
    # mesure : recouvrements de meme sens restants (partiels)
    planes = build_planes(); rest = 0.0
    for k, idx in planes.items():
        polys = defaultdict(list)
        for i in idx: polys[owner[i]].append(i)
        if len(polys) < 2: continue
        for ow, js in polys.items():
            for i in js:
                oth = [j for o2, j2 in polys.items() if o2 > ow for j in j2]
                if oth and any(in_tri(T[i].mean(0), T[j]) for j in oth): rest += A[i]
    report['recouvrement_meme_sens_restant_m2'] = round(rest, 1)
    for oi, o in enumerate(objs):
        me = o.data; r = report.setdefault('objets', {}).setdefault(o.name, {}); r['avant'] = stats(me)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for (oo, p) in flip:
            if oo == oi and (oo, p) not in kill: bm.faces[p].normal_flip()
        dead = [bm.faces[p] for (oo, p) in kill if oo == oi]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-8], context='FACES')
        r['jonctions_T_coupees'] = fix_T(bm)
        r.update(weld_manifold(bm))
        uvl = list(bm.loops.layers.uv.values())
        mark_seams(bm, uvl)
        def plat(f): return any(l.calc_angle() > math.radians(178.5) for l in f.loops)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4 or (len(f.verts) == 4 and plat(f))], quad_method='BEAUTY', ngon_method='BEAUTY')
        mark_seams(bm, uvl)
        tris = [f for f in bm.faces if len(f.verts) == 3]
        bmesh.ops.join_triangles(bm, faces=tris, cmp_seam=True, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=True,
                                 angle_face_threshold=0.01, angle_shape_threshold=math.radians(35))
        bm.normal_update(); ns = 0
        for e in bm.edges:
            sharp = len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30)
            e.smooth = not sharp; ns += sharp
        for f in bm.faces: f.smooth = True
        r['coutures_toutes_couches'] = sum(e.seam for e in bm.edges)
        if uvl: r['coutures_UVMap'] = mark_seams(bm, uvl[:1])
        r['aretes_vives'] = ns
        bm.to_mesh(me); bm.free(); me.update(); r['apres'] = stats(me)

def copy_rmv2(src, dst):
    try:
        for p in src.rmv2.bl_rna.properties:
            if p.identifier == 'rna_type' or p.is_readonly: continue
            try: setattr(dst.rmv2, p.identifier, getattr(src.rmv2, p.identifier))
            except Exception: pass
    except Exception: pass

def dup_collection(src, name, parent):
    c = bpy.data.collections.new(name); parent.children.link(c); copy_rmv2(src, c)
    for o in src.objects:
        n = o.copy(); n.data = o.data.copy(); c.objects.link(n)
    for ch in src.children: dup_collection(ch, ch.name.split('.')[0] + '_net', c)
    return c

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; src_blend, src_col, dst_col, out = a[:4]; dx = float(a[4]) if len(a) > 4 else 0.0; CACHE = os.environ.get('CLS_CACHE', out + '.cls')
    REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); import io_scene_rmv2; io_scene_rmv2.register()
    bpy.ops.wm.open_mainfile(filepath=src_blend)
    C = dup_collection(bpy.data.collections[src_col], dst_col, bpy.context.scene.collection)
    R = {}
    occ_objs = [o for root in C.children if 'piece02' not in root.name for o in root.all_objects if o.type == 'MESH' and 'chaine' not in o.name]
    OCC, _ = tri_arrays(occ_objs)
    for root in C.children:
        ms = [o for o in root.all_objects if o.type == 'MESH']
        solid = [o for o in ms if 'chaine' not in o.name]
        rep = R.setdefault(root.name, {})
        if 'piece02' in root.name: clean_piece(solid, rep, None, False)      # vantaux : soudure seulement
        else: clean_piece(solid, rep, OCC, True)
        for o in ms:
            if 'chaine' in o.name:
                r = rep.setdefault('objets', {}).setdefault(o.name, {}); r['avant'] = stats(o.data)
                bm = bmesh.new(); bm.from_mesh(o.data); r.update(weld_manifold(bm)); mark_seams(bm, list(bm.loops.layers.uv.values())[:1])
                bmesh.ops.join_triangles(bm, faces=[f for f in bm.faces if len(f.verts) == 3], cmp_seam=True, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=True, angle_face_threshold=0.01, angle_shape_threshold=math.radians(70))
                bm.normal_update()
                for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30))
                bm.to_mesh(o.data); bm.free(); r['apres'] = stats(o.data)
    json.dump(R, open(out + '.rapport.json', 'w'), indent=1)
    for rn, rep in R.items():
        print('\n##', rn, {k: v for k, v in rep.items() if k not in ('objets', '_fb')})
        for on, r in rep['objets'].items():
            print('  ', on); print('     avant', r['avant']); print('     apres', r['apres']); print('     ', {k: v for k, v in r.items() if k not in ('avant', 'apres')})
    if dx:
        for o in C.all_objects: 
            if o.parent is None: o.location.x += dx
    t = bpy.data.texts.get('LISEZMOI_C_geometrie_nettoyee') or bpy.data.texts.new('LISEZMOI_C_geometrie_nettoyee')
    t.clear(); t.write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'LISEZMOI_C.txt')).read() if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'LISEZMOI_C.txt')) else '')
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    sys.stdout.flush(); os._exit(0)

"""Animation propre au bois des murs (decision de l'auteur du 05/12/2026, dessin relu par l'animateur du plugin).
Le bois du toit (`toit`, `stairs_door_toit`) et des hourds (`hourds`) sort de la chaine de la pierre :
- les pieces de 20 m sont coupees (x = -6, -2, 0, 2, 6) ; rien d'autre n'est coupe ;
- les travees des bouts (|x| > 6) et les poteaux arriere restent debout a l'etat endommage, et tombent dans la seconde chute ;
- premiere chute : panneaux de planches qui basculent sur leur charniere puis glissent (toit) ou s'abattent comme un pont-levis (hourds),
  une piece qui reste pendue, des pieces seules qui tombent en tournant et se posent a plat ; un os par groupe ;
- chaque groupe finit dans sa pose de l'etat endommage (les copies `_tombe` vont dans le modele statique).
Repere : jeu (x, y vers le haut, z profondeur) ; Blender X = -x, Y = -z, Z = y. Brancher : KD.BOIS = bois_anim.BOIS."""
import os, math, bpy, bmesh
from mathutils import Matrix, Vector
import kit_destruction as KD
FPS = KD.FPS; N = int(KD.DUR * KD.FPS) + 1; G = 9.81
G3 = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))                      # jeu -> Blender
def b2g(c): return Vector((-c.x, c.z, -c.y))
def Rx(a): return Matrix(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))))
def Ry(a): return Matrix(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
def Rz(a): return Matrix(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))
def vers_blender(R, t):
    """transformation jeu x -> R x + t, rendue en matrice 4x4 Blender"""
    M = (G3 @ R @ G3.inverted()).to_4x4(); M.translation = G3 @ t; return M
def autour(R, P): return R, P - R @ P                                  # rotation R autour du point P
def pts_jeu(objs): return [b2g(v.co) for o, _ in objs for v in o.data.vertices]
def bas(R, t, pts): return min((R @ p + t).y for p in pts)

def haut(R, t, pts): return max((R @ p + t).y for p in pts)
def rebond(out, i, h1=0.24, n1=6, h2=0.07, n2=4):
    """5 Dec (animation review v9): timber stopped dead (16 to 18 m/s to zero, no rebound). After the landing frame i the piece bounces once
    (h1 over n1 frames) and a second time lower, then rests on the same pose as before (the next static state is unchanged)."""
    fin = out[i]
    for k in range(1, n1 + n2 + 1):
        if i + k >= len(out): break
        h = h1 * math.sin(math.pi * k / (n1 + 1)) if k <= n1 else h2 * math.sin(math.pi * (k - n1) / (n2 + 1))
        M = fin.copy(); M.translation = fin.translation + Vector((0, 0, h)); out[i + k] = M
    return out
def _pose(sol, R, tt, pts):
    """landing test. sol >= 0: lowest point on the ground. sol < 0 (the piece must disappear): review v9, tall pieces stopped with their lowest point
    at `sol` and stood 1.4 to 4.1 m out of the ground for 6.5 s; they now fall until their HIGHEST point is 1 m under the ground."""
    if sol >= 0:
        b = bas(R, tt, pts); return (b <= sol), Vector((0, sol - b, 0))
    return (haut(R, tt, pts) <= -1.0), Vector()

def charniere(objs, P, axe, a1, f0, nrot, glisse=0.0, a_fin=None, sol=0.2, vz0=-1.0):
    """bascule autour de P (axe 'x' ou 'z') de 0 a a1 en accelerant, glisse le long de sa pente, puis vol libre jusqu'au sol"""
    pts = pts_jeu(objs); c0 = sum(pts, Vector()) / len(pts); Rf = Rx if axe == 'x' else Rz; out = []; a_fin = a1 if a_fin is None else a_fin
    R1 = Rf(a1); d = (R1 @ (c0 - P)); d.x = 0.0
    d = d.normalized() if d.length > 1e-6 else Vector((0, -1, 0))
    if d.y > 0: d = -d                                                 # la pente descend
    acc = G * max(0.15, abs(d.y)) * 0.6; t_gl = math.sqrt(2 * glisse / acc) if glisse > 0 else 0.0; v_gl = acc * t_gl
    etat = None
    for f in range(N):
        t = (f - f0) / FPS
        if t <= 0: out.append(vers_blender(Matrix.Identity(3), Vector())); continue
        tr = nrot / FPS
        if t <= tr:
            R, tt = autour(Rf(a1 * (t / tr) ** 2), P); out.append(vers_blender(R, tt)); continue
        R, tt = autour(R1, P)
        if t <= tr + t_gl:
            s = 0.5 * acc * (t - tr) ** 2; out.append(vers_blender(R, tt + d * s)); continue
        if etat is None:
            cr = R @ c0 + tt + d * glisse; v = d * v_gl + Vector((0, 0, vz0 if glisse == 0 else 0.0)); h = max(0.5, cr.y - sol)
            etat = dict(c=cr, v=v, T=math.sqrt(2 * h / G), fin=None)
        if etat['fin'] is not None: out.append(etat['fin']); continue
        tv = t - tr - t_gl; u = min(1.0, tv / etat['T']); Rv = Rf(a1 + (a_fin - a1) * u)
        c = etat['c'] + etat['v'] * tv + Vector((0, -0.5 * G * tv * tv, 0)); tt = c - Rv @ c0
        ok, corr = _pose(sol, Rv, tt, pts)
        if ok: tt = tt + corr; etat['fin'] = vers_blender(Rv, tt); etat['i'] = len(out)
        out.append(vers_blender(Rv, tt))
    if etat and etat.get('i') is not None and sol >= 0: rebond(out, etat['i'])
    return out

def tournoie(objs, f0, v0, ax_fin, lacet, sol=0.2, axe='x'):
    """piece seule : tombe en tournant lentement (roulis jusqu'a ax_fin, lacet), se pose a plat ; sol tres bas = disparait sous le sol"""
    pts = pts_jeu(objs); c0 = sum(pts, Vector()) / len(pts); Rf = Rx if axe == 'x' else Rz; out = []; fin = None
    T = math.sqrt(2 * max(0.5, c0.y - max(sol, 0.0)) / G)
    for f in range(N):
        t = (f - f0) / FPS
        if t <= 0: out.append(vers_blender(Matrix.Identity(3), Vector())); continue
        if fin is not None: out.append(fin); continue
        u = min(1.0, t / T); R = Ry(lacet * u) @ Rf(ax_fin * u * u * (3 - 2 * u))
        c = c0 + Vector(v0) * min(t, T) + Vector((0, -0.5 * G * t * t, 0)); tt = c - R @ c0; ok, corr = _pose(sol, R, tt, pts)
        if ok: tt = tt + corr; fin = vers_blender(R, tt); i_fin = len(out)
        out.append(vers_blender(R, tt))
    if fin is not None and sol >= 0: rebond(out, i_fin)
    return out

def pend(objs, P, a_fin, f0, axe='z'):
    """piece qui reste pendue : tourne autour de P jusqu'a a_fin avec un balancement amorti, et reste"""
    Rf = Rx if axe == 'x' else Rz; out = []
    for f in range(N):
        t = max(0.0, (f - f0) / FPS); a = a_fin * (1.0 - math.exp(-1.6 * t) * math.cos(3.0 * t))
        R, tt = autour(Rf(a), P); out.append(vers_blender(R, tt))
    return out

def _ilots(bm):
    par = {}
    def tr(k):
        while par.setdefault(k, k) != k: par[k] = par[par[k]]; k = par[k]
        return k
    ky = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))
    for f in bm.faces:
        ks = [tr(ky(v)) for v in f.verts]
        for q in ks[1:]: par[tr(q)] = tr(ks[0])
    g = {}
    for f in bm.faces: g.setdefault(tr(ky(f.verts[0])), []).append(f)
    return list(g.values())

def decoupe(o, coupes, mini=3.0, y_haut=None):
    """coupe les pieces longues aux abscisses donnees (jeu) ; les bouts coupes restent ouverts (section de 0,2 m, non rebouchee) ; renvoie un bmesh"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for xc in coupes:
        for isl in _ilots(bm):
            vs = {v for f in isl for v in f.verts}; X = [v.co.x for v in vs]
            if max(X) - min(X) < mini or not (min(X) + 0.02 < -xc < max(X) - 0.02): continue
            geom = list(vs) + list({e for f in isl for e in f.edges}) + isl
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(-xc, 0, 0), plane_no=(1, 0, 0), clear_inner=False, clear_outer=False)
    if y_haut is not None:                                 # poteaux de plus de 10 m : coupes a mi-hauteur (le grand chevalet plie)
        for isl in _ilots(bm):
            vs = {v for f in isl for v in f.verts}; Z = [v.co.z for v in vs]
            if max(Z) - min(Z) < 10.0 or max(v.co.x for v in vs) - min(v.co.x for v in vs) > 1.0: continue
            bmesh.ops.bisect_plane(bm, geom=list(vs) + list({e for f in isl for e in f.edges}) + isl, plane_co=(0, 0, y_haut), plane_no=(0, 0, 1), clear_inner=False, clear_outer=False)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); return bm

def ferme_coupes(bm, coupes):
    """closes the cut ends of the timbers (review v7: hoarding and roof ends cut at the breach were open, seen from behind).
    5 Dec (review v9): holes_fill made one polygon per cut; on a deck the outline carries many aligned vertices, its triangulation gave flat
    triangles that the cleaning removed, and the deck ends stayed open. Each cut is now closed by a fan around a centre vertex."""
    ed = [e for e in bm.edges if len(e.link_faces) == 1 and any(abs(e.verts[0].co.x + xc) < 1e-3 and abs(e.verts[1].co.x + xc) < 1e-3 for xc in coupes)]
    if not ed: return 0
    uvl = bm.loops.layers.uv.active; par = {}
    def tr(k):
        while par.setdefault(k, k) != k: par[k] = par[par[k]]; k = par[k]
        return k
    ky = lambda v: (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))          # the imported meshes have their vertices split per face: everything is followed by POSITION
    # one outline per SOLID: faces are grouped in solids by the edges they share (by position). Two timbers that only touch (plank wall standing on the deck)
    # share points but no whole edge, and keep separate outlines (grouped by point they made one outline with 4 edges at a point, left open).
    fp = {}
    def trf(k):
        while fp.setdefault(k, k) != k: fp[k] = fp[fp[k]]; k = fp[k]
        return k
    bm.faces.index_update(); own = {}
    for f in bm.faces:
        for e in f.edges:
            k = frozenset((ky(e.verts[0]), ky(e.verts[1]))); o = own.setdefault(k, f.index)
            if o != f.index: fp[trf(o)] = trf(f.index)
    comp = {}
    grp0 = {}
    for e in ed: grp0.setdefault((trf(e.link_faces[0].index), round(e.verts[0].co.x, 3)), []).append(e)
    for gk, ge in grp0.items():          # inside one solid and one cut plane, one outline per chain of edges (a solid cut twice, or a hollow section, has several)
        par.clear()
        for e in ge: par[tr(ky(e.verts[0]))] = tr(ky(e.verts[1]))
        for e in ge: comp.setdefault((gk, tr(ky(e.verts[0]))), []).append(e)
    n = 0
    for es in comp.values():
        uq = {}
        for e in es: uq.setdefault(frozenset((ky(e.verts[0]), ky(e.verts[1]))), e)          # coincident edges (slice joints of a deck) count once
        es = list(uq.values()); deg = {}
        for e in es:
            for v in e.verts: deg[ky(v)] = deg.get(ky(v), 0) + 1
        xp = es[0].verts[0].co.x; sides = {1 if e.link_faces[0].calc_center_median().x > xp else -1 for e in es}
        if os.environ.get('DBG_COUPES'): print('COUPE', len(es), sorted(deg.values())[-3:], sides)
        if len(es) < 3 or any(d != 2 for d in deg.values()) or len(sides) != 1: continue          # not a closed outline, or the timber continues on both sides of the cut: left as it is
        c = bm.verts.new(sum((Vector(k) for k in deg), Vector()) / len(deg))
        for e in es:
            g = e.link_faces[0]; l = next(q for q in g.loops if q.edge == e); a, b = l.vert, l.link_loop_next.vert
            f = bm.faces.new((b, a, c)); f.material_index = g.material_index; f.smooth = g.smooth; n += 1
            if uvl:
                for q in f.loops: q[uvl].uv = l[uvl].uv if q.vert in (a, c) else l.link_loop_next[uvl].uv
    bm.normal_update(); return n

def classe_toit(c, d):
    cx, cy, cz = c; dx, dy, dz = d
    if abs(cx) > 6.0: return 'reste_G' if cx < 0 else 'reste_D'
    if dx > 1.0:                                           # troncons des pieces longues
        if dz > 3.0: return 'panneau_A' if cx < 0 else 'panneau_B'            # voligeage
        if cz < 2.5: return 'seule_1' if cx < -2 else 'portique_0' if cx < 2 else 'panneau_B'       # panne avant
        if cz < 7.0: return 'panneau_A' if cx < 0 else 'panneau_B' if cx < 2 else 'pendue'            # panne du milieu
        return 'panneau_A' if cx < 0 else 'panneau_B'                                                  # panne arriere
    if dz > 5.0: return 'panneau_A' if cx < 2 else 'panneau_B'                 # chevrons
    if cz > 6.0: return 'reste_dos'                                             # poteaux et liens arriere : restent sur le chemin de ronde garde
    return 'portique_0' if abs(cx) < 2 else ('poteau_G' if cx < 0 else 'poteau_D')

def classe_hourds(c, d):
    cx, cy, cz = c; dx, dy, dz = d
    TH = lambda: 'toit_h0' if cx < -6.0 else 'toit_h1' if cx < 0.0 else 'toit_h2' if cx < 6.0 else 'toit_h3'      # 5 Dec (animation review v9): the roof frame fell as one flat 20 m plank; four segments now
    if cy > 16.9 and not (dx > 1.0 and dy > 1.5 and dz < 0.4): return TH()   # the whole roof frame falls (review v7: at the stubs its posts stood on merlons that are gone)
    if abs(cx) > 5.5: return 'reste_G' if cx < 0 else 'reste_D'
    if dx > 1.0:
        if dy > 1.5 and dz < 0.4: return 'pan_G' if cx < 0 else 'pan_D'       # bardage de facade
        if dy > 0.7: return TH()                                               # toit des hourds
        return 'plancher'
    # 5 Dec: no strut left hanging (the wall behind it is gone in the breach: it hung in the air, 1.86 m from anything)
    # (animation review v9: the two 10-triangle struts are no longer separate bones; one started alone at frame 120. They fall with the deck.)
    return 'plancher'

class Bois:
    pass

def BOIS(key, objs, B):
    if 'stairs_wood' in key: return escalier(key, objs, B)
    if not ('toit' in key or 'hourds' in key): return None
    import destr2 as D2
    wood = [o for o in objs if not any('stonewall' in (t.path or '') for t in o.rmv2.textures) and D2.nb_ilots(o) >= 3]
    if not wood: return None
    hourds = 'hourds' in key; r = Bois(); r.objs = [o for o in objs if o not in wood]; groupes = {}
    for o in wood:
        cps = (-6.0, -2.0, 0.0, 2.0, 6.0) if not hourds else (-6.0, 0.0, 6.0)
        # 8 Dec (author: 'pour le toit en bois tu peux le casser en planches, donc en dizaine de planches'): with the simulation the timber is cut every 2 m
        # and every 2 m strip is a body of its own (ten strips on a 20 m wall: six in the first fall, four in the second), instead of two 6 m panels.
        PL = bool(D2.KD.PHYS) and D2.KD.PHYS.get('planches', True)
        if PL: cps = (-8.0, -6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0)
        def bande(g, x, court=False): return g if not PL else '%s_p%d' % (g, max(0, min(9, int((x + 10.0) // 2.0))))
        bm = decoupe(o, cps); bm.faces.index_update(); bornes = [-10.5] + list(cps) + [10.5]
        tag = {}; cl = classe_hourds if hourds else classe_toit
        for isl in _ilots(bm):
            vs = [b2g(v.co) for v in {v for f in isl for v in f.verts}]
            c = sum(vs, Vector()) / len(vs); d = [max(p[i] for p in vs) - min(p[i] for p in vs) for i in range(3)]
            if d[0] > 10.0:                                # piece longue : chaque face va dans son troncon (les troncons se touchent, on ne peut pas les separer par position)
                for f in isl:
                    fx = -f.calc_center_median().x; k = max(0, min(len(bornes) - 2, sum(1 for q in bornes[1:-1] if fx > q)))
                    a_, b_ = max(bornes[k], -10.0), min(bornes[k + 1], 10.0); fc = b2g(f.calc_center_median())
                    # 5 Dec (review v9): the top face of the plank wall (y 17.3) was classed with the roof and fell with it; bound now 17.32, z -1.7..-1.45
                    if hourds:        # bardage, toit et plancher se touchent (un seul ilot par position) : on les distingue face par face
                        dd = (b_ - a_, 2.2, 0.1) if (-1.7 < fc.z < -1.45 and 14.99 < fc.y < 17.32) else (b_ - a_, 1.2, 2.6) if fc.y >= 17.25 else (b_ - a_, 0.3, 1.5)
                        tag[f.index] = bande(cl(((a_ + b_) / 2, fc.y, fc.z), dd), (a_ + b_) / 2)
                    else: tag[f.index] = bande(cl(((a_ + b_) / 2, c[1], c[2]), (b_ - a_, d[1], d[2])), (a_ + b_) / 2)
            else:
                g = bande(cl(c, d), c[0])
                for f in isl: tag[f.index] = g
        bm.faces.index_update()
        for g in sorted(set(tag.values())):
            c = bm.copy(); c.faces.ensure_lookup_table()
            bmesh.ops.delete(c, geom=[f for f in c.faces if tag.get(f.index) != g], context='FACES')
            bmesh.ops.delete(c, geom=[v for v in c.verts if not v.link_faces], context='VERTS')
            ferme_coupes(c, cps)
            me = bpy.data.meshes.new('bois_' + g); c.to_mesh(me); c.free()
            n = bpy.data.objects.new('bois_' + g, me); bpy.context.scene.collection.objects.link(n); groupes.setdefault(g, []).append((n, o))
        bm.free()
    def grp(g): return groupes.get(g, [])
    if D2.KD.PHYS and D2.KD.PHYS.get('planches', True):
        # simulated: every strip that falls is a group of its own; its trajectory comes from the simulation (the matrices given here are only a placeholder)
        r.reste = [x for g in sorted(groupes) if g.startswith('reste') for x in groupes[g]]
        r.cust1 = [(groupes[g], [Matrix.Identity(4)]) for g in sorted(groupes) if not g.startswith('reste')]
        r.cust2 = [(groupes[g], [Matrix.Identity(4)]) for g in sorted(groupes) if g.startswith('reste')]
        print('BOIS planks', key, {g: sum(len(o.data.polygons) for o, _ in v) for g, v in groupes.items()}, 'bodies fall 1:', len(r.cust1), 'fall 2:', len(r.cust2))
        return r
    r.reste = grp('reste_G') + grp('reste_D') + grp('reste_dos'); c1 = []
    def ajoute(g, mats):
        if grp(g): c1.append((grp(g), mats))
    if not hourds:
        for g, f0 in (('panneau_A', 16), ('panneau_B', 24)):
            if grp(g):
                p = pts_jeu(grp(g)); zmax = max(q.z for q in p); yh = min(q.y for q in p if q.z > zmax - 0.3)
                xm = sum(q.x for q in p) / len(p)
                ajoute(g, charniere(grp(g), Vector((xm, yh, zmax)), 'x', math.radians(-24.0), f0, 18, glisse=5.0, a_fin=math.radians(-8.0), sol=0.25))
        ajoute('portique_0', tournoie(grp('portique_0'), 12, (0.0, 0.0, -2.6), math.radians(-90.0), 0.25) if grp('portique_0') else None)
        ajoute('poteau_G', tournoie(grp('poteau_G'), 20, (-0.4, 0.0, -2.2), math.radians(-90.0), -0.3) if grp('poteau_G') else None)
        ajoute('poteau_D', tournoie(grp('poteau_D'), 28, (0.4, 0.0, -2.9), math.radians(-90.0), 0.35) if grp('poteau_D') else None)
        if grp('pendue'):
            p = pts_jeu(grp('pendue')); xmx = max(q.x for q in p); ym = sum(q.y for q in p) / len(p); zm = sum(q.z for q in p) / len(p)
            ajoute('pendue', pend(grp('pendue'), Vector((xmx, ym, zm)), math.radians(58.0), 30))
        ajoute('seule_1', tournoie(grp('seule_1'), 60, (-0.5, 0.0, -1.8), math.pi, 0.5) if grp('seule_1') else None)
    else:
        for g, f0 in (('pan_G', 10), ('pan_D', 16)):
            if grp(g):
                p = pts_jeu(grp(g)); ymin = min(q.y for q in p); xm = sum(q.x for q in p) / len(p); zm = sum(q.z for q in p) / len(p)
                ajoute(g, charniere(grp(g), Vector((xm, ymin, zm)), 'x', math.radians(-80.0), f0, 20, glisse=0.0, a_fin=math.radians(-90.0), sol=0.2, vz0=-1.5))
        ajoute('plancher', tournoie(grp('plancher'), 14, (0.0, 0.0, -1.2), math.radians(-14.0), 0.05) if grp('plancher') else None)
        for g, f0, vz, roll, lac in (('toit_h1', 34, -2.0, -22.0, -0.06), ('toit_h2', 39, -2.4, -14.0, 0.08), ('toit_h0', 44, -1.7, -25.0, 0.05), ('toit_h3', 50, -2.1, -11.0, -0.09)):      # from the breach outward
            if grp(g): ajoute(g, tournoie(grp(g), f0, (0.0, 0.0, vz), math.radians(roll), lac))
        if grp('corbeau'):
            p = pts_jeu(grp('corbeau')); zmx = max(q.z for q in p); ymn = min(q.y for q in p); xm = sum(q.x for q in p) / len(p)
            ajoute('corbeau', pend(grp('corbeau'), Vector((xm, ymn, zmx)), math.radians(-75.0), 22, axe='x'))
        ajoute('solive_G', tournoie(grp('solive_G'), 65, (-0.3, 0.0, -1.4), math.pi, 0.6, axe='z') if grp('solive_G') else None)
        ajoute('solive_D', tournoie(grp('solive_D'), 120, (0.3, 0.0, -1.6), math.pi, -0.5, axe='z') if grp('solive_D') else None)
    r.cust1 = c1
    # seconde chute : ce qui etait reste debout tombe avec le mur et disparait sous le sol
    c2 = []
    for g, f0, vx, lac in (('reste_G', 22, 0.6, 0.15), ('reste_D', 30, -0.6, -0.15), ('reste_dos', 14, 0.0, 0.05)):
        if grp(g): c2.append((grp(g), tournoie(grp(g), f0, (vx, 0.0, -0.8), math.radians(-20.0), lac, sol=-14.0)))
    r.cust2 = c2
    print('BOIS', key, {g: sum(len(o.data.polygons) for o, _ in v) for g, v in groupes.items()}, 'os chute 1 :', len(c1), 'os chute 2 :', len(c2))
    return r

def classe_escalier(c):
    x, y, z = c
    if x < -5.5: return 'chev_haut' if y >= 7.5 else 'chev_bas'
    if x > 5.6: return 'palier'
    if z < 13.45: return 'haut_1' if x < -1.8 else 'haut_2' if x < 1.9 else 'haut_3'
    return 'bas_1' if x < -3.0 else 'bas_2' if x < 1.3 else 'bas_3'

def escalier(key, objs, B):
    """escalier en bois (`stairs_wood`), decision de l'auteur du 05/12 : il reste entier a l'etat endommage ; dans la seconde chute il tombe en cascade
    (six troncons de volee, departs images 14 a 39 ; palier 27) et le grand chevalet, coupe a mi-hauteur, plie sur place (30).
    Toutes les pieces sont coupees aux limites des troncons (bouts ouverts). Les quatre marches isolees du dessin ne sont pas faites."""
    import destr2 as D2
    wood = [o for o in objs if not any('stonewall' in (t.path or '') for t in o.rmv2.textures) and D2.nb_ilots(o) >= 3]
    if not wood: return None
    r = Bois(); r.objs = [o for o in objs if o not in wood]; groupes = {}
    for o in wood:
        bm = decoupe(o, (-5.5, -3.0, -1.8, 1.3, 1.9, 5.6), mini=0.05, y_haut=7.5); bm.faces.index_update()
        tag = {f.index: classe_escalier(b2g(f.calc_center_median())) for f in bm.faces}
        for g in sorted(set(tag.values())):
            c = bm.copy(); c.faces.ensure_lookup_table()
            bmesh.ops.delete(c, geom=[f for f in c.faces if tag.get(f.index) != g], context='FACES')
            bmesh.ops.delete(c, geom=[v for v in c.verts if not v.link_faces], context='VERTS')
            me = bpy.data.meshes.new('bois_' + g); c.to_mesh(me); c.free()
            n = bpy.data.objects.new('bois_' + g, me); bpy.context.scene.collection.objects.link(n); groupes.setdefault(g, []).append((n, o))
        bm.free()
    r.reste = [p for g in sorted(groupes) for p in groupes[g]]; r.cust1 = []; c2 = []
    for g, f0, rot, lac in (('haut_1', 14, 18.0, 0.04), ('haut_2', 19, -14.0, -0.05), ('haut_3', 24, 20.0, 0.03), ('palier', 27, -10.0, 0.06),
                            ('bas_3', 29, -22.0, -0.04), ('bas_2', 34, 16.0, 0.05), ('bas_1', 39, -18.0, -0.03)):
        if g in groupes: c2.append((groupes[g], tournoie(groupes[g], f0, (0.0, 0.0, 0.6), math.radians(rot), lac, sol=-12.0, axe='z')))
    for g, a1, yh in (('chev_haut', -60.0, 7.5), ('chev_bas', 18.0, 0.0)):
        if g in groupes:
            p = pts_jeu(groupes[g]); xm = sum(q.x for q in p) / len(p)
            c2.append((groupes[g], charniere(groupes[g], Vector((xm, yh, 13.4)), 'x', math.radians(a1), 30, 24, glisse=0.0, sol=-12.0, vz0=0.0)))
    r.cust2 = c2
    print('BOIS', key, {g: sum(len(o.data.polygons) for o, _ in v) for g, v in groupes.items()}, 'os chute 2 :', len(c2))
    return r

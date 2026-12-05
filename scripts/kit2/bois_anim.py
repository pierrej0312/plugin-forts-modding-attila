"""Animation propre au bois des murs (decision de l'auteur du 05/12/2026, dessin relu par l'animateur du plugin).
Le bois du toit (`toit`, `stairs_door_toit`) et des hourds (`hourds`) sort de la chaine de la pierre :
- les pieces de 20 m sont coupees (x = -6, -2, 0, 2, 6) ; rien d'autre n'est coupe ;
- les travees des bouts (|x| > 6) et les poteaux arriere restent debout a l'etat endommage, et tombent dans la seconde chute ;
- premiere chute : panneaux de planches qui basculent sur leur charniere puis glissent (toit) ou s'abattent comme un pont-levis (hourds),
  une piece qui reste pendue, des pieces seules qui tombent en tournant et se posent a plat ; un os par groupe ;
- chaque groupe finit dans sa pose de l'etat endommage (les copies `_tombe` vont dans le modele statique).
Repere : jeu (x, y vers le haut, z profondeur) ; Blender X = -x, Y = -z, Z = y. Brancher : KD.BOIS = bois_anim.BOIS."""
import math, bpy, bmesh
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
        b = bas(Rv, tt, pts)
        if b <= sol: tt = tt + Vector((0, sol - b, 0)); etat['fin'] = vers_blender(Rv, tt)
        out.append(vers_blender(Rv, tt))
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
        c = c0 + Vector(v0) * min(t, T) + Vector((0, -0.5 * G * t * t, 0)); tt = c - R @ c0; b = bas(R, tt, pts)
        if b <= sol: tt = tt + Vector((0, sol - b, 0)); fin = vers_blender(R, tt)
        out.append(vers_blender(R, tt))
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
    """closes the cut ends of the timbers (review v7: hoarding and roof ends cut at the breach were open, seen from behind)"""
    ed = [e for e in bm.edges if len(e.link_faces) == 1 and any(abs(e.verts[0].co.x + xc) < 1e-3 and abs(e.verts[1].co.x + xc) < 1e-3 for xc in coupes)]
    if not ed: return 0
    uvl = bm.loops.layers.uv.active; r = bmesh.ops.holes_fill(bm, edges=ed, sides=0)
    for f in r.get('faces', []):
        if uvl:
            src = next((l for e in f.edges for g in e.link_faces if g is not f for l in g.loops), None)
            for l in f.loops: l[uvl].uv = src[uvl].uv if src else (0.5, 0.5)
    bm.normal_update(); return len(r.get('faces', []))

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
    if cy > 16.9 and not (dx > 1.0 and dy > 1.5 and dz < 0.4): return 'toit_h'   # the whole roof frame falls (review v7: at the stubs its posts stood on merlons that are gone)
    if abs(cx) > 5.5: return 'reste_G' if cx < 0 else 'reste_D'
    if dx > 1.0:
        if dy > 1.5 and dz < 0.4: return 'pan_G' if cx < 0 else 'pan_D'       # bardage de facade
        if dy > 0.7: return 'toit_h'                                           # toit des hourds
        return 'plancher'
    # 5 Dec: no strut left hanging (the wall behind it is gone in the breach: it hung in the air, 1.86 m from anything)
    if abs(abs(cx) - 5.0) < 0.5 and dy < 0.5: return 'solive_G' if cx < 0 else 'solive_D'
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
        bm = decoupe(o, cps); bm.faces.index_update(); bornes = [-10.5] + list(cps) + [10.5]
        tag = {}; cl = classe_hourds if hourds else classe_toit
        for isl in _ilots(bm):
            vs = [b2g(v.co) for v in {v for f in isl for v in f.verts}]
            c = sum(vs, Vector()) / len(vs); d = [max(p[i] for p in vs) - min(p[i] for p in vs) for i in range(3)]
            if d[0] > 10.0:                                # piece longue : chaque face va dans son troncon (les troncons se touchent, on ne peut pas les separer par position)
                for f in isl:
                    fx = -f.calc_center_median().x; k = max(0, min(len(bornes) - 2, sum(1 for q in bornes[1:-1] if fx > q)))
                    a_, b_ = max(bornes[k], -10.0), min(bornes[k + 1], 10.0); fc = b2g(f.calc_center_median())
                    if hourds:        # bardage, toit et plancher se touchent (un seul ilot par position) : on les distingue face par face
                        dd = (b_ - a_, 2.2, 0.1) if (fc.z < -1.45 and 14.99 < fc.y < 17.25) else (b_ - a_, 1.2, 2.6) if fc.y >= 17.25 else (b_ - a_, 0.3, 1.5)
                        tag[f.index] = cl(((a_ + b_) / 2, fc.y, fc.z), dd)
                    else: tag[f.index] = cl(((a_ + b_) / 2, c[1], c[2]), (b_ - a_, d[1], d[2]))
            else:
                g = cl(c, d)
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
        ajoute('toit_h', tournoie(grp('toit_h'), 34, (0.0, 0.0, -2.0), math.radians(-25.0), -0.06) if grp('toit_h') else None)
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

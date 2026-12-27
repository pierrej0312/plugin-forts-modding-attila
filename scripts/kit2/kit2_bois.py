# -*- coding: utf-8 -*-
"""Charpente (atlas bois MK1212, 1024 x 1024, 200 px/m) : chaque piece de bois est un volume ferme a part (L = une piece),
UV dans le fil : U le long de la piece (meme inclinee), V dans une rangee de poutre B2 (0,30 m) ; sections = bois de bout B4 ;
couverture en planches B1 (fil selon la pente, tranches de 2,5 m le long du mur). Faces de contact cachees supprimees."""
import bmesh, math, sys
from mathutils import Vector
sys.path.insert(0, '/root/w/geo/clean'); import clean_geo as cg
PPM, AW = 200.0, 1024.0
def vpx(px): return 1 - px / AW
class Bois:
    def __init__(s):
        s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap'); s.n = 0; s.rep = []
    def membre(s, nom, prof, x0, x1, axe, rangee, sans=()):
        """prisme : profil [(Y, Z)...] extrude de x0 a x1 ; axe = direction du fil ; sans = fonctions(face) -> True pour supprimer"""
        a = Vector(axe).normalized(); n = len(prof); v0 = [s.bm.verts.new((x0, y, z)) for y, z in prof]; v1 = [s.bm.verts.new((x1, y, z)) for y, z in prof]
        F = [s.bm.faces.new((v0[i], v0[(i + 1) % n], v1[(i + 1) % n], v1[i])) for i in range(n)] + [s.bm.faces.new(v0[::-1]), s.bm.faces.new(v1)]
        s.bm.normal_update(); c = sum((v.co for v in v0 + v1), Vector()) / (2 * n)
        for f in F:
            if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip()
        s.bm.normal_update(); s.n += 1; k = 0
        for f in list(F):
            if any(t(f) for t in sans): s.bm.faces.remove(f); continue
            if abs(f.normal.dot(a)) > 0.7:                                      # section : bois de bout B4 (x 512..768, y 768..1024)
                t1 = Vector((0, 0, 1)).cross(f.normal); t1 = t1.normalized() if t1.length > 1e-4 else Vector((1, 0, 0)); t2 = f.normal.cross(t1); cc = f.calc_center_median()
                for l in f.loops: d = l.vert.co - cc; l[s.uv].uv = ((640 + d.dot(t1) * PPM) / AW, vpx(896 - d.dot(t2) * PPM))
            else:                                                               # face longue : U dans le fil
                t = f.normal.cross(a).normalized(); ts = [l.vert.co.dot(t) for l in f.loops]; h = max(ts) - min(ts); k += 1
                top = 520 + 60 * rangee + (0.30 - min(h, 0.30)) / 2 * PPM
                for l in f.loops: l[s.uv].uv = ((l.vert.co.dot(a) + 1.37 * k + 0.61 * s.n) / 5.12, vpx(top + (max(ts) - l.vert.co.dot(t)) * PPM))
        s.rep.append(nom)
    def membre_y(s, nom, prof, y0, y1, axe, rangee, sans=()):
        """comme membre(), mais profil [(X, Z)...] extrude de y0 a y1 (pieces inclinees dans le plan de l'escalier : limons, mains courantes)"""
        a = Vector(axe).normalized(); n = len(prof); v0 = [s.bm.verts.new((x, y0, z)) for x, z in prof]; v1 = [s.bm.verts.new((x, y1, z)) for x, z in prof]
        F = [s.bm.faces.new((v0[i], v0[(i + 1) % n], v1[(i + 1) % n], v1[i])) for i in range(n)] + [s.bm.faces.new(v0[::-1]), s.bm.faces.new(v1)]
        s.bm.normal_update(); c = sum((v.co for v in v0 + v1), Vector()) / (2 * n)
        for f in F:
            if f.normal.dot(f.calc_center_median() - c) < 0: f.normal_flip()
        s.bm.normal_update(); s.n += 1; k = 0
        for f in list(F):
            if any(t(f) for t in sans): s.bm.faces.remove(f); continue
            if abs(f.normal.dot(a)) > 0.7:
                t1 = Vector((0, 0, 1)).cross(f.normal); t1 = t1.normalized() if t1.length > 1e-4 else Vector((1, 0, 0)); t2 = f.normal.cross(t1); cc = f.calc_center_median()
                for l in f.loops: d = l.vert.co - cc; l[s.uv].uv = ((640 + d.dot(t1) * PPM) / AW, vpx(896 - d.dot(t2) * PPM))
            else:
                t = f.normal.cross(a).normalized(); ts = [l.vert.co.dot(t) for l in f.loops]; h = max(ts) - min(ts); k += 1
                top = 520 + 60 * rangee + (0.30 - min(h, 0.30)) / 2 * PPM
                for l in f.loops: l[s.uv].uv = ((l.vert.co.dot(a) + 1.37 * k + 0.61 * s.n) / 5.12, vpx(top + (max(ts) - l.vert.co.dot(t)) * PPM))
        s.rep.append(nom)
    def couverture(s, x0, x1, pa, pb, ep, pas=2.5):
        """dalle de planches : pa, pb = (Y, Z) du dessous en bas et en haut de pente ; fil selon la pente ; tranches de `pas` le long de X"""
        d = Vector((0, pb[0] - pa[0], pb[1] - pa[1])); ln = d.length; d.normalize(); xs = [x0]
        while xs[-1] < x1 - 1e-6: xs.append(min(xs[-1] + pas, x1))
        V = {}
        def v(x, y, z): return V.setdefault((round(x, 4), round(y, 4), round(z, 4)), s.bm.verts.new((x, y, z)))
        for xa, xb in zip(xs[:-1], xs[1:]):
            for dz, flip, du in ((ep, False, 0.0), (0.0, True, 2.3)):           # dessus, dessous
                q = [v(xa, pa[0], pa[1] + dz), v(xb, pa[0], pa[1] + dz), v(xb, pb[0], pb[1] + dz), v(xa, pb[0], pb[1] + dz)]
                f = s.bm.faces.new(q[::-1] if flip else q)
                for l in f.loops: p = l.vert.co; l[s.uv].uv = (((p - Vector((0, pa[0], pa[1]))).dot(d) + du) / 5.12, vpx(6 + (p.x - xa) * PPM))
            for (y, z), sg in ((pa, 1), (pb, -1)):                               # chants bas et haut (rangee 3)
                q = [v(xa, y, z), v(xb, y, z), v(xb, y, z + ep), v(xa, y, z + ep)]; f = s.bm.faces.new(q)
                for l in f.loops: p = l.vert.co; l[s.uv].uv = ((p.x + 3.1 * sg) / 5.12, vpx(520 + 180 + (0.30 - ep) / 2 * PPM + (z + ep - p.z) * PPM))
        s.bm.normal_update()
        for x in (x0, x1):                                                       # rives des deux bouts (fermees : le voisin peut ne pas avoir de toit)
            q = [v(x, pa[0], pa[1]), v(x, pb[0], pb[1]), v(x, pb[0], pb[1] + ep), v(x, pa[0], pa[1] + ep)]; f = s.bm.faces.new(q)
            for l in f.loops: p = l.vert.co; l[s.uv].uv = (((p - Vector((0, pa[0], pa[1]))).dot(d) + 0.7) / 5.12, vpx(520 + 180 + (0.30 - ep) / 2 * PPM + (ep - (p.z - (pa[1] + (p.y - pa[0]) / (pb[0] - pa[0]) * (pb[1] - pa[1])))) * PPM))
        s.bm.normal_update()
        vs = set(V.values()); mid = (Vector((0, pa[0], pa[1])) + Vector((0, pb[0], pb[1]))) / 2 + Vector((0, 0, ep / 2))
        for f in [f for f in s.bm.faces if all(k in vs for k in f.verts)]:      # orientation explicite : chaque face regarde a l'oppose du coeur de la dalle
            c = f.calc_center_median()
            if abs(f.normal.x) > 0.9: mid.x = (x0 + x1) / 2          # rive : par rapport au milieu de la dalle (elle n'est pas toujours centree sur X = 0)
            else: c.x = 0; mid.x = 0.0
            if f.normal.dot(c - mid) < 0: f.normal_flip()
        s.bm.normal_update(); s.rep.append('couverture')
    def panneau(s, x0, x1, z0, z1, y0, y1, pas=2.5):
        """bardage en planches VERTICALES (B1, fil selon la hauteur), de x0 a x1 ; y0 = face cote mur, y1 = face exterieure ; chants en B2"""
        xs = [x0]
        while xs[-1] < x1 - 1e-6: xs.append(min(xs[-1] + pas, x1))
        V = {}
        def v(x, y, z): return V.setdefault((round(x, 4), round(y, 4), round(z, 4)), s.bm.verts.new((x, y, z)))
        F = []
        for xa, xb in zip(xs[:-1], xs[1:]):
            for y, du in ((y1, 0.0), (y0, 1.9)):
                f = s.bm.faces.new([v(xa, y, z0), v(xb, y, z0), v(xb, y, z1), v(xa, y, z1)]); F.append(f)
                for l in f.loops: p = l.vert.co; l[s.uv].uv = ((p.z + du) / 5.12, vpx(6 + (p.x - xa) * PPM))
            for z, du in ((z0, 0.4), (z1, 2.7)):
                f = s.bm.faces.new([v(xa, y0, z), v(xb, y0, z), v(xb, y1, z), v(xa, y1, z)]); F.append(f)
                for l in f.loops: p = l.vert.co; l[s.uv].uv = ((p.x + du) / 5.12, vpx(520 + 180 + (0.30 - abs(y1 - y0)) / 2 * PPM + abs(p.y - y0) * PPM))
        for x, du in ((x0, 0.9), (x1, 3.3)):
            f = s.bm.faces.new([v(x, y0, z0), v(x, y1, z0), v(x, y1, z1), v(x, y0, z1)]); F.append(f)
            for l in f.loops: p = l.vert.co; l[s.uv].uv = ((p.z + du) / 5.12, vpx(520 + 180 + (0.30 - abs(y1 - y0)) / 2 * PPM + abs(p.y - y0) * PPM))
        s.bm.normal_update(); c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        for f in F:
            d = f.calc_center_median() - c
            if abs(f.normal.x) < 0.9: d.x = 0
            if f.normal.dot(d) < 0: f.normal_flip()
        s.bm.normal_update(); s.rep.append('panneau')
    def finir(s):
        bm = s.bm; bm.normal_update(); u2 = bm.loops.layers.uv.new('UVMap_1')
        for f in bm.faces:
            f.smooth = True
            for l in f.loops: l[u2].uv = l[s.uv].uv
        for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30))
        cg.mark_seams(bm, [s.uv]); return bm

def abri(L=10.0, WY=15.0, LIPZ=15.2, palier=None):
    """abri en charpente du chemin de ronde (memes cotes que walk_roof() du generateur, sauf : rangee cote ville posee sur le rebord
    (Y -9,15 au lieu de -9,05), pieces jointives (plus de vide de 5 cm entre pannes, poutres et couverture))."""
    B = Bois(); zo, zi = 0.85, 9.15; yo, yi = 19.2, 18.4
    def yr(z): return yo + (yi - yo) * (z - zo) / (zi - zo)                      # dessous de la couverture
    sl = Vector((0, -(zi - zo), yi - yo)).normalized()                           # direction de la pente (vers la ville), repere Blender
    bas = lambda f: f.normal.z < -0.9; haut = lambda f: f.normal.z > 0.9
    for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
        for z, base in ((zo, WY), (zi, LIPZ)):                                   # poteaux 0,24 x 0,24 : pied et tete caches -> supprimes
            if palier and z == zi and palier[0] - 0.01 <= x <= palier[1] + 0.01: continue          # 27 Dec: no post between the landing of the stair and the walkway
            B.membre('poteau', [(-(z - 0.12), base), (-(z + 0.12), base), (-(z + 0.12), yr(z + 0.12) - 0.45), (-(z - 0.12), yr(z - 0.12) - 0.45)], x - 0.12, x + 0.12, (0, 0, 1), 0, sans=(bas, haut))
        za, zb = zo - 0.2, zi + 0.2                                              # arbaletrier 0,24 x 0,25 pose sur les poteaux
        B.membre('arbaletrier', [(-za, yr(za) - 0.45), (-zb, yr(zb) - 0.45), (-zb, yr(zb) - 0.2), (-za, yr(za) - 0.2)], x - 0.12, x + 0.12, sl, 1)
        for z0, z1 in ((zo + 0.12, zo + 1.2), (zi - 0.12, zi - 1.2)):            # contrefiches 0,12 x 0,20 : du nu du poteau au dessous de l'arbaletrier
            if palier and z0 > zo + 1 and palier[0] - 0.01 <= x <= palier[1] + 0.01: continue          # no post there, so no brace
            p = [(-z0, yr(z0) - 1.4), (-z0, yr(z0) - 1.2), (-z1, yr(z1) - 0.45), (-z1, yr(z1) - 0.65)]
            ax = Vector((0, -(z1 - z0), (yr(z1) - 0.45) - (yr(z0) - 1.2)))
            B.membre('contrefiche', p, x - 0.06, x + 0.06, ax, 2, sans=(lambda f, y=-z0: abs(f.normal.y) > 0.9 and abs(f.calc_center_median().y - y) < 1e-3,))
    for z in (zo, (zo + zi) / 2, zi):                                            # pannes 0,20 x 0,20 couchees dans la pente
        B.membre('panne', [(-(z - 0.1), yr(z - 0.1) - 0.2), (-(z + 0.1), yr(z + 0.1) - 0.2), (-(z + 0.1), yr(z + 0.1)), (-(z - 0.1), yr(z - 0.1))], -L, L, (1, 0, 0), 3)
    za, zb = zo - 0.45, zi + 0.45
    B.couverture(-L, L, (-zb, yr(zb)), (-za, yr(za)), 0.08)
    cot = dict(poteaux_z=(zo, zi), toit_y=(yr(za), yr(zb)), dessous_min=yr(zb + 0.0) - 0.45)
    if palier:                                                                   # 27 Dec (author: no roof over the top of the stair): only the shelter of the walkway; the city post of x -8 would stand
        X0, X1, zp, top = palier                                                 # between the landing and the walkway, so two posts carry the purlin at the two sides of the opening instead
        for x, base in ((X1 + 0.12, LIPZ), (X0 + 0.15, top)):
            B.membre('poteau', [(-(zi - 0.12), base), (-(zi + 0.12), base), (-(zi + 0.12), yr(zi + 0.12) - 0.2), (-(zi - 0.12), yr(zi - 0.12) - 0.2)], x - 0.12, x + 0.12, (0, 0, 1), 0, sans=(bas, haut))
        cot.update(passage_palier=(X0 + 0.27, X1), poteaux_palier=(X0 + 0.15, X1 + 0.12))
    from collections import Counter
    return B.finir(), dict(Counter(B.rep)), cot

def hourds(L=10.0, OZ=0.1):
    """hourds exterieurs (cotes de hoardings() du generateur) : poutres sortant du mur, contrefiches, plancher, bardage a ouvertures de tir
    devant chaque creneau, toit en appentis. Reperes Blender : Y = -z jeu ; le mur est a Y = OZ, le bardage a Y = 1,6.
    Ecarts : les poutres s'arretent au nu du mur (plus de partie cachee dedans) ; pieces jointives."""
    B = Bois(); YF = 1.6; yb, yf, ytop = 14.75, 15.05, 17.3
    mur = lambda f: abs(f.normal.y) > 0.9 and abs(f.calc_center_median().y - OZ) < 1e-3
    for k in range(21):                                                         # poutres 0,20 x 0,20 tous les metres
        x = -10.0 + k; a, b = max(x - 0.1, -L), min(x + 0.1, L)
        if b - a < 0.05: continue
        B.membre('poutre', [(OZ, yb - 0.2), (YF + 0.1, yb - 0.2), (YF + 0.1, yb), (OZ, yb)], a, b, (0, 1, 0), 1, sans=(mur,))
    for k in range(11):                                                         # contrefiches tous les 2 m, du mur au dessous des poutres
        x = -10.0 + 2 * k; a, b = max(x - 0.07, -L), min(x + 0.07, L)
        if b - a < 0.05: continue
        B.membre('contrefiche', [(OZ, 13.2), (OZ, 13.45), (YF - 0.2, yb - 0.2), (YF - 0.2, yb - 0.45)], a, b, (0, YF - 0.2 - OZ, yb - 0.2 - 13.45), 2, sans=(mur,))
    B.couverture(-L, L, (YF, yb), (OZ, yb), yf - yb)                            # plancher (0,30 m)
    cuts = sorted(2.0 + 4 * k for k in range(-3, 4)); w = 0.5; x = -L           # bardage : ouverture de 0,5 m face a chaque creneau
    for c in cuts:
        if c + w / 2 <= -L or c - w / 2 >= L: continue
        a, b = max(c - w / 2, -L), min(c + w / 2, L)
        if a > x + 1e-6: B.panneau(x, a, yf, ytop, YF - 0.08, YF)
        if b - a > 0.05: B.panneau(a, b, yf, 15.9, YF - 0.08, YF); B.panneau(a, b, 16.5, ytop, YF - 0.08, YF)
        x = b
    if x < L - 1e-6: B.panneau(x, L, yf, ytop, YF - 0.08, YF)
    B.couverture(-L, L, (YF + 0.25, ytop), (-0.75, 18.35), 0.10)                # toit en appentis, du bardage jusqu'au-dessus du parapet
    # 5 Dec: the lean-to roof had no support (0.25 m of air under it, measured). Rafters every 2 m resting on the top of the boarding and on a
    # purlin carried by short posts standing on the merlons (merlon centres every 4 m: the posts never stand in a crenel).
    sl = (18.35 - ytop) / (YF + 0.25 + 0.75); und = lambda y: ytop + (YF + 0.25 - y) * sl
    for k in range(11):
        x = -10.0 + 2 * k; a_, b_ = max(x - 0.05, -L), min(x + 0.05, L)
        if b_ - a_ < 0.04: continue
        B.membre('chevron', [(YF, und(YF) - 0.10), (YF, und(YF)), (-0.75, und(-0.75)), (-0.75, und(-0.75) - 0.10)], a_, b_, (0, -1, sl), 2)
    pt = und(-0.32) - 0.10 + 0.004          # purlin top 4 mm into the rafters at its higher edge (review v7: 27 mm of air)
    B.membre('panne', [(-0.32, pt - 0.14), (-0.18, pt - 0.14), (-0.18, pt), (-0.32, pt)], -L, L, (1, 0, 0), 1)
    for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
        if abs(x) + 0.07 > L: continue
        B.membre('potelet', [(-0.32, 16.7), (-0.18, 16.7), (-0.18, pt - 0.14), (-0.32, pt - 0.14)], x - 0.07, x + 0.07, (0, 0, 1), 3, sans=(lambda f: f.normal.z < -0.9,))
    from collections import Counter
    return B.finir(), dict(Counter(B.rep)), dict(avant=YF + 0.25, haut=18.45)

def trappes(xs, y0, y1, z=15.0, larg=0.9, ep=0.04):
    """trappes en bois fermees, a fleur du chemin de ronde, une par sortie de passage logique : xs = centres (X Blender), y0..y1 = profondeur.
    Planches dans le sens de la profondeur, cadre en bois autour de chaque trappe. Les unites marchent dessus (4 cm)."""
    B = Bois()
    for x in xs:
        a, b = x - larg / 2, x + larg / 2
        B.couverture(a + 0.06, b - 0.06, (y0 + 0.06, z), (y1 - 0.06, z), ep)
        for xa, xb in ((a, a + 0.06), (b - 0.06, b)): B.membre('cadre', [(y0, z), (y1, z), (y1, z + ep + 0.02), (y0, z + ep + 0.02)], xa, xb, (0, 1, 0), 3, sans=(lambda f: f.normal.z < -0.9,))
        for ya, yb in ((y0, y0 + 0.06), (y1 - 0.06, y1)): B.membre('cadre', [(ya, z), (yb, z), (yb, z + ep + 0.02), (ya, z + ep + 0.02)], a + 0.06, b - 0.06, (1, 0, 0), 3, sans=(lambda f: f.normal.z < -0.9, lambda f: abs(f.normal.x) > 0.9))
    from collections import Counter
    return B.finir(), dict(Counter(B.rep)), dict(trappes=len(xs))

def escalier(ST, CI):
    """escalier en bois a deux volees contre la face cote ville (memes cotes et memes plateformes que l'escalier en pierre), v2 du 04/12 :
    - marches encastrees ENTRE deux limons ; passage libre de 4,0 m par volee ;
    - charpente porteuse : palees sous chaque volee (poteaux + traverse), jambes de force scellees dans le mur, aisseliers,
      lisses horizontales et diagonales de contreventement dans les deux sens ; paliers sur trois poutres, poteaux et jambes de force ;
    - rambardes : un poteau au debut, a la fin, a chaque angle et tous les 1,5 m au plus ; main courante + sous-lisse.
    Repere Blender : X = -x jeu, Y = -z jeu."""
    B = Bois(); s = ST; yw = CI
    ya, ya1 = -(s['zA1'] + 0.12), -(s['zB1'] - 0.12)      # volee basse : limons HORS du passage libre (z zB1 .. zA1 = plateforme du fichier tech)
    ym = -(s['zB1'] - 0.13)                               # volee haute : limon cote vide juste derriere ; passage libre 4,0 m entre limons
    bas = lambda f: f.normal.z < -0.9; boutsy = lambda f: abs(f.normal.y) > 0.9
    mur = lambda f: abs(f.normal.y) > 0.9 and abs(f.calc_center_median().y - yw) < 1e-3
    rB = lambda x: s['y_mid'] + (s['xMid'] - x) / (s['xMid'] - s['xB1']) * (s['y_top'] - s['y_mid']); rA = lambda x: (x - s['xA0']) / (s['xMid'] - s['xA0']) * s['y_mid']
    def poteau(X, Y, z1, c=0.22, z0=-0.3, nom='poteau'): B.membre(nom, [(Y - c / 2, z0), (Y + c / 2, z0), (Y + c / 2, z1), (Y - c / 2, z1)], X - c / 2, X + c / 2, (0, 0, 1), 0, sans=(bas,))
    def poutre_y(X, y0, y1, top, h=0.2, c=0.2, nom='traverse'): B.membre(nom, [(y0, top - h), (y1, top - h), (y1, top), (y0, top)], X - c / 2, X + c / 2, (0, 1, 0), 3, sans=(mur,))
    def poutre_x(x0, x1, Y, top, h=0.16, c=0.12, nom='lisse'): B.membre(nom, [(Y - c / 2, top - h), (Y + c / 2, top - h), (Y + c / 2, top), (Y - c / 2, top)], x0, x1, (1, 0, 0), 1)
    def diag_yz(X, p0, p1, w=0.14, t=0.10, nom='contrefiche'):        # piece inclinee dans le plan perpendiculaire au mur
        d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-d.y, d.x)) * (w / 2)
        B.membre(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], X - t / 2, X + t / 2, (0, d.x, d.y), 2)
    def diag_xz(Y, p0, p1, w=0.14, t=0.10, nom='contreventement'):   # piece inclinee dans le plan parallele au mur
        d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-d.y, d.x)) * (w / 2)
        B.membre_y(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], Y - t / 2, Y + t / 2, (d.x, 0, d.y), 2)
    def volee(x0, h0, x1, h1, y0, y1, n):
        X0, X1 = -x0, -x1; a = (X1 - X0, 0, h1 - h0)
        for u, v in ((y0, y0 + 0.12), (y1 - 0.12, y1)):                          # limons 0,12 x 0,52 : les marches sont prises entre eux
            B.membre_y('limon', [(X0, h0 - 0.40), (X1, h1 - 0.40), (X1, h1 + 0.12), (X0, h0 + 0.12)], u, v, a, 1)
        for i in range(n):                                                       # marches de 7 cm, dessus sur la pente de la plateforme (milieu de marche)
            xa, xb = sorted((-(x0 + (x1 - x0) * i / n), -(x0 + (x1 - x0) * (i + 1) / n))); top = h0 + (h1 - h0) * (i + 0.5) / n
            B.membre('marche', [(y0 + 0.12, top - 0.07), (y1 - 0.12, top - 0.07), (y1 - 0.12, top), (y0 + 0.12, top)], xa, xb, (0, 1, 0), 2, sans=(boutsy,))
    # ---------------- rambardes : poteaux de 10 cm (debut, fin, angles, tous les 1,5 m au plus), main courante 8 x 10 a 1 m, sous-lisse a 0,5 m
    PR = []
    def potelet(X, Y, h):
        if any(abs(X - a) < 0.2 and abs(Y - b_) < 0.2 and abs(h - c_) < 0.3 for a, b_, c_ in PR): return
        PR.append((X, Y, h)); poteau(X, Y, h + 1.08, c=0.10, z0=h - 0.25, nom='poteau_rambarde')
    def rampe(x0, h0, x1, h1, y0):                                               # le long du mur (volee ou bord de palier), sur la ligne Y = y0 .. y0 + 0,08
        X0, X1 = -x0, -x1; a = (X1 - X0, 0, h1 - h0); L = abs(X1 - X0); n = max(1, int(math.ceil(L / 1.5)))
        B.membre_y('main_courante', [(X0, h0 + 0.95), (X1, h1 + 0.95), (X1, h1 + 1.05), (X0, h0 + 1.05)], y0, y0 + 0.08, a, 0)
        B.membre_y('sous_lisse', [(X0, h0 + 0.46), (X1, h1 + 0.46), (X1, h1 + 0.54), (X0, h0 + 0.54)], y0 + 0.01, y0 + 0.07, a, 0)
        for k in range(n + 1):
            t = k / n; e = 0.05 * (1 if X1 > X0 else -1); X = X0 + (X1 - X0) * t + (e if k == 0 else -e if k == n else 0); potelet(X, y0 + 0.04, h0 + (h1 - h0) * t)
    def rampe_y(X, y0, y1, h):                                                   # perpendiculaire au mur (bout de palier), sur la ligne X .. X + 0,08
        B.membre('main_courante', [(y0, h + 0.95), (y1, h + 0.95), (y1, h + 1.05), (y0, h + 1.05)], X, X + 0.08, (0, 1, 0), 0, sans=(mur,))
        B.membre('sous_lisse', [(y0, h + 0.46), (y1, h + 0.46), (y1, h + 0.54), (y0, h + 0.54)], X + 0.01, X + 0.07, (0, 1, 0), 0, sans=(mur,))
        n = max(1, int(math.ceil(abs(y1 - y0) / 1.5)))
        for k in range(n + 1):
            Y = y0 + (y1 - y0) * k / n + (0.05 if k == 0 else -0.05 if k == n else 0); potelet(X + 0.04, Y, h)
    nA = int(round(s['y_mid'] / s['riser'])); nB = int(round((s['y_top'] - s['y_mid']) / s['riser']))
    volee(s['xA0'], 0.0, s['xMid'], s['y_mid'], ya, ya1, nA)                     # volee basse, couloir exterieur
    volee(s['xMid'], s['y_mid'], s['xB1'], s['y_top'], ym, yw, nB)               # volee haute, contre le mur
    YB = ym + 0.11                                                               # file de poteaux cote vide de la volee haute et du palier haut
    G = (3.7, 7.4, 11.1)                                                         # niveaux des lisses horizontales
    # ---------------- volee basse : 4 palees (2 poteaux + traverse sous les limons), croix dans la palee, diagonales le long de la file exterieure
    pa = []
    for i, x in enumerate((-4.4, -1.6, 1.2, 4.0)):
        X = -x; h = rA(x); top = h - 0.36; poutre_y(X, ya, ya1, top)
        for Y in (ya + 0.11, ya1 - 0.11): poteau(X, Y, top - 0.2)
        if top > 2.4:
            p0, p1 = (ya + 0.25, 0.25), (ya1 - 0.25, top - 0.45)
            diag_yz(X, p0 if i % 2 else (p1[0], p0[1]), p1 if i % 2 else (p0[0], p1[1]), t=0.08, nom='contreventement')
        pa.append((X, top - 0.2))
    for (X0, t0), (X1, t1) in zip(pa[:-1], pa[1:]): diag_xz(ya + 0.11, (X0, 0.25), (X1, t1 - 0.3))        # X decroit quand on monte
    # ---------------- volee haute : 4 palees (poteau cote vide + traverse scellee dans le mur), jambe de force au mur, aisselier, entraits au mur
    pb = []
    for x in (4.0, 1.4, -1.2, -3.8):
        X = -x; h = rB(x); top = h - 0.36; poutre_y(X, ym, yw, top, h=0.22, c=0.22); poteau(X, YB, top - 0.22)
        diag_yz(X, (yw - 0.02, top - 2.4), (yw - 2.1, top - 0.2), nom='jambe_de_force'); diag_yz(X, (YB + 0.1, top - 1.7), (YB + 1.5, top - 0.2), nom='aisselier')
        for g in G:
            if top - 0.22 > g + 1.0: poutre_y(X, ym, yw, g + 0.08, h=0.16, c=0.14, nom='entrait')
        pb.append((X, top - 0.22))
    # ---------------- palier bas (7,5 m) : 3 poutres scellees dans le mur, 2 poteaux par poutre, aisseliers, contreventement des deux faces vues
    xa, xb = -s['landing_x1'], -s['xMid']; top = s['y_mid']
    B.couverture(xa, xb, (ya, top - 0.08), (yw, top - 0.08), 0.08)
    for X in (xa + 0.2, (xa + xb) / 2, xb - 0.2):
        poutre_y(X, ya, yw, top - 0.08, nom='poutre')
        for Y in (ya + 0.11, YB): poteau(X, Y, top - 0.28)
        diag_yz(X, (ya + 0.21, top - 1.7), (ya + 1.6, top - 0.28), nom='aisselier'); diag_yz(X, (YB - 0.1, top - 1.7), (YB - 1.5, top - 0.28), nom='aisselier'); diag_yz(X, (YB + 0.1, top - 1.7), (YB + 1.5, top - 0.28), nom='aisselier')
        poutre_y(X, ya, yw, G[0] + 0.08, h=0.16, c=0.14, nom='entrait')
    diag_yz(xa + 0.2, (ya + 0.25, 0.25), (YB - 0.15, G[0] - 0.2), t=0.08, nom='contreventement'); diag_yz(xa + 0.2, (YB - 0.15, G[0] + 0.2), (ya + 0.25, top - 0.5), t=0.08, nom='contreventement')
    poutre_x(xa + 0.2, xb - 0.2, ya + 0.11, G[0] + 0.08)
    diag_xz(ya + 0.11, (xa + 0.3, 0.25), (xb - 0.3, G[0] - 0.2)); diag_xz(ya + 0.11, (xb - 0.3, G[0] + 0.2), (xa + 0.3, top - 0.5))
    # ---------------- palier haut (15 m) : 3 poutres scellees, poteau cote vide, jambe de force au mur, aisselier, entraits
    xc, xd = -s['xB1'], -s['xTop0']; top = s['y_top']; pt = []
    B.couverture(xc, xd, (ym, top - 0.08), (yw, top - 0.08), 0.08)
    for X in (xc + 0.2, (xc + xd) / 2, xd - 0.2):
        poutre_y(X, ym, yw, top - 0.08, nom='poutre'); poteau(X, YB, top - 0.28)
        diag_yz(X, (yw - 0.02, top - 2.6), (yw - 2.2, top - 0.28), nom='jambe_de_force'); diag_yz(X, (YB + 0.1, top - 1.8), (YB + 1.5, top - 0.28), nom='aisselier')
        for g in G: poutre_y(X, ym, yw, g + 0.08, h=0.16, c=0.14, nom='entrait')
        pt.append((X, top - 0.28))
    # ---------------- file cote vide (volee haute + palier haut) : lisses a chaque niveau et une diagonale par travee et par etage
    F = sorted(pb + pt)                                                          # (X, tete du poteau), X croissant = en montant
    for g in G:
        Xs = [X for X, t in F if t > g + 1.0]
        if len(Xs) > 1: poutre_x((xb - 0.2) if g == G[0] else min(Xs), max(Xs), YB, g + 0.08)
    for k, ((X0, t0), (X1, t1)) in enumerate(zip(F[:-1], F[1:])):
        niv = [0.25] + [g for g in G if min(t0, t1) > g + 1.0] + [min(t0, t1) - 0.3]
        for j, (za, zb) in enumerate(zip(niv[:-1], niv[1:])):
            if zb - za < 1.5: continue
            lo, hi = za + (0.2 if j else 0.0), zb - 0.2
            diag_xz(YB, (X0 + 0.15, lo), (X1 - 0.15, hi)) if (k + j) % 2 == 0 else diag_xz(YB, (X0 + 0.15, hi), (X1 - 0.15, lo))
    # ---------------- rambardes
    rampe(s['xA0'], 0.0, s['xMid'], s['y_mid'], ya)                              # volee basse, cote ville
    rampe(s['xMid'], s['y_mid'], s['landing_x1'], s['y_mid'], ya)                # palier bas, cote ville
    rampe_y(xa, ya, yw, s['y_mid'])                                              # palier bas, bout
    rampe(s['xMid'], s['y_mid'], s['xB1'], s['y_top'], ym)                       # volee haute, cote vide
    rampe(s['xB1'], s['y_top'], s['xTop0'], s['y_top'], ym)                      # palier haut, cote vide
    rampe_y(xd - 0.08, ym, yw, s['y_top'])                                       # palier haut, bout
    from collections import Counter
    return B.finir(), dict(Counter(B.rep)), dict(marches=(nA, nB), paliers=(s['y_mid'], s['y_top']), poteaux_rambarde=len(PR))

def escalier4(E4, CI, WY=15.0):
    """27 Dec 2026 (author: stairs_wood all in timber). ONE timber flight along the wall, same cotes as the stone stair of 4 m: foot at X = +10 (game x -10),
    top at X = -5, landing X -10 .. -5 at 15 m; treads from the wall to the outer string (game z 9.3 .. 14.5), the lane of the tech file is z 10.5 .. 14.5.
    Frame: bents every 3 m (two posts + cross beam sealed in the wall), wall braces, knee braces, rails and diagonals on the outer row; landing on three beams.
    Railing on the outer side of the flight and of the landing, and at the end of the landing. Blender: X = -x game, Y = -z game."""
    B = Bois(); yw = CI; XF, XT, ZL, N = E4['XF'], E4['XT'], E4['ZL'], E4['NST']; L = 10.0
    yo = ZL - 0.12                                         # outer string: Y yo .. ZL (outside the lane); wall string against the wall
    YB = yo + 0.11; YM = (yo + yw) / 2                     # outer row of posts, middle row
    bas = lambda f: f.normal.z < -0.9; boutsy = lambda f: abs(f.normal.y) > 0.9
    mur = lambda f: abs(f.normal.y) > 0.9 and abs(f.calc_center_median().y - yw) < 1e-3
    hf = lambda X: (XF - X) / (XF - XT) * WY               # height of the walking line at X
    def poteau(X, Y, z1, c=0.24, z0=-0.3, nom='poteau'): B.membre(nom, [(Y - c / 2, z0), (Y + c / 2, z0), (Y + c / 2, z1), (Y - c / 2, z1)], X - c / 2, X + c / 2, (0, 0, 1), 0, sans=(bas,))
    def poutre_y(X, y0, y1, top, h=0.22, c=0.22, nom='traverse'): B.membre(nom, [(y0, top - h), (y1, top - h), (y1, top), (y0, top)], X - c / 2, X + c / 2, (0, 1, 0), 3, sans=(mur,))
    def poutre_x(x0, x1, Y, top, h=0.16, c=0.12, nom='lisse'): B.membre(nom, [(Y - c / 2, top - h), (Y + c / 2, top - h), (Y + c / 2, top), (Y - c / 2, top)], x0, x1, (1, 0, 0), 1)
    def diag_yz(X, p0, p1, w=0.14, t=0.10, nom='contrefiche'):
        d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-d.y, d.x)) * (w / 2)
        B.membre(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], X - t / 2, X + t / 2, (0, d.x, d.y), 2)
    def diag_xz(Y, p0, p1, w=0.14, t=0.10, nom='contreventement'):
        d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-d.y, d.x)) * (w / 2)
        B.membre_y(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], Y - t / 2, Y + t / 2, (d.x, 0, d.y), 2)
    # ---------------- flight: three strings (outer, middle under the treads, wall), 60 treads of 7 cm
    a = (XT - XF, 0, WY)
    for u, v, dh in ((yo, ZL, 0.12), (yw - 0.12, yw, 0.12)): B.membre_y('limon', [(XF, -0.40), (XT, WY - 0.40), (XT, WY + dh), (XF, dh)], u, v, a, 1)
    B.membre_y('limon', [(XF, -0.47), (XT, WY - 0.47), (XT, WY - 0.07), (XF, -0.07)], YM - 0.06, YM + 0.06, a, 1)
    for i in range(N):
        xa, xb = sorted((XF + (XT - XF) * i / N, XF + (XT - XF) * (i + 1) / N)); top = WY * (i + 0.5) / N
        B.membre('marche', [(ZL, top - 0.07), (yw - 0.12, top - 0.07), (yw - 0.12, top), (ZL, top)], xa, xb, (0, 1, 0), 2, sans=(boutsy,))
    G = (3.7, 7.4, 11.1); pb = []
    for X in (7.0, 4.0, 1.0, -2.0):                        # bents under the flight (heights 3, 6, 9, 12 m)
        top = hf(X) - 0.47; poutre_y(X, yo, yw, top)
        for Y in (YB, YM): poteau(X, Y, top - 0.22)
        diag_yz(X, (yw - 0.02, top - 2.4), (yw - 2.1, top - 0.22), nom='jambe_de_force'); diag_yz(X, (YB + 0.12, top - 1.7), (YB + 1.5, top - 0.22), nom='aisselier')
        for g in G:
            if top - 0.22 > g + 1.0: poutre_y(X, yo, yw, g + 0.08, h=0.16, c=0.14, nom='entrait')
        pb.append((X, top - 0.22))
    # ---------------- landing X -10 .. -5 at WY: planks on three beams sealed in the wall, two posts per beam
    xa, xb = -L + 0.3, XT; top = WY; pt = []
    B.couverture(-L, XT, (ZL, top - 0.08), (yw, top - 0.08), 0.08)
    for X in (xa, (xa + xb) / 2, xb - 0.2):
        poutre_y(X, yo, yw, top - 0.08, nom='poutre')
        for Y in (YB, YM): poteau(X, Y, top - 0.30)
        diag_yz(X, (yw - 0.02, top - 2.6), (yw - 2.2, top - 0.30), nom='jambe_de_force'); diag_yz(X, (YB + 0.12, top - 1.8), (YB + 1.5, top - 0.30), nom='aisselier')
        for g in G: poutre_y(X, yo, yw, g + 0.08, h=0.16, c=0.14, nom='entrait')
        pt.append((X, top - 0.30))
    # ---------------- outer row: rails at each level, one diagonal per bay and per storey
    F = sorted(pb + pt)
    for g in G:
        Xs = [X for X, t in F if t > g + 1.0]
        if len(Xs) > 1: poutre_x(min(Xs), max(Xs), YB, g + 0.08)
    for k, ((X0, t0), (X1, t1)) in enumerate(zip(F[:-1], F[1:])):
        niv = [0.25] + [g for g in G if min(t0, t1) > g + 1.0] + [min(t0, t1) - 0.3]
        for j, (za, zb) in enumerate(zip(niv[:-1], niv[1:])):
            if zb - za < 1.5: continue
            lo, hi = za + (0.2 if j else 0.0), zb - 0.2
            diag_xz(YB, (X0 + 0.15, lo), (X1 - 0.15, hi)) if (k + j) % 2 == 0 else diag_xz(YB, (X0 + 0.15, hi), (X1 - 0.15, lo))
    # ---------------- railing: posts of 10 cm every 1.5 m at most, hand rail at 1 m, mid rail
    PR = []
    def potelet(X, Y, h):
        if any(abs(X - a_) < 0.2 and abs(Y - b_) < 0.2 and abs(h - c_) < 0.3 for a_, b_, c_ in PR): return
        PR.append((X, Y, h)); poteau(X, Y, h + 1.08, c=0.10, z0=h - 0.25, nom='poteau_rambarde')
    def rampe(X0, h0, X1, h1, y0):
        ax = (X1 - X0, 0, h1 - h0); n = max(1, int(math.ceil(abs(X1 - X0) / 1.5)))
        B.membre_y('main_courante', [(X0, h0 + 0.95), (X1, h1 + 0.95), (X1, h1 + 1.05), (X0, h0 + 1.05)], y0, y0 + 0.08, ax, 0)
        B.membre_y('sous_lisse', [(X0, h0 + 0.46), (X1, h1 + 0.46), (X1, h1 + 0.54), (X0, h0 + 0.54)], y0 + 0.01, y0 + 0.07, ax, 0)
        for k in range(n + 1):
            t = k / n; e = 0.05 * (1 if X1 > X0 else -1); potelet(X0 + (X1 - X0) * t + (e if k == 0 else -e if k == n else 0), y0 + 0.04, h0 + (h1 - h0) * t)
    def rampe_y(X, y0, y1, h):
        B.membre('main_courante', [(y0, h + 0.95), (y1, h + 0.95), (y1, h + 1.05), (y0, h + 1.05)], X, X + 0.08, (0, 1, 0), 0, sans=(mur,))
        B.membre('sous_lisse', [(y0, h + 0.46), (y1, h + 0.46), (y1, h + 0.54), (y0, h + 0.54)], X + 0.01, X + 0.07, (0, 1, 0), 0, sans=(mur,))
        n = max(1, int(math.ceil(abs(y1 - y0) / 1.5)))
        for k in range(n + 1): potelet(X + 0.04, y0 + (y1 - y0) * k / n + (0.05 if k == 0 else -0.05 if k == n else 0), h)
    rampe(XF, 0.0, XT, WY, yo + 0.02); rampe(XT, WY, -L, WY, yo + 0.02); rampe_y(-L, yo + 0.02, yw, WY)
    from collections import Counter
    return B.finir(), dict(Counter(B.rep)), dict(marches=N, palier=(-L, XT, WY), couloir_z=(-ZL - 4.0, -ZL), poteaux_rambarde=len(PR))

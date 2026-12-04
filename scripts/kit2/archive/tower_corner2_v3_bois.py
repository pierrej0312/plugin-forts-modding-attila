# -*- coding: utf-8 -*-
"""Tour d'angle avec extension jerusalem_fort_tower_b_corner_with_extension (LOD 0, etat intact), selon la doc 21.
Disposition reprise d'eastern_fort_tower_b_corner_with_extension (mesuree dans son fichier tech) :
  - le mur A arrive par le joint x jeu = 0 (il court le long de x), le mur B par le joint z jeu = 20 (il court le long de z) ;
  - la tour est a l'angle EXTERIEUR ; l'angle INTERIEUR est rempli par une extension a pan coupe, praticable a 15 m ;
  - les 6 passages logiques entrent au sol par 2 portes dans le pan coupe et sortent a 15 m par 2 portes de la tour, une vers chaque mur.
Nos cotes : section de nos murs (parement z -0,1, cote ville 9,3, pied du talus -2).
v2 (04/12, demande de l'auteur) : la tour a les PROPORTIONS DE LA TOUR COURANTE (elle depasse de 4,4 m devant le parement et de 4,5 m
derriere le cote ville, sur les deux murs : 18,3 x 18,3 m) ; le chemin de ronde la traverse par un TUNNEL coude ; l'extension est
rabaissee aux 3/4 de la hauteur du rempart (11,25 m) ; breteche (machicoulis) sur les deux faces exterieures ; sorties, cage d'escalier
et portes en contrebas : meme logique que la tour courante.
Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.      usage : python tower_corner2.py -- <base.blend> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K
from gh2_build import prism, box, open_box, drop_arch, RI
from mathutils import Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
KEY = 'jerusalem_fort_tower_b_corner_with_extension'; COLL = KEY + '_reconstruction'
OZ, CI, PI_, LIP, WY = 0.1, -9.3, -0.6, -9.0, 15.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
TOP, CROWN, OVER = 24.0, 25.0, 0.35
TA0, TA1, TB0, TB1 = 6.2, 24.5, -13.8, 4.5          # tour : X 6,2..24,5 (x jeu -24,5..-6,2), Y -13,8..4,5 (z jeu -4,5..13,8)
PZ0, PZ1, SPRING, SEG = 2.0, 7.0, 18.0, 12          # tunnel : z jeu 2..7 dans le mur A, x jeu -18,1..-13,1 dans le mur B
PX0, PX1 = 13.1, 18.1; HEXT = 10.0                  # v3 : extension en pierre sur les 2/3 de la hauteur (10 m) ; le tiers restant est une charpente en bois, plancher a 15 m
BX0, BX1, BXT = 10.7, 20.1, 22.0                    # mur B : cote ville X 10,7, parement X 20,1, pied du talus X 22
JB = -20.0                                          # joint du mur B (z jeu 20)
S0 = (0.0, -11.3); S1 = (8.7, -20.0)                # pan coupe de l'extension (x jeu 0, z 11,3) -> (x jeu -8,7, z 20)
LD = math.hypot(S1[0] - S0[0], S1[1] - S0[1]); U = ((S1[0] - S0[0]) / LD, (S1[1] - S0[1]) / LD); N = (-U[1], U[0])      # N : vers l'interieur du massif
assert N[0] > 0 and N[1] > 0
DG = (2.4, 1.0); PORTES = ((1.6, 4.7), (7.6, 10.7))  # portes au sol dans le pan coupe : abscisses le long du pan, naissance 2,4 m, mur de 1,0 m
DH = 16.0; CP = 1.9
def W3(a, d, z=0.0): return (S0[0] + a * U[0] + d * N[0], S0[1] + a * U[1] + d * N[1], z)
def diag(o):
    for v in o.data.vertices: v.co = W3(v.co.x, v.co.y, v.co.z)
    return o
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(COLL); sc.collection.children.link(ROOT)
def bx(col, ax, name, a, b, p0, p1, z0, z1, role, **kw):
    return box(col, name, a, b, p0, p1, z0, z1, role, **kw) if ax == 'X' else box(col, name, p0, p1, a, b, z0, z1, role, **kw)
def merlons(col, cut, ax, t0, t1, c0, p0, p1):
    """parapet crenele le long de l'axe ax entre t0 et t1 ; creneaux de 1 m centres sur c0 + 4k (raccord avec les modules voisins)"""
    bx(col, ax, 'bahut', t0, t1, p0, p1, WY - 0.05, SILL, 'parapet')
    cuts = sorted((c0 + 4 * k - 0.5, c0 + 4 * k + 0.5) for k in range(-12, 13)); spans = []; x = t0
    for a, c in cuts:
        if c <= t0 or a >= t1 - 1.2: continue
        if a > x: spans.append((x, min(a, t1)))
        x = max(x, c)
    if x < t1: spans.append((x, t1))
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = MTOP + random.Random(1212 + int(abs(centre) * 100)).uniform(-1, 1) * 0.06
        bx(col, ax, 'merlon', a, c, p0, p1, SILL - 0.05, top - CAPH + 0.01, 'parapet')
        bx(col, ax, 'chaperon', max(a - CAPO, t0), min(c + CAPO, t1), p0 - CAPO, p1 + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0:
            m = (a + c) / 2; bx(cut, ax, 'archere', m - 0.06, m + 0.06, p0 - 0.2, p1 + 0.2, 16.15, 16.6, 'parapet')
def piece(name, build, **kw):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def socle(col):
    bm = bmesh.new(); p = 0.6
    R = [[(TA0 - a, TB0 - a), (TA1 + a, TB0 - a), (TA1 + a, TB1 + a), (TA0 - a, TB1 + a)] for a in (p, p, 0.0)]; Z = (-2.0, 0.0, 2.5)
    V = [[bm.verts.new((x, y, z)) for x, y in r] for r, z in zip(R, Z)]
    for k in range(2):
        for i in range(4): bm.faces.new((V[k][i], V[k][(i + 1) % 4], V[k + 1][(i + 1) % 4], V[k + 1][i])).material_index = RI['fond']
    bm.faces.new(V[0][::-1]).material_index = RI['x']; bm.faces.new(V[2]).material_index = RI['x']
    return G.new_obj('socle', bm, col)
def cage(CUT, ax, t0, sg, q0, q1, turn, pal=1.5):
    """cage derriere une sortie : palier de 1,5 m a 15,0, 5 marches de 0,30 x 0,20 qui descendent, palier bas de 1,05 m a 14,0, puis quart de
    tour (6 marches sous le massif, noir au fond). ax : axe le long duquel on descend, depuis t0 dans le sens sg ; q0..q1 : profondeur de la cage ;
    turn : sens du quart de tour sur l'autre axe (+1 / -1), depuis le fond de la cage"""
    g = lambda t: t0 + sg * t; ZB = WY - 1.0
    P = [(g(-0.05), WY), (g(pal), WY)]; R = ['walk']
    for k in range(5): P += [(g(pal + 0.3 * k), WY - 0.2 * (k + 1)), (g(pal + 0.3 * (k + 1)), WY - 0.2 * (k + 1))]; R += ['bossage', 'walk']
    P += [(g(pal + 2.6), ZB), (g(pal + 2.6), WY + 2.8), (g(-0.05), WY + 2.8)]; R += ['walk', 'bossage', 'noir', 'bossage']
    prism(CUT, 'cage_escalier', 'Y' if ax == 'X' else 'X', P, q0, q1, R, cap='bossage')
    qb = q1 if turn > 0 else q0; h = lambda t: qb + turn * t
    Q = [(h(-0.05), ZB), (h(0.3), ZB)]; RQ = ['walk']
    for k in range(6): Q += [(h(0.3 + 0.3 * k), ZB - 0.2 * (k + 1)), (h(0.6 + 0.3 * k), ZB - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
    Q += [(h(2.1), ZB - 1.2 + 1.9), (h(-0.05), ZB + 1.9)]; RQ += ['noir', 'noir', 'x']
    a, b = sorted((g(pal + 1.55), g(pal + 2.6))); prism(CUT, 'descente', ax, Q, a, b, RQ, cap='bossage')
def b01(tmp, ADD, CUT):
    body = box(tmp, 'tour', TA0, TA1, TB0, TB1, -2.0, TOP, 'bossage')
    socle(ADD)
    box(ADD, 'couronne', TA0 - OVER, TA1 + OVER, TB0 - OVER, TB1 + OVER, TOP, CROWN, 'corniche', top='walk')
    RW = ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x']; RL = ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x']
    # mur A (le long de X, joint a X = 0) et son bout
    wa = lambda h: [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, h), (CI, h), (CI, -2.0)]
    prism(ADD, 'courtine_a', 'X', wa(WY), 1.95, TA0 + 0.1, RW, cap='courtine')
    prism(ADD, 'bout_bas_a', 'X', wa(11.0), 0.0, 2.0, RL, cap='courtine')
    box(ADD, 'bout_haut_a', 0.0, 2.0, CI, -3.0, 10.95, WY, 'courtine', top='walk')
    # mur B (le long de Y, joint a Y = -20) et son bout
    wb = lambda h: [(BXT, -2.0), (BXT, 0.0), (BX1, 2.5), (BX1, h), (BX0, h), (BX0, -2.0)]
    prism(ADD, 'courtine_b', 'Y', wb(WY), JB + 1.95, TB0 + 0.1, RW, cap='courtine')
    prism(ADD, 'bout_bas_b', 'Y', wb(11.0), JB, JB + 2.0, RL, cap='courtine')
    box(ADD, 'bout_haut_b', BX0, BX1 - 3.1, JB, JB + 2.0, 10.95, WY, 'courtine', top='walk')
    # extension a pan coupe dans l'angle interieur, RABAISSEE aux 3/4 (11,25 m) : elle ne porte plus le chemin de ronde, qui passe par le tunnel
    prism(ADD, 'extension', 'Z', [(0.0, CI + 0.05), (BX0 + 0.05, CI + 0.05), (BX0 + 0.05, JB), (S1[0], S1[1]), (S0[0], S0[1])], -2.0, HEXT, ['x', 'x', 'courtine', 'courtine', 'courtine'], cap='dessus')
    # parapets creneles : creneaux centres sur le joint (comme les modules de 20 m : un demi-creneau de chaque cote du joint)
    merlons(ADD, CUT, 'X', 2.0, TA0, 0.0, PI_, OZ)
    merlons(ADD, CUT, 'Y', JB + 2.0, TB0, JB, BX1 - 0.7, BX1)
    # consoles du couronnement sur les 4 cotes
    for my, sg in ((TB1, 1), (TB0, -1)):
        k = 0
        while True:
            xk = TA0 + 0.35 + k * 1.1
            if xk > TA1 - 0.3: break
            prism(ADD, 'console', 'X', [(my - sg * 0.05, TOP - 0.7), (my + sg * (OVER - 0.02), TOP - 0.15), (my + sg * (OVER - 0.02), TOP + 0.02), (my - sg * 0.05, TOP + 0.02)], xk - 0.14, xk + 0.14, 'corniche'); k += 1
    for mx, sg in ((TA1, 1), (TA0, -1)):
        k = 0
        while True:
            yk = TB0 + 0.35 + k * 1.1
            if yk > TB1 - 0.3: break
            prism(ADD, 'console', 'Y', [(mx - sg * 0.05, TOP - 0.7), (mx + sg * (OVER - 0.02), TOP - 0.15), (mx + sg * (OVER - 0.02), TOP + 0.02), (mx - sg * 0.05, TOP + 0.02)], yk - 0.14, yk + 0.14, 'corniche'); k += 1
    X0, X1, Y0, Y1 = TA0 - OVER, TA1 + OVER, TB0 - OVER, TB1 + OVER; mh, th = 1.5, 0.6
    def rang(a0, a1):
        n = max(1, int(round((a1 - a0) / 2.4))); w = (a1 - a0) / n
        return [(a0 + k * w + 0.5, a0 + (k + 1) * w - 0.5) for k in range(n)]
    for a, b in rang(X0 + 1.0, X1 - 1.0):
        for y0, y1 in ((Y1 - th, Y1), (Y0, Y0 + th)):
            box(ADD, 'merlon_t', a, b, y0, y1, CROWN - 0.05, CROWN + mh, 'parapet'); m = (a + b) / 2
            box(CUT, 'archere_t', m - 0.06, m + 0.06, y0 - 0.2, y1 + 0.2, CROWN + 0.3, CROWN + 1.1, 'parapet')
    for a, b in rang(Y0 + 1.0, Y1 - 1.0):
        for x0, x1 in ((X0, X0 + th), (X1 - th, X1)):
            box(ADD, 'merlon_t', x0, x1, a, b, CROWN - 0.05, CROWN + mh, 'parapet'); m = (a + b) / 2
            box(CUT, 'archere_t', x0 - 0.2, x1 + 0.2, m - 0.06, m + 0.06, CROWN + 0.3, CROWN + 1.1, 'parapet')
    for cx in (X0, X1 - 1.0):
        for cy in (Y0, Y1 - 1.0): box(ADD, 'merlon_angle', cx, cx + 1.0, cy, cy + 1.0, CROWN - 0.05, CROWN + mh, 'parapet')
    # breteches (machicoulis) sur les deux faces exterieures : corps, toit, 3 consoles, 2 meurtrieres noircies (meme dessin que la tour courante)
    xm, ym = (TA0 + TA1) / 2, (TB0 + TB1) / 2; w, z0, z1, proj = 2.6, 19.6, 22.0, 1.1
    for ax, face, c in (('X', TB1, xm), ('Y', TA1, ym)):                     # ax : axe le long de la face
        t0, t1 = c - w / 2, c + w / 2; fo = face + proj; pa = 'X' if ax == 'X' else 'Y'
        bx(ADD, ax, 'breteche', t0, t1, face - 0.1, fo, z0, z1, 'bossage')
        prism(ADD, 'toit_breteche', pa, [(fo + 0.12, z1 - 0.02), (fo + 0.12, z1 + 0.2), (face - 0.1, z1 + 0.7), (face - 0.1, z1 - 0.02)], t0 - 0.12, t1 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche')
        for k in range(3):
            tk = t0 + 0.2 + (w - 0.4) * k / 2
            prism(ADD, 'console_b', pa, [(face - 0.05, z0 - 1.0), (fo - 0.05, z0 - 0.18), (fo - 0.05, z0 + 0.02), (face - 0.05, z0 + 0.02)], tk - 0.16, tk + 0.16, 'corniche')
        for k in range(2):
            ts = t0 + w * (k + 1) / 3; bx(CUT, ax, 'meurtriere_b', ts - 0.07, ts + 0.07, fo - 0.35, fo + 0.1, z0 + 0.5, z1 - 0.4, 'noir')
    # meurtrieres creusees et noircies (0,14 x 1,5 m, 0,35 m) : 2 par face, de part et d'autre de la breteche ou du mur ; une basse par face exterieure
    D = 0.35
    for x in (xm - 5.0, xm + 5.0): box(CUT, 'meurtriere', x - 0.07, x + 0.07, TB1 - D, TB1 + 0.1, 18.5, 20.0, 'noir')
    for y in (ym - 5.0, ym + 5.0): box(CUT, 'meurtriere', TA1 - D, TA1 + 0.1, y - 0.07, y + 0.07, 18.5, 20.0, 'noir')
    for y in (2.0, -11.5): box(CUT, 'meurtriere', TA0 - 0.1, TA0 + D, y - 0.07, y + 0.07, 18.5, 20.0, 'noir')
    for x in (22.5, 8.5): box(CUT, 'meurtriere', x - 0.07, x + 0.07, TB0 - 0.1, TB0 + D, 18.5, 20.0, 'noir')
    box(CUT, 'meurtriere_basse', xm - 0.07, xm + 0.07, TB1 - D, TB1 + 0.75, 7.0, 8.5, 'noir'); box(CUT, 'meurtriere_basse', TA1 - D, TA1 + 0.75, ym - 0.07, ym + 0.07, 7.0, 8.5, 'noir')
    # ---- tunnel coude du chemin de ronde a travers la tour : branche A le long de X (z jeu 2..7), branche B le long de Y (x jeu -18,1..-13,1)
    va = drop_arch(PZ0, PZ1, SPRING, SEG, 0.6); vb = drop_arch(PX0, PX1, SPRING, SEG, 0.6)
    prism(CUT, 'passage_a', 'X', [(-PZ0, WY), (-PZ1, WY)] + [(-z, y) for z, y in va[::-1]], TA0 - 1.0, PX1, ['walk', 'bossage'] + ['voute'] * (len(va) - 1) + ['bossage'], cap='bossage')
    prism(CUT, 'passage_b', 'Y', [(PX1, WY), (PX0, WY)] + list(vb), TB0 - 1.0, -PZ0, ['walk', 'bossage'] + ['voute'] * (len(vb) - 1) + ['bossage'], cap='bossage')
    # ---- sorties a 15 m : 2 baies encadrees de 2,8 m dans les parois cote ville du tunnel, a l'angle interieur du coude ; elles donnent sur un
    # palier commun de 2,8 x 2,8 m, puis 5 marches qui descendent, palier bas, quart de tour sous le massif (jamais de cul-de-sac)
    xa, xb = PX0 - 0.6 - 2.8, PX0 - 0.6; ya, yb = -PZ1 - 0.6 - 2.8, -PZ1 - 0.6          # palier : X 9,7..12,5 ; Y -10,4..-7,6
    ap = drop_arch(xa, xb, DH, 8, 0.6); G.arch_cut(CUT, 'sortie_a', xa, xb, DH, WY, yb - 0.02, -PZ1 + 0.3, ap, 'bossage', 'x')
    ap = drop_arch(ya, yb, DH, 8, 0.6); prism(CUT, 'sortie_b', 'X', [(ya, WY), (yb, WY)] + ap[::-1], xb - 0.02, PX0 + 0.3, ['x', 'bossage'] + ['voute'] * (len(ap) - 1) + ['bossage'], cap='x')
    cage(CUT, 'X', xb, -1, ya, yb, -1, pal=2.8)
    # ---- entrees au sol : 2 portes dans le pan coupe de l'extension, puis volee droite qui monte dans le massif (meme dessin que la tour courante)
    for a, b in PORTES:
        ap = drop_arch(a, b, DG[0], 8, 0.6); dc = G.arch_cut(CUT, 'porte_sol', a, b, DG[0], 0.0, -1.4, DG[1], ap, 'bossage', 'x')
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
        diag(dc); Y0 = DG[1]
        P = [(Y0 - 0.05, 0.0), (Y0 + 1.0, 0.0)]; R = ['walk']
        for k in range(14):
            y = Y0 + 1.0 + 0.3 * k; P += [(y, 0.2 * (k + 1)), (y + 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
        P += [(Y0 + 5.2, 6.1), (Y0 - 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
        diag(prism(CUT, 'volee_sol', 'X', P, a, b, R, cap='bossage'))
    def decor(bm):
        Dc = []
        for a, b in PORTES:                                                  # encadrements des portes du pan coupe
            fw = 0.35; inn = [(a, 2.5)] + drop_arch(a, b, DG[0], 8, 0.6)[1:-1] + [(b, 2.5)]; out = [(a - fw, 2.5)] + drop_arch(a - fw, b + fw, DG[0], 8, 0.6)[1:-1] + [(b + fw, 2.5)]
            Dc.append(('archivolte_porte', K.anneau(bm, inn, out, lambda p, d: W3(p[0], d, p[1]), 0.0, -0.15)))
        fw = 0.3                                                             # encadrements des 2 sorties, dans le tunnel
        inn = [(xa, WY)] + drop_arch(xa, xb, DH, 8, 0.6) + [(xb, WY)]; out = [(xa - fw, WY)] + drop_arch(xa - fw, xb + fw, DH, 8, 0.6) + [(xb + fw, WY)]
        Dc.append(('archivolte_sortie', K.anneau(bm, inn[::-1], out[::-1], lambda p, d: (p[0], d, p[1]), -PZ1, -PZ1 + 0.12)))
        inn = [(ya, WY)] + drop_arch(ya, yb, DH, 8, 0.6) + [(yb, WY)]; out = [(ya - fw, WY)] + drop_arch(ya - fw, yb + fw, DH, 8, 0.6) + [(yb + fw, WY)]
        Dc.append(('archivolte_sortie', K.anneau(bm, inn, out, lambda p, d: (d, p[0], p[1]), PX0, PX0 + 0.12)))
        # archivoltes des deux bouches du tunnel
        ra = drop_arch(PZ0 - 0.45, PZ1 + 0.45, SPRING, SEG, 0.6); rb = drop_arch(PX0 - 0.45, PX1 + 0.45, SPRING, SEG, 0.6)
        inn = [(-PZ0, WY + 0.2)] + [(-z, y) for z, y in va] + [(-PZ1, WY + 0.2)]; out = [(-PZ0 + 0.45, WY + 0.2)] + [(-z, y) for z, y in ra] + [(-PZ1 - 0.45, WY + 0.2)]
        Dc.append(('archivolte_ronde', K.anneau(bm, inn, out, lambda p, d: (d, p[0], p[1]), TA0, TA0 - 0.18)))
        inn = [(PX0, WY + 0.2)] + list(vb) + [(PX1, WY + 0.2)]; out = [(PX0 - 0.45, WY + 0.2)] + list(rb) + [(PX1 + 0.45, WY + 0.2)]
        Dc.append(('archivolte_ronde', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), TB0, TB0 - 0.18)))
        # cordons (2,5..2,8) et corniches (14,75..15,0)
        Dc.append(('cordon', open_box(bm, 0.0, TA0, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)))
        Dc.append(('corniche', open_box(bm, 0.0, TA0, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)))
        Dc.append(('cordon', open_box(bm, BX1, BX1 + 0.12, JB, TB0, 2.5, 2.8, 'cordon', back='x0', ends=False)))
        Dc.append(('corniche', open_box(bm, BX1, BX1 + 0.15, JB, TB0, 14.75, 15.0, 'corniche', back='x0', ends=False)))
        Dc.append(('cordon', open_box(bm, TA0 - 0.12, TA1 + 0.12, TB1, TB1 + 0.12, 2.5, 2.8, 'cordon', back='y0')))             # face avant de la tour
        Dc.append(('cordon', open_box(bm, TA1, TA1 + 0.12, TB0 - 0.12, TB1, 2.5, 2.8, 'cordon', back='x0', ends=False)))        # face exterieure cote B
        Dc.append(('cordon', open_box(bm, TA0 - 0.12, TA0, OZ + 0.12, TB1, 2.5, 2.8, 'cordon', back='x1', ends=False)))         # flanc devant le mur A
        Dc.append(('cordon', open_box(bm, BX1 + 0.12, TA1 + 0.12, TB0 - 0.12, TB0, 2.5, 2.8, 'cordon', back='y1')))              # flanc devant le mur B
        for a0, a1 in ((0.0, PORTES[0][0] - 0.35), (PORTES[0][1] + 0.35, PORTES[1][0] - 0.35), (PORTES[1][1] + 0.35, LD)):        # cordon du pan coupe, interrompu aux portes
            fs = open_box(bm, a0, a1, -0.12, 0.0, 2.5, 2.8, 'cordon', back='y1', ends=False)
            for v in {v for f in fs for v in f.verts}: v.co = W3(v.co.x, v.co.y, v.co.z)
            Dc.append(('cordon', fs))
        return Dc
    return body, decor
def bout_a(tmp, ADD, CUT):
    body = box(tmp, 'bout', 0.0, 2.0, -3.0, OZ, 11.0, WY, 'courtine', top='walk'); merlons(ADD, CUT, 'X', 0.0, 2.0, 0.0, PI_, OZ); return body, (lambda bm: [])
def bout_b(tmp, ADD, CUT):
    body = box(tmp, 'bout', BX1 - 3.1, BX1, JB, JB + 2.0, 11.0, WY, 'courtine', top='walk'); merlons(ADD, CUT, 'Y', JB, JB + 2.0, JB, BX1 - 0.7, BX1); return body, (lambda bm: [])
P1 = piece('piece01', b01, z_parapet_refs=(15.0, 25.0)); P2 = piece('piece02', bout_b); P3 = piece('piece03', bout_a)      # piece02 = bout du mur B, piece03 = bout du mur A, comme le vanilla
# ---- extension, tiers superieur (10 -> 15 m) : charpente en bois consolidee par des planches, plancher praticable a 15,0 m (regle de l'auteur, 04/12)
# Construite dans le repere du pan coupe (X = abscisse a le long du pan, Y = profondeur d vers le massif), puis deplacee comme les volumes de pierre.
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); ti.image.pack()
B = KB.Bois(); R2 = math.sqrt(2.0); AM = LD / 2; bas = lambda f: f.normal.z < -0.9
dmin = lambda a: max(0.0, -a, a - LD)                                        # bords libres : pan coupe et les deux joints
dmax = lambda a: min(a + 2 * R2, max(TA0 * R2 - a, a - (LD - TA0 * R2)), BX0 * R2 - a)          # fond : mur A, angle de la tour, mur B
ZS, ZP, ZH, ZJ, ZD = HEXT, 14.40, 14.70, 14.92, WY                           # pierre / tete des poteaux / dessus des sablieres / dessus des solives / plancher
def poteau(a, d, z0, z1, c=0.28, nom='poteau'): B.membre(nom, [(d - c / 2, z0), (d + c / 2, z0), (d + c / 2, z1), (d - c / 2, z1)], a - c / 2, a + c / 2, (0, 0, 1), 0, sans=(bas,))
def long_a(a0, a1, d0, d1, z0, z1, nom, rg=1): B.membre(nom, [(d0, z0), (d1, z0), (d1, z1), (d0, z1)], a0, a1, (1, 0, 0), rg)
def long_d(a, d0, d1, z0, z1, w, nom, rg=3): B.membre_y(nom, [(a - w / 2, z0), (a + w / 2, z0), (a + w / 2, z1), (a - w / 2, z1)], d0, d1, (0, 1, 0), rg)
def diag_az(d, p0, p1, w, t, nom):                                           # piece inclinee dans un plan parallele au pan coupe
    v = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-v.y, v.x)) * (w / 2)
    B.membre_y(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], d - t / 2, d + t / 2, (v.x, 0, v.y), 2)
def diag_dz(a, p0, p1, w, t, nom):                                           # piece inclinee dans un plan perpendiculaire au pan coupe
    v = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-v.y, v.x)) * (w / 2)
    B.membre(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], a - t / 2, a + t / 2, (0, v.x, v.y), 2)
# palee de rive, le long du pan coupe : 7 poteaux, sabliere, lisse a mi-hauteur, aisseliers, et une croix de planches clouee dans chaque travee
PA = [0.25 + (LD - 0.5) * k / 6 for k in range(7)]; DF = 0.22
for a in PA: poteau(a, DF, ZS, ZP)
long_a(0.05, LD - 0.05, DF - 0.15, DF + 0.15, ZP, ZH, 'sabliere'); long_a(0.11, LD - 0.11, DF - 0.07, DF + 0.07, 12.12, 12.28, 'lisse')
for a0, a1 in zip(PA[:-1], PA[1:]):
    diag_az(DF, (a0 + 0.14, ZP - 0.75), (a0 + 0.89, ZP), 0.14, 0.12, 'aisselier'); diag_az(DF, (a1 - 0.14, ZP - 0.75), (a1 - 0.89, ZP), 0.14, 0.12, 'aisselier')
    diag_az(DF - 0.165, (a0 + 0.05, ZS + 0.25), (a1 - 0.05, ZP - 0.15), 0.22, 0.05, 'planche_croix'); diag_az(DF - 0.215, (a0 + 0.05, ZP - 0.15), (a1 - 0.05, ZS + 0.25), 0.22, 0.05, 'planche_croix')
# palees interieures (la ou l'extension est profonde) : 3 poteaux, sabliere, aisseliers, de chaque cote de l'angle de la tour
DI = 2.6
for sgn in (1, -1):
    M = lambda a: AM + sgn * (AM - a)                                        # symetrie par rapport au milieu du pan
    pa = sorted(M(a) for a in (0.75, 2.9, 5.05))
    for a in pa: poteau(a, DI, ZS, ZP)
    long_a(pa[0] - 0.45, pa[-1] + 0.45, DI - 0.15, DI + 0.15, ZP, ZH, 'sabliere')
    for a0, a1 in zip(pa[:-1], pa[1:]):
        diag_az(DI, (a0 + 0.14, ZP - 0.75), (a0 + 0.89, ZP), 0.14, 0.12, 'aisselier'); diag_az(DI, (a1 - 0.14, ZP - 0.75), (a1 - 0.89, ZP), 0.14, 0.12, 'aisselier')
    for a in pa:                                                             # entretoise et contrefiche entre la palee de rive et la palee interieure
        long_d(a, DF + 0.14, DI - 0.14, 12.12, 12.28, 0.12, 'entretoise', 1); diag_dz(a, (DF + 0.14, ZS + 0.3), (DI - 0.14, 12.05), 0.14, 0.10, 'contrefiche')
# solives tous les 0,8 m environ, posees sur les sablieres et scellees dans le mur ou la tour (0,2 m)
NS = 16
for k in range(NS + 1):
    a = 0.12 + (LD - 0.24) * k / NS; long_d(a, 0.07, dmax(a) + 0.2, ZH, ZJ, 0.14, 'solive')
for a in (-0.75, LD + 0.75): long_d(a, dmin(a) + 0.07, dmax(a) + 0.2, ZH, ZJ, 0.14, 'solive')      # dans les deux pointes, pres des joints
# plancher : planches de 8 cm (fil perpendiculaire au pan), en tranches de 2,46 m au plus ; dessus a 15,0 = niveau du chemin de ronde
bm = B.bm; uvl = B.uv; EP = ZD - ZJ; CUTS = [-R2, 0.0, LD / 5, 2 * LD / 5, AM, 3 * LD / 5, 4 * LD / 5, LD, LD + R2]; NF = []
kx = [TA0 * R2 / 2 - R2, LD - (TA0 * R2 / 2 - R2)]                           # ruptures de pente de dmax (mur A -> tour, tour -> mur B)
for a0, a1 in zip(CUTS[:-1], CUTS[1:]):
    mids = [k for k in kx if a0 + 1e-6 < k < a1 - 1e-6]
    lo = [(a0, dmin(a0)), (a1, dmin(a1))]; hi = [(a1, dmax(a1))] + [(k, dmax(k)) for k in mids[::-1]] + [(a0, dmax(a0))]
    P = [q for i, q in enumerate(lo + hi) if all(abs(q[0] - r[0]) + abs(q[1] - r[1]) > 1e-6 for r in (lo + hi)[:i])]
    if len(P) < 3: continue
    top = [bm.verts.new((a, d, ZD)) for a, d in P]; bot = [bm.verts.new((a, d, ZJ)) for a, d in P]
    ft = bm.faces.new(top); fb = bm.faces.new(bot[::-1]); fe = bm.faces.new((bot[0], bot[1], top[1], top[0])) if abs(lo[0][0] - lo[1][0]) > 1e-6 else None
    for f, du in ((ft, 0.0), (fb, 2.3)):
        for l in f.loops: l[uvl].uv = ((l.vert.co.y + du) / 5.12, KB.vpx(6 + (l.vert.co.x - a0) * KB.PPM))
    if fe:
        for l in fe.loops: l[uvl].uv = ((l.vert.co.x + 3.1) / 5.12, KB.vpx(520 + 180 + (0.30 - EP) / 2 * KB.PPM + (ZD - l.vert.co.z) * KB.PPM))
    NF += [(ft, 1), (fb, -1)] + ([(fe, 0)] if fe else [])
bm.normal_update()
for f, sz in NF:
    if sz and f.normal.z * sz < 0: f.normal_flip()
    if not sz:
        c = f.calc_center_median(); out = Vector((0, -1, 0)) if 0 < c.x < LD else Vector((-1, -1, 0)) if c.x < 0 else Vector((1, -1, 0))
        if f.normal.dot(out) < 0: f.normal_flip()
B.rep.append('plancher')
# rambarde du pan coupe : poteaux de 10 cm au debut, a la fin et tous les 1,37 m, main courante a 1 m, sous-lisse a 0,5 m
for k in range(10): a = 0.1 + (LD - 0.2) * k / 9; B.membre('potelet', [(0.03, ZD), (0.13, ZD), (0.13, ZD + 1.0), (0.03, ZD + 1.0)], a - 0.05, a + 0.05, (0, 0, 1), 0, sans=(bas,))
long_a(0.05, LD - 0.05, 0.04, 0.12, ZD + 0.90, ZD + 1.0, 'main_courante'); long_a(0.15, LD - 0.15, 0.05, 0.11, ZD + 0.45, ZD + 0.53, 'sous_lisse')
for v in bm.verts: v.co = W3(v.co.x, v.co.y, v.co.z)                          # du repere du pan coupe au repere du modele
bm.normal_update()
# rambardes des deux joints (bords libres du plancher, face au vide a cote du mur voisin) : dans le repere du modele
def rail_y(X, y0, y1):
    for y in (y0 + 0.9, y1 - 0.08): B.membre('potelet', [(y - 0.05, ZD), (y + 0.05, ZD), (y + 0.05, ZD + 1.0), (y - 0.05, ZD + 1.0)], X - 0.05, X + 0.05, (0, 0, 1), 0, sans=(bas,))
    B.membre_y('main_courante', [(X - 0.04, ZD + 0.90), (X + 0.04, ZD + 0.90), (X + 0.04, ZD + 1.0), (X - 0.04, ZD + 1.0)], y0, y1, (0, 1, 0), 1)
    B.membre_y('sous_lisse', [(X - 0.03, ZD + 0.45), (X + 0.03, ZD + 0.45), (X + 0.03, ZD + 0.53), (X - 0.03, ZD + 0.53)], y0, y1, (0, 1, 0), 1)
def rail_x(Y, x0, x1):
    for x in (x0 + 0.08, x1 - 0.9): B.membre('potelet', [(Y - 0.05, ZD), (Y + 0.05, ZD), (Y + 0.05, ZD + 1.0), (Y - 0.05, ZD + 1.0)], x - 0.05, x + 0.05, (0, 0, 1), 0, sans=(bas,))
    B.membre('main_courante', [(Y - 0.04, ZD + 0.90), (Y + 0.04, ZD + 0.90), (Y + 0.04, ZD + 1.0), (Y - 0.04, ZD + 1.0)], x0, x1, (1, 0, 0), 1)
    B.membre('sous_lisse', [(Y - 0.03, ZD + 0.45), (Y + 0.03, ZD + 0.45), (Y + 0.03, ZD + 0.53), (Y - 0.03, ZD + 0.53)], x0, x1, (1, 0, 0), 1)
rail_y(0.08, S0[1] + 0.1, CI); rail_x(JB + 0.08, S1[0] + 0.1, BX0)
ob = K.to_object(B.finir(), 'piece01_bois', bpy.data.collections['piece01'], [MB]); print('bois : pieces', len(B.rep), K.cg.stats(ob.data))
# ---- chaines d'angle (calque P9) : les 4 angles de la tour. Angle interieur noye dans les murs : seulement au-dessus du chemin de ronde.
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.02; WCH = 1.2
def bande(corner, d_along, n_out, gauche, k_var, zs):
    cx, cy = corner; z = zs
    while z < 23.3 - 1e-6:
        k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, 23.3); var = (k + k_var) % 2
        o = Vector((cx + n_out[0] * EPS, cy + n_out[1] * EPS, 0)); a = Vector((d_along[0], d_along[1], 0)) * WCH
        q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(Vector((n_out[0], n_out[1], 0))) < 0: f.normal_flip()
        for l in f.loops:
            p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
            px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
            l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
        z = z1
xc, yc = (TA0 + TA1) / 2, (TB0 + TB1) / 2
for cx, sx in ((TA1, 1), (TA0, -1)):
    for cy, sy in ((TB1, 1), (TB0, -1)):
        zs = WY + 0.05 if (sx < 0 and sy < 0) else 2.8                      # angle interieur : au-dessus du plancher de l'extension seulement
        fg = sx * sy > 0; kv = (0 if sx > 0 else 1) + (0 if sy > 0 else 1)
        bande((cx, cy), (0, -sy), (sx, 0), fg, kv, zs); bande((cx, cy), (-sx, 0), (0, sy), not fg, kv, zs)
me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); nch = len(bm.faces); bm.free(); me.materials.append(MA)
oc = bpy.data.objects.new('piece01_chaine', me); bpy.data.collections['piece01'].objects.link(oc); print('chaines : faces', nch)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

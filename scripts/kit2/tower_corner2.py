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
PX0, PX1 = 13.1, 18.1; HEXT = 10.0                  # v4 : extension = base en pierre de 10 m (2/3 de la hauteur), sans bois au-dessus
BX0, BX1, BXT = 10.7, 20.1, 22.0                    # mur B : cote ville X 10,7, parement X 20,1, pied du talus X 22
JB = -20.0                                          # joint du mur B (z jeu 20)
S0 = (0.0, -11.3); S1 = (8.7, -20.0)                # pan coupe de l'extension (x jeu 0, z 11,3) -> (x jeu -8,7, z 20)
LD = math.hypot(S1[0] - S0[0], S1[1] - S0[1]); U = ((S1[0] - S0[0]) / LD, (S1[1] - S0[1]) / LD); N = (-U[1], U[0])      # N : vers l'interieur du massif
assert N[0] > 0 and N[1] > 0
DG = (2.4, 1.0); PORTES = ((1.6, 4.7), (7.6, 10.7))  # portes au sol dans le pan coupe : abscisses le long du pan, naissance 2,4 m, mur de 1,0 m
DH = 16.0; CP = 1.9
ZE, KR, OV = 10.0, 0.55, 0.5                         # v5 corps de garde : toit en appentis sur l'extension (egout a 10 m sur le pan coupe, pente 0,55, debord 0,5 m)
FEN = (3.15, 6.15, 9.15); FZ = (6.6, 7.9)             # 3 fenetres a volets, alignees (au-dessus des 2 portes et entre elles)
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
    prism(ADD, 'courtine_a', 'X', wa(WY), 2.0, TA0 + 0.1, RW, cap='courtine')        # audit du 05/12 : 1,95 laissait 5 cm de faces superposees avec le bout de 2,00 m
    prism(ADD, 'bout_bas_a', 'X', wa(11.0), 0.0, 2.0, RL, cap='courtine')
    box(ADD, 'bout_haut_a', 0.0, 2.0, CI, -3.0, 10.95, WY, 'courtine', top='walk')
    box(ADD, 'rebord', 0.0, TA0 + 0.1, CI, LIP, WY - 0.05, 15.2, 'parapet')            # v4 : rebord cote ville retabli (plus de plancher de plain-pied)
    # mur B (le long de Y, joint a Y = -20) et son bout
    wb = lambda h: [(BXT, -2.0), (BXT, 0.0), (BX1, 2.5), (BX1, h), (BX0, h), (BX0, -2.0)]
    prism(ADD, 'courtine_b', 'Y', wb(WY), JB + 2.0, TB0 + 0.1, RW, cap='courtine')
    prism(ADD, 'bout_bas_b', 'Y', wb(11.0), JB, JB + 2.0, RL, cap='courtine')
    box(ADD, 'bout_haut_b', BX0, BX1 - 3.1, JB, JB + 2.0, 10.95, WY, 'courtine', top='walk')
    box(ADD, 'rebord', BX0, BX0 + 0.3, JB, TB0 + 0.1, WY - 0.05, 15.2, 'parapet')
    # extension a pan coupe dans l'angle interieur, RABAISSEE aux 3/4 (11,25 m) : elle ne porte plus le chemin de ronde, qui passe par le tunnel
    prism(ADD, 'extension', 'Z', [(0.0, CI + 0.05), (BX0 + 0.05, CI + 0.05), (BX0 + 0.05, JB), (S1[0], S1[1]), (S0[0], S0[1])], -2.0, HEXT, ['x', 'x', 'courtine', 'courtine', 'courtine'], cap='dessus')
    # v5 : comble en pierre sous le toit en appentis (dessus incline : hauteur = ZE + KR x distance au pan coupe)
    Pc = [(0.0, CI + 0.05), (BX0 + 0.05, CI + 0.05), (BX0 + 0.05, JB), (S1[0], S1[1]), (S0[0], S0[1])]; bmc = bmesh.new()
    dd = lambda q: (q[0] - S0[0]) * N[0] + (q[1] - S0[1]) * N[1]
    vb = [bmc.verts.new((q[0], q[1], HEXT - 0.05)) for q in Pc]; vt = [bmc.verts.new((q[0], q[1], ZE + KR * max(dd(q), 0.0))) for q in Pc]
    for i, r in enumerate(['x', 'x', 'courtine', 'courtine', 'courtine']): bmc.faces.new((vb[i], vb[(i + 1) % 5], vt[(i + 1) % 5], vt[i])).material_index = RI[r]
    bmc.faces.new(vb[::-1]).material_index = RI['x']; bmc.faces.new(vt).material_index = RI['dessus']; G.new_obj('comble', bmc, ADD)
    for af in FEN: diag(box(CUT, 'meurtriere', af - 0.4, af + 0.4, -0.1, 0.35, FZ[0], FZ[1], 'noir'))      # fenetres renfoncees et noircies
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
        ap = drop_arch(a, b, DG[0], 8, 0.6); dc = G.arch_cut(CUT, 'porte_sol', a, b, DG[0], 0.03, -1.4, DG[1], ap, 'bossage', 'x')
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
        diag(dc); Y0 = DG[1]
        P = [(Y0 - 0.05, 0.03), (Y0 + 1.0, 0.03)]; R = ['walk']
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
        def _dehors(fs):          # audit du 05/12 : apres le passage au repere du modele, les faces du decor du pan coupe pouvaient etre a l'envers (corniche vue de dos par-dessous)
            vs = list({v for f in fs for v in f.verts}); C = sum((v.co for v in vs), Vector()) / len(vs)
            for f in fs:
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - C) < 0: f.normal_flip()
        fs = open_box(bm, 0.0, LD, -0.12, 0.0, 9.4, 9.7, 'corniche', back='y1', ends=False)                                  # v5 : corniche sous l'egout du toit
        for v in {v for f in fs for v in f.verts}: v.co = W3(v.co.x, v.co.y, v.co.z)
        _dehors(fs); Dc.append(('corniche', fs))
        # 5 Dec (author): stone flashing (solin) where the lean-to roof meets the walls: a sloped fillet 14 cm out on the roof, 16 cm up the wall
        R2_ = math.sqrt(2.0); dmx = lambda a: min(a + 2 * R2_, max(TA0 * R2_ - a, a - (LD - TA0 * R2_)), BX0 * R2_ - a); zr_ = lambda d: ZE + KR * d
        aa = [LD * i / 400 for i in range(401)]; pl = [(aa[0], dmx(aa[0]))]
        for i in range(1, 400):
            if abs((dmx(aa[i]) - dmx(aa[i - 1])) - (dmx(aa[i + 1]) - dmx(aa[i]))) > 1e-6: pl.append((aa[i], dmx(aa[i])))
        pl.append((aa[-1], dmx(aa[-1]))); fs = []
        for (a0_, d0_), (a1_, d1_) in zip(pl[:-1], pl[1:]):
            L_ = math.hypot(a1_ - a0_, d1_ - d0_)
            if L_ < 0.05: continue
            nx_, nd_ = (d1_ - d0_) / L_, -(a1_ - a0_) / L_
            if nd_ > 0: nx_, nd_ = -nx_, -nd_                       # normal of the wall, toward the roof (lower side)
            q = [(a0_ + nx_ * 0.14, d0_ + nd_ * 0.14, zr_(d0_ + nd_ * 0.14) + 0.07), (a1_ + nx_ * 0.14, d1_ + nd_ * 0.14, zr_(d1_ + nd_ * 0.14) + 0.07), (a1_ + nx_ * 0.004, d1_ + nd_ * 0.004, zr_(d1_) + 0.22), (a0_ + nx_ * 0.004, d0_ + nd_ * 0.004, zr_(d0_) + 0.22)]
            vs_ = [bm.verts.new(W3(*p)) for p in q]; f = bm.faces.new(vs_); f.material_index = RI['cordon']; f.normal_update()
            uvl_ = bm.loops.layers.uv['UVMap']; f[bm.faces.layers.int['uvfixe']] = 1          # UV laid by hand in the string-course band of the atlas (the automatic one picked a dark texel on one segment)
            for l in f.loops:
                k_ = vs_.index(l.vert); l[uvl_].uv = ((a0_ if k_ in (0, 3) else a0_ + L_) / 20.48, 1 - (440 - (22.0 if k_ >= 2 else 0.0)) / 4096)
            if f.normal.z < 0: f.normal_flip()
            fs.append(f)
        if fs: Dc.append(('fixe_solin', fs))
        for a0, a1 in ((0.0, PORTES[0][0] - 0.35), (PORTES[0][1] + 0.35, PORTES[1][0] - 0.35), (PORTES[1][1] + 0.35, LD)):        # cordon du pan coupe, interrompu aux portes
            fs = open_box(bm, a0, a1, -0.12, 0.0, 2.5, 2.8, 'cordon', back='y1', ends=False)
            for v in {v for f in fs for v in f.verts}: v.co = W3(v.co.x, v.co.y, v.co.z)
            _dehors(fs); Dc.append(('cordon', fs))
        return Dc
    return body, decor
def bout_a(tmp, ADD, CUT):
    body = box(tmp, 'bout', 0.0, 2.0, -3.0, OZ, 11.0, WY, 'courtine', top='walk'); merlons(ADD, CUT, 'X', 0.0, 2.0, 0.0, PI_, OZ); return body, (lambda bm: [])
def bout_b(tmp, ADD, CUT):
    body = box(tmp, 'bout', BX1 - 3.1, BX1, JB, JB + 2.0, 11.0, WY, 'courtine', top='walk'); merlons(ADD, CUT, 'Y', JB, JB + 2.0, JB, BX1 - 0.7, BX1); return body, (lambda bm: [])
P1 = piece('piece01', b01, z_parapet_refs=(15.0, 25.0)); P2 = piece('piece02', bout_b); P3 = piece('piece03', bout_a)      # piece02 = bout du mur B, piece03 = bout du mur A, comme le vanilla
# v5 (demande de l'auteur, 04/12) : l'extension devient un CORPS DE GARDE : base en pierre de 10 m (2 portes), toit en appentis en planches,
# abouts de chevrons, 3 fenetres a volets. Pas de plancher praticable (le tunnel suffit). v3 : tower_corner2_v3_bois.py.
# Tout le bois est construit dans le repere du pan coupe (X = abscisse a, Y = profondeur d vers le massif), puis deplace.
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); ti.image.pack()
B = KB.Bois(); R2 = math.sqrt(2.0)
dmin = lambda a: max(0.0, -a, a - LD)
dmax = lambda a: min(a + 2 * R2, max(TA0 * R2 - a, a - (LD - TA0 * R2)), BX0 * R2 - a)          # fond : mur A, angle de la tour, mur B
zr = lambda d: ZE + KR * d                                                    # dessus de la pierre du comble
def diag_dz(a, p0, p1, w, t, nom):                                           # piece inclinee dans un plan perpendiculaire au pan coupe
    v = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); n = Vector((-v.y, v.x)) * (w / 2)
    B.membre(nom, [(p0[0] - n.x, p0[1] - n.y), (p1[0] - n.x, p1[1] - n.y), (p1[0] + n.x, p1[1] + n.y), (p0[0] + n.x, p0[1] + n.y)], a - t / 2, a + t / 2, (0, v.x, v.y), 2)
# abouts de chevrons sous le debord, tous les 0,93 m
NCH = 13
for k in range(NCH + 1):
    a = 0.3 + (LD - 0.6) * k / NCH; diag_dz(a, (-OV + 0.04, zr(-OV + 0.04) - 0.10), (0.2, zr(0.2) - 0.10), 0.14, 0.10, 'chevron')
# fenetres : appui, linteau et deux volets ouverts par fenetre
for af in FEN:
    B.membre('appui', [(-0.07, FZ[0] - 0.13), (-0.002, FZ[0] - 0.13), (-0.002, FZ[0] - 0.005), (-0.07, FZ[0] - 0.005)], af - 0.55, af + 0.55, (1, 0, 0), 1)
    B.membre('linteau', [(-0.06, FZ[1] + 0.005), (-0.002, FZ[1] + 0.005), (-0.002, FZ[1] + 0.18), (-0.06, FZ[1] + 0.18)], af - 0.6, af + 0.6, (1, 0, 0), 1)
    for x0 in (af - 0.82, af + 0.4): B.membre('volet', [(-0.042, FZ[0]), (-0.002, FZ[0]), (-0.002, FZ[1]), (-0.042, FZ[1])], x0, x0 + 0.42, (0, 0, 1), 0)
# pas d'auvent au-dessus des portes (retire a la demande de l'auteur, 04/12)
# 5 Dec (author): wooden leaves at the two ground doors, open at 90 degrees against the reveals, 1.5 m long (they end before the first step)
for _a, _b in PORTES:
    for xa, xb in ((_a + 0.01, _a + 0.08), (_b - 0.08, _b - 0.01)): B.membre('vantail', [(0.10, 0.04), (1.60, 0.04), (1.60, DG[0] - 0.05), (0.10, DG[0] - 0.05)], xa, xb, (0, 0, 1), 0)
# couverture du toit : planches dans le sens de la pente, en tranches de 2,46 m au plus ; elle penetre de 2 cm dans la pierre du comble
bm = B.bm; uvl = B.uv; CUTS = [-R2, 0.0, LD / 5, 2 * LD / 5, LD / 2, 3 * LD / 5, 4 * LD / 5, LD, LD + R2]; NF = []
kx = [TA0 * R2 / 2 - R2, LD - (TA0 * R2 / 2 - R2)]
for a0, a1 in zip(CUTS[:-1], CUTS[1:]):
    ins = a0 > -1e-6 and a1 < LD + 1e-6; mids = [k for k in kx if a0 + 1e-6 < k < a1 - 1e-6]
    lo = [(a0, -OV), (a1, -OV)] if ins else [(a0, dmin(a0)), (a1, dmin(a1))]
    hi = [(a1, dmax(a1) + 0.05)] + [(k, dmax(k) + 0.05) for k in mids[::-1]] + [(a0, dmax(a0) + 0.05)]
    P = [q for i, q in enumerate(lo + hi) if all(abs(q[0] - r[0]) + abs(q[1] - r[1]) > 1e-6 for r in (lo + hi)[:i])]
    if len(P) < 3: continue
    top = [bm.verts.new((a, d, zr(d) + 0.06)) for a, d in P]; bot = [bm.verts.new((a, d, zr(d) - 0.02)) for a, d in P]
    ft = bm.faces.new(top); fb = bm.faces.new(bot[::-1]); fe = bm.faces.new((bot[0], bot[1], top[1], top[0]))
    for f, du in ((ft, 0.0), (fb, 2.3)):
        for l in f.loops: l[uvl].uv = ((l.vert.co.y + du) / 5.12, KB.vpx(6 + (l.vert.co.x - a0) * KB.PPM))
    for l in fe.loops: l[uvl].uv = ((l.vert.co.x + l.vert.co.y + 3.1) / 5.12, KB.vpx(520 + 180 + 0.11 * KB.PPM + (zr(l.vert.co.y) + 0.06 - l.vert.co.z) * KB.PPM))
    NF += [(ft, 1), (fb, -1), (fe, 0)]
for ae, sg in ((0.0, -1), (LD, 1)):                                           # petites rives du debord, aux deux bouts du pan
    q = [bm.verts.new((ae, d, zr(d) + dz)) for d, dz in ((-OV, -0.02), (0.0, -0.02), (0.0, 0.06), (-OV, 0.06))]; f = bm.faces.new(q)
    for l in f.loops: l[uvl].uv = ((l.vert.co.y + 4.0) / 5.12, KB.vpx(520 + 180 + 0.11 * KB.PPM + (zr(l.vert.co.y) + 0.06 - l.vert.co.z) * KB.PPM))
    NF.append((f, 2 * sg))
bm.normal_update()
for f, sz in NF:
    if abs(sz) == 1 and f.normal.z * sz < 0: f.normal_flip()
    if abs(sz) == 2 and f.normal.x * sz < 0: f.normal_flip()
    if sz == 0:
        c = f.calc_center_median(); out = Vector((0, -1, 0)) if 0 < c.x < LD else Vector((-1, -1, 0)) if c.x < 0 else Vector((1, -1, 0))
        if f.normal.dot(out) < 0: f.normal_flip()
B.rep.append('couverture')
for v in bm.verts: v.co = W3(v.co.x, v.co.y, v.co.z)                          # du repere du pan coupe au repere du modele
bm.normal_update()
ob = K.to_object(B.finir(), 'piece01_bois', bpy.data.collections['piece01'], [MB]); print('bois : pieces', len(B.rep), K.cg.stats(ob.data))
# ---- chaines d'angle (calque P9) : les 4 angles de la tour. Angle interieur noye dans les murs : seulement au-dessus du chemin de ronde.
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.012; WCH = 1.2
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
# audit du 05/12 : rien ne depasse les joints (x jeu = 0 -> X = 0 ; z jeu = 20 -> Y = -20). Corniche et cordon du pan coupe depassaient de 8,5 cm, le toit et les abouts de chevrons de 35 cm.
for o in bpy.data.collections['piece01'].objects:
    if o.type != 'MESH': continue
    b_ = bmesh.new(); b_.from_mesh(o.data); n0 = len(b_.faces)
    for co, no in (((0, 0, 0), (-1, 0, 0)), ((0, JB, 0), (0, -1, 0))):
        bmesh.ops.bisect_plane(b_, geom=b_.verts[:] + b_.edges[:] + b_.faces[:], plane_co=co, plane_no=no, clear_outer=True, clear_inner=False, dist=1e-5)
    b_.to_mesh(o.data); b_.free()
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

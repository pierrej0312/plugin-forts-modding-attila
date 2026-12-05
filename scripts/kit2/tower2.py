# -*- coding: utf-8 -*-
"""Tour jerusalem_fort_tower reconstruite selon la doc 21 (LOD 0, etat intact) : piece01 (tour traversante + courtines) et bouts piece02 / piece03.
Cotes de build_tower() / TW de jerusalem_wall_kit.py. Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.
Ecarts voulus par rapport a l'ancien modele (signales dans le compte rendu) : meurtrieres creusees et noircies, placees sur les
emetteurs de fleches du fichier tech ; socle taluse sur les 4 cotes (emprise = zone interdite du fichier tech, +-6,6) ;
consoles du couronnement sur les 4 cotes ; chaines d'angle en calque P9 sur les 4 angles.
usage : python tower2.py -- <base.blend (materiaux)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box, drop_arch, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
L, E = 10.0, 8.0; OZ, CI, PI_, LIP, WY = 0.1, -9.3, -0.6, -9.0, 15.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
TX, YF, YB, TOP, CROWN, OVER = 6.0, 4.5, -13.8, 24.0, 25.0, 0.35
PZ0, PZ1, SPRING, SEG = 2.0, 7.0, 18.0, 12
DETRUIT = bool(os.environ.get('DETRUIT'))
DG = (1.0, 4.1, 2.4, 1.0)        # portes au sol cote ville : |x| de 1,0 a 4,1 (comme le vanilla), naissance de l'arc a 2,4 m, mur de 1,0 m puis volee montante
DH = (1.4, 4.2, 16.0)            # sorties dans le passage du chemin de ronde : |x| de 1,4 a 4,2, naissance de l'arc a 16,0 m
CG, CP = 5.45, 1.9                # cage d'escalier derriere chaque sortie : jusqu'a |x| = 5,45, profonde de 1,9 m
VAR = CF.CFG.get('tour')          # None : tour courante ; 'fin_g' / 'fin_d' : tours de fin de rempart (vanilla tower_end_left / _right)
# cotes ou un mur s'accroche. False : cote Blender +X (x jeu negatif) ; True : cote x jeu positif. end_left du vanilla = mur du cote x jeu positif
MURS = {None: (False, True), 'fin_g': (True,), 'fin_d': (False,)}[VAR]
FERME = 1.2                       # epaisseur du mur qui ferme le passage du cote sans rempart (tunnel en impasse)
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-8, 9)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = MTOP + random.Random(1212 + int(abs(centre) * 100)).uniform(-1, 1) * 0.06
        box(col, 'merlon', a, c, PI_, OZ, SILL - 0.05, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, PI_ - 0.2, OZ + 0.2, 16.15, 16.6, 'parapet')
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
    """socle taluse d'un seul tenant : vertical de -2 a 0 (emprise +-6,6 ; -14,4 .. 5,1), puis fruit jusqu'au nu de la tour a 2,5 m"""
    bm = bmesh.new(); p = 0.6
    R = [[(-TX - a, YB - a), (TX + a, YB - a), (TX + a, YF + a), (-TX - a, YF + a)] for a in (p, p, 0.0)]; Z = (-2.0, 0.0, 2.5)
    V = [[bm.verts.new((x, y, z)) for x, y in r] for r, z in zip(R, Z)]
    for k in range(2):
        for i in range(4): bm.faces.new((V[k][i], V[k][(i + 1) % 4], V[k + 1][(i + 1) % 4], V[k + 1][i])).material_index = RI['fond']
    bm.faces.new(V[0][::-1]).material_index = RI['x']; bm.faces.new(V[2]).material_index = RI['x']
    return G.new_obj('socle', bm, col)
def b01(tmp, ADD, CUT):
    body = box(tmp, 'tour', -TX, TX, YB, YF, -2.0, TOP, 'bossage')
    socle(ADD)
    box(ADD, 'couronne', -TX - OVER, TX + OVER, YB - OVER, YF + OVER, TOP, CROWN, 'corniche', top='walk')
    wall = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, -2.0)]
    low = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, -2.0)]
    for s in MURS:
        prism(ADD, 'courtine', 'X', wall, TX - 0.1, E, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine', mirror_x=s)
        prism(ADD, 'bout_bas', 'X', low, E - 0.05, L, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine', mirror_x=s)
        box(ADD, 'bout_haut', E - 0.05, L, CI, -3.0, 10.95, WY, 'courtine', top='walk', mirror_x=s)
        box(ADD, 'rebord', TX - 0.1, L, CI, LIP, WY - 0.05, 15.2, 'parapet', mirror_x=s)
    if False in MURS: merlons(ADD, CUT, TX, E)
    if True in MURS: merlons(ADD, CUT, -E, -TX)
    # consoles du couronnement, sur les 4 cotes
    for my in (YF, YB):
        sg = 1 if my == YF else -1; k = 0
        while True:
            xk = -TX + 0.35 + k * 1.1
            if xk > TX - 0.3: break
            prism(ADD, 'console', 'X', sorted([(my - sg * 0.05, TOP - 0.7), (my + sg * (OVER - 0.02), TOP - 0.15), (my + sg * (OVER - 0.02), TOP + 0.02), (my - sg * 0.05, TOP + 0.02)], key=lambda q: 0) , xk - 0.14, xk + 0.14, 'corniche'); k += 1
    for s in (False, True):
        k = 0
        while True:
            yk = YB + 0.35 + k * 1.1
            if yk > YF - 0.3: break
            prism(ADD, 'console', 'Y', [(TX - 0.05, TOP - 0.7), (TX + OVER - 0.02, TOP - 0.15), (TX + OVER - 0.02, TOP + 0.02), (TX - 0.05, TOP + 0.02)], yk - 0.14, yk + 0.14, 'corniche', mirror_x=s); k += 1
    # merlons du couronnement (rangs de l'ancien generateur : pas ~2,4 m, creneaux de 1 m, 1,5 m de haut) + archeres traversantes
    X0, X1, Y0, Y1 = -TX - OVER, TX + OVER, YB - OVER, YF + OVER; mh, th = 1.5, 0.6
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
    # breteche du front (corps, toit, 3 consoles, 2 meurtrieres noircies)
    w, z0, z1, proj = 2.6, 19.6, 22.0, 1.1; x0, x1 = -w / 2, w / 2; yo = YF + proj
    box(ADD, 'breteche', x0, x1, YF - 0.1, yo, z0, z1, 'bossage')
    prism(ADD, 'toit_breteche', 'X', [(yo + 0.12, z1 - 0.02), (yo + 0.12, z1 + 0.2), (YF - 0.1, z1 + 0.7), (YF - 0.1, z1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche')
    for k in range(3):
        xk = x0 + 0.2 + (w - 0.4) * k / 2
        prism(ADD, 'console_b', 'X', [(YF - 0.05, z0 - 1.0), (yo - 0.05, z0 - 0.18), (yo - 0.05, z0 + 0.02), (YF - 0.05, z0 + 0.02)], xk - 0.16, xk + 0.16, 'corniche')
    for k in range(2):
        xs = x0 + w * (k + 1) / 3; box(CUT, 'meurtriere_b', xs - 0.07, xs + 0.07, yo - 0.35, yo + 0.1, z0 + 0.5, z1 - 0.4, 'noir')
    # meurtrieres creusees (0,14 x 1,5 m, 0,35 m de profondeur), placees sur les emetteurs de fleches du fichier tech (y jeu 19,2)
    D = 0.35
    for x in (-3.5, 3.5): box(CUT, 'meurtriere', x - 0.07, x + 0.07, YF - D, YF + 0.1, 18.5, 20.0, 'noir')
    for x in (-3.5, 0.0, 3.5): box(CUT, 'meurtriere', x - 0.07, x + 0.07, YB - 0.1, YB + D, 18.5, 20.0, 'noir')
    for yy, d0, d1 in ((YF, YF - D, YF + 0.75), (YB, YB - 0.75, YB + D)): box(CUT, 'meurtriere_basse', -0.07, 0.07, d0, d1, 7.0, 8.5, 'noir')
    for s in (False, True):
        for y in (2.0, -10.5): box(CUT, 'meurtriere_flanc', TX - D, TX + 0.1, y - 0.07, y + 0.07, 18.5, 20.0, 'noir', mirror_x=s)
    # passage voute du chemin de ronde a travers la tour
    va = drop_arch(PZ0, PZ1, SPRING, SEG, 0.6)
    prof = [(-PZ0, WY), (-PZ1, WY)] + [(-z, y) for z, y in va[::-1]]
    # tour de fin de rempart : le passage est ferme du cote sans mur (tunnel en impasse)
    prism(CUT, 'passage_ronde', 'X', prof, (-TX - 1.0) if True in MURS else (-TX + FERME), (TX + 1.0) if False in MURS else (TX - FERME), ['walk', 'bossage'] + ['voute'] * (len(va) - 1) + ['bossage'], cap='bossage')
    # ---- montee sur les remparts par la tour (regle du mod du 04/12, disposition de eastern_fort_tower_c_straight_with_extension) :
    # 2 portes au sol sur la face cote ville (3 passages logiques chacune), couloir creuse de 2,2 m, fond noirci ;
    # 2 sorties encadrees dans la paroi cote ville du passage du chemin de ronde ; derriere chaque sortie, une cage ou un escalier
    # DESCEND VERS LE FLANC de la tour : on voit le palier et les premieres marches, jamais un couloir en cul-de-sac.
    for sg in (1, -1):
        a, b = sorted((sg * DG[0], sg * DG[1])); ap = drop_arch(a, b, DG[2], 8, 0.6)
        Y0 = YB + DG[3]                                                     # baie traversant le mur, puis volee droite qui MONTE dans la tour
        dc = G.arch_cut(CUT, 'porte_sol', a, b, DG[2], 0.03, YB - 1.4, Y0, ap, 'bossage', 'x')
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
        # on ne doit pas voir ou le couloir s'arrete : palier de 1 m, puis 14 marches de 0,30 x 0,20 droit devant, plafond rampant
        # parallele a la volee ; les 4 dernieres marches, le plafond et le mur du fond sont noircis (le haut de la volee se perd dans le noir)
        P = [(Y0 - 0.05, 0.03), (Y0 + 1.0, 0.03)]; R = ['walk']      # threshold 3 cm above the terrain (review v7: floor coplanar with the ground)
        for k in range(14):
            y = Y0 + 1.0 + 0.3 * k; P += [(y, 0.2 * (k + 1)), (y + 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
        P += [(Y0 + 5.2, 6.1), (Y0 - 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
        prism(CUT, 'volee_sol', 'X', P, a, b, R, cap='bossage')
        a, b = sorted((sg * DH[0], sg * DH[1])); ap = drop_arch(a, b, DH[2], 8, 0.6)
        G.arch_cut(CUT, 'sortie_haut', a, b, DH[2], WY, -PZ1 - 0.62, -PZ1 + 0.3, ap, 'bossage', 'x')      # baie dans la paroi (0,6 m)
        # cage : palier de 1,5 m a 15,0, 5 marches de 0,30 x 0,20 qui descendent vers le flanc, palier bas de 1,05 m a 14,0 ;
        # puis l'escalier TOURNE d'un quart vers la ville et continue a descendre sous le massif (6 marches, noir au fond) :
        # on ne voit jamais de mur de fond, ni tour intacte, ni tour detruite (cage a ciel ouvert)
        gx = lambda x: sg * x; XB = DH[0] + 1.5 + 0.3 * 5; ZB = WY - 1.0
        P = [(DH[0] - 0.05, WY), (DH[0] + 1.5, WY)]; R = ['walk']
        for k in range(5):
            x = DH[0] + 1.5 + 0.3 * (k + 1); P += [(x - 0.3, WY - 0.2 * (k + 1)), (x, WY - 0.2 * (k + 1))]; R += ['bossage', 'walk']
        P += [(CG, ZB), (CG, WY + 2.8), (DH[0] - 0.05, WY + 2.8)]; R += ['walk', 'bossage', 'bossage' if DETRUIT else 'noir', 'bossage']
        P = [(gx(x), z) for x, z in P]
        if sg < 0: P = P[::-1]; R = R[-2::-1] + R[-1:]
        yb = -PZ1 - 0.6 - CP
        prism(CUT, 'cage_escalier', 'Y', P, yb, -PZ1 - 0.6, R, cap='bossage')
        Q = [(yb + 0.05, ZB), (yb - 0.3, ZB)]; RQ = ['walk']
        for k in range(6):
            y = yb - 0.3 - 0.3 * k; Q += [(y, ZB - 0.2 * (k + 1)), (y - 0.3, ZB - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
        Q += [(yb - 2.1, ZB - 1.2 + 1.9), (yb + 0.05, ZB + 1.9)]; RQ += ['noir', 'noir', 'x']
        a, b = sorted((sg * XB, sg * CG)); prism(CUT, 'descente', 'X', Q, a, b, RQ, cap='bossage')
    if DETRUIT:                                                          # APERCU de tour detruite : le haut est enleve par la surface de cassure
        import coupe_tour as CT
        oc = G.new_obj('coupe_tour', CT.solide(), CUT)
        for p in oc.data.polygons: p.material_index = RI['dessus']
    def decor(bm):
        Dc = []; rv = drop_arch(PZ0 - 0.45, PZ1 + 0.45, SPRING, SEG, 0.6)
        if not DETRUIT:          # 5 Dec: stone water spouts draining the top floor, two per face (front: either side of the brattice), same section as the wall gargoyles
            for gx in (-3.6, 3.6):
                Dc.append(('gargouille', open_box(bm, gx - 0.13, gx + 0.13, YF + OVER, YF + OVER + 0.6, CROWN - 0.3, CROWN - 0.1, 'corniche', back='y0')))
                Dc.append(('gargouille', open_box(bm, gx - 0.13, gx + 0.13, YB - OVER - 0.6, YB - OVER, CROWN - 0.3, CROWN - 0.1, 'corniche', back='y1')))
            for gy in (YF - 2.4, YB + 2.4):
                Dc.append(('gargouille', open_box(bm, TX + OVER, TX + OVER + 0.6, gy - 0.13, gy + 0.13, CROWN - 0.3, CROWN - 0.1, 'corniche', back='x0')))
                Dc.append(('gargouille', open_box(bm, -TX - OVER - 0.6, -TX - OVER, gy - 0.13, gy + 0.13, CROWN - 0.3, CROWN - 0.1, 'corniche', back='x1')))
        for sg in (1, -1):                                                   # encadrements des 2 portes au sol et des 2 sorties hautes
            a, b = sorted((sg * DG[0], sg * DG[1])); fw = 0.35
            inn = [(a, 2.5)] + drop_arch(a, b, DG[2], 8, 0.6)[1:-1] + [(b, 2.5)]; out = [(a - fw, 2.5)] + drop_arch(a - fw, b + fw, DG[2], 8, 0.6)[1:-1] + [(b + fw, 2.5)]
            Dc.append(('archivolte_porte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), YB, YB - 0.15)))
            a, b = sorted((sg * DH[0], sg * DH[1])); fw = 0.3
            inn = [(a, WY)] + drop_arch(a, b, DH[2], 8, 0.6) + [(b, WY)]; out = [(a - fw, WY)] + drop_arch(a - fw, b + fw, DH[2], 8, 0.6) + [(b + fw, WY)]
            if not DETRUIT: Dc.append(('archivolte_sortie', K.anneau(bm, inn[::-1], out[::-1], lambda p, d: (p[0], d, p[1]), -PZ1, -PZ1 + 0.12)))
        for s in (-1, 1):
            ouvert = (s < 0) in MURS                                          # un mur s'accroche de ce cote
            inn = [(-PZ0, WY + 0.2)] + [(-z, y) for z, y in va] + [(-PZ1, WY + 0.2)]; out = [(-PZ0 + 0.45, WY + 0.2)] + [(-z, y) for z, y in rv] + [(-PZ1 - 0.45, WY + 0.2)]
            xw, xf = s * TX, s * (TX + 0.18); n = len(inn)
            VI0 = [bm.verts.new((xw, y, z)) for y, z in inn]; VI1 = [bm.verts.new((xf, y, z)) for y, z in inn]; VO0 = [bm.verts.new((xw, y, z)) for y, z in out]; VO1 = [bm.verts.new((xf, y, z)) for y, z in out]
            fs = []
            for i in range(n - 1):
                fs += [bm.faces.new((VI1[i], VO1[i], VO1[i + 1], VI1[i + 1])), bm.faces.new((VO1[i], VO0[i], VO0[i + 1], VO1[i + 1])), bm.faces.new((VI0[i], VI1[i], VI1[i + 1], VI0[i + 1]))]
            for f in fs: f.material_index = RI['claveaux']
            # depliage en bande droite (P4 claveaux, utile 456..504 px) : U = longueur le long de l'intrados, V = travers de l'anneau,
            # les joints de la texture deviennent rayonnants ; chants : meme U, 0,18 m de V
            uvl = bm.loops.layers.uv['UVMap']; fx = bm.faces.layers.int['uvfixe']; S = [0.0]
            for (ya, za), (yb, zb) in zip(inn[:-1], inn[1:]): S.append(S[-1] + math.hypot(yb - ya, zb - za))
            def put(f, vals):
                f[fx] = 1
                for l in f.loops: u, px = vals[l.vert]; l[uvl].uv = (u / 20.48, 1 - px / 4096)
            for i in range(n - 1):
                put(fs[3 * i], {VI1[i]: (S[i], 504), VO1[i]: (S[i], 459), VO1[i + 1]: (S[i + 1], 459), VI1[i + 1]: (S[i + 1], 504)})
                put(fs[3 * i + 1], {VO1[i]: (S[i] + 7.3, 504), VO0[i]: (S[i] + 7.3, 486), VO0[i + 1]: (S[i + 1] + 7.3, 486), VO1[i + 1]: (S[i + 1] + 7.3, 504)})
                put(fs[3 * i + 2], {VI0[i]: (S[i] + 3.1, 486), VI1[i]: (S[i] + 3.1, 504), VI1[i + 1]: (S[i + 1] + 3.1, 504), VI0[i + 1]: (S[i + 1] + 3.1, 486)})
            if DETRUIT or not ouvert: bmesh.ops.delete(bm, geom=[v for v in VI0 + VI1 + VO0 + VO1], context='VERTS')      # arc tombe avec le haut, ou cote ferme
            else: Dc.append(('archivolte_ronde', fs))
            if ouvert:
                x0, x1 = sorted((s * TX, s * L)); Dc.append(('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)))
                Dc.append(('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)))
            x0, x1 = sorted((s * TX, s * (TX + 0.12)))                       # cordon de la tour sur les flancs, hors des courtines
            if ouvert:
                Dc.append(('cordon', open_box(bm, x0, x1, OZ + 0.12, YF, 2.5, 2.8, 'cordon', back='x0' if s > 0 else 'x1', ends=False)))
                Dc.append(('cordon', open_box(bm, x0, x1, YB, CI, 2.5, 2.8, 'cordon', back='x0' if s > 0 else 'x1', ends=False)))
            else: Dc.append(('cordon', open_box(bm, x0, x1, YB, YF, 2.5, 2.8, 'cordon', back='x0' if s > 0 else 'x1', ends=False)))
        Dc.append(('cordon', open_box(bm, -TX - 0.12, TX + 0.12, YF, YF + 0.12, 2.5, 2.8, 'cordon', back='y0')))
        for x0, x1 in ((-TX - 0.12, -DG[1] - 0.35), (-DG[0] + 0.35, DG[0] - 0.35), (DG[1] + 0.35, TX + 0.12)):      # le cordon s'interrompt aux 2 portes du sol
            Dc.append(('cordon', open_box(bm, x0, x1, YB - 0.12, YB, 2.5, 2.8, 'cordon', back='y1')))
        return Dc
    return body, decor
def bout(s):
    def b(tmp, ADD, CUT):
        x0, x1 = (E, L) if s > 0 else (-L, -E)
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1)
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01, z_parapet_refs=(15.0, 25.0))
if VAR is None: P2 = piece('piece02', bout(+1)); P3 = piece('piece03', bout(-1))
else: P2 = piece('piece02', bout(+1 if VAR == 'fin_d' else -1))          # un seul bout, nomme piece02 comme sur les tours de fin vanilla
# ---- chaines d'angle : calque P9 sur les 4 angles de la tour, du dessus du cordon (2,8) au dessous des consoles (23,3)
# P9 couchee : u = hauteur (tranches de 10,08 m calees sur celles du bossage P6 : 0 / 10,08 / 20,16), arete a y = 3968 px,
# face gauche (vue de dehors) au-dessus [3848..3968], face droite en dessous [3968..4088] ; 2 variantes (x 8..1016 et 1032..2040)
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.012; WCH = 1.2
from mathutils import Vector
def bande(corner, d_along, n_out, gauche, k_var):
    cx, cy = corner; z = 2.8; i = 0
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
        z = z1; i += 1
for sx in (1, -1):
    for sy, yy in ((1, YF), (-1, YB)):
        # vue de dehors, debout : a l'angle (sx, sy) la face gauche est le flanc si sx*sy > 0, sinon la face avant / arriere
        flanc_gauche = sx * sy > 0; kv = (0 if sx > 0 else 1) + (0 if sy > 0 else 1)
        bande((sx * TX, yy), (0, -sy), (sx, 0), flanc_gauche, kv)          # sur le flanc, s'eloigne de l'angle le long de Y
        bande((sx * TX, yy), (-sx, 0), (0, sy), not flanc_gauche, kv)      # sur la face avant / arriere, le long de X
me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); nch = len(bm.faces); bm.free(); me.materials.append(MA)
oc = bpy.data.objects.new('piece01_chaine', me); bpy.data.collections['piece01'].objects.link(oc); print('chaines : faces', nch)
# ---- 5 Dec (author): wooden leaves at the ground doors, two per door, open at 90 degrees against the reveals (the way in stays free). Rectangular,
# as high as the springing of the arch; vertical planks. Hinged 10 cm behind the outer face, 1.5 m long: they end before the first step.
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; _ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
_ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
Bv = KB.Bois()
for _a, _b, _y, _h in [(min(sg * DG[0], sg * DG[1]), max(sg * DG[0], sg * DG[1]), YB, DG[2]) for sg in (1, -1)]:
    for xa, xb in ((_a + 0.01, _a + 0.08), (_b - 0.08, _b - 0.01)):
        Bv.membre('vantail', [(_y + 0.10, 0.04), (_y + 1.60, 0.04), (_y + 1.60, _h - 0.05), (_y + 0.10, _h - 0.05)], xa, xb, (0, 0, 1), 0)
_ov = K.to_object(Bv.finir(), 'piece01_bois_portes', bpy.data.collections['piece01'], [MB]); print('door leaves', K.cg.stats(_ov.data))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

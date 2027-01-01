# -*- coding: utf-8 -*-
import math
"""Mur droit jerusalem_fort_straight reconstruit selon la doc 21 (LOD 0, etat intact) : piece01 + bouts piece02 / piece03.
Memes cotes que build_enceinte() / build_enceinte_end() de jerusalem_wall_kit.py. Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.
usage : python straight2.py -- <base.blend (materiaux)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
L, E = 10.0, 8.0; OZ, CI, PI_, LIP, WY = 0.1, -9.3, -0.6, -9.0, 15.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
NARROW, HOURDS, PORTE = CF.CFG['narrow'], CF.CFG['hourds'], CF.CFG['porte']; ESC = CF.CFG['esc']; ESC4 = CF.CFG['esc4']
# 27 Dec (author, in game: the 4 m stair of the test piece is climbed): ONE flight along the wall, same cotes as kit_essai_esc.py with esc_w = 4.0.
# Blender X = -x game: foot at X = +10, top of the flight at X = -5, landing X -10 .. -5; lane game z 10.5 .. 14.5, outer guard wall z 14.5 .. 14.8.
E4 = dict(XF=10.0, XT=-5.0, ZL=-14.5, NST=60, RT=0.3, RH=1.0, FOUND=-2.0, ARCS=[(3.6, 6.0, 0.6), (7.0, 10.2, 2.6), (11.2, 14.6, 5.6), (15.8, 19.2, 8.0)], ARW=0.35, AIH=0.25)
ST = dict(xA0=-7.2, xMid=6.5, landing_x1=9.7, xB1=-6.2, xTop0=-9.5, zB1=12.3, zA1=15.3, y_mid=7.5, y_top=15.0, riser=0.25, rail_h=1.0, rail_t=0.3)     # STAIR du generateur (x, z du jeu)
if CF.CFG['porte']: ST.update(zB1=13.3, xMid=3.6)                 # mur a portes : escalier et palier de 4,0 m de passage libre (z 9,3 .. 13,3), regle des 4 m
if CF.CFG['esc']: ST.update(zB1=13.67, zA1=17.67, xMid=5.7, xB1=-5.5)      # audit du 04/12 : paliers de 4,0 m (x 5,7 .. 9,7 et -9,5 .. -5,5) au lieu de 3,2 et 3,3 m, regle des 4 m ; volees a 30 et 34 degres
#      # escaliers cote ville : 4,0 m de passage libre par volee (plus petit escalier vanilla : 4,0 m) au lieu de 3 m
DOORS = (4.9, 7.6); XCT = 6.25   # axe commun des deux portes et des deux tremies (relecture du 04/12 : tremies desaxees de 2,2 m)
#                                # v3 : DEUX portes de 2 m sur le palier (3 passages chacune, comme le vanilla et les tours) ; palier allonge (x 4,2 .. 9,7)
DOOR = dict(xc=8.1, w=2.0, hs=2.0, prof=1.6)       # porte du palier (x du jeu), couloir creuse de 1,6 m dans le mur
ARCHES = CF.CFG['arches']
# open arcades on the city side (cotes of build_piece01 of the first generator): bays of 5.5 m, period 10 m (a module starts and ends with half a pier, so the
# spacing stays regular from module to module), curtain of 3.25 m left behind them (niche back at z game 3.15), springing 8.0 m, equilateral pointed
# arch (crown 12.76 m, under the walkway slab), ring of voussoirs 0.35 m wide, imposts 0.25 m high
AB = [(-7.75, -2.25), (2.25, 7.75)]; ASP, AFOND, ARW, AIH = 8.0, -3.15, 0.35, 0.25
if NARROW: CI = -3.15            # mur etroit : courtine de 3,25 m (face cote ville a z jeu 3,15), rebord de 3,0 a 3,15
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    """parapet d'origine : creneaux de 1 m tous les 4 m (centres 2 + 4k), merlons a chaperon ; archere traversante dans les merlons entiers"""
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
def piece(name, build):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    wall = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, -2.0)]
    body = prism(tmp, 'mur', 'X', wall, -E, E, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
    low = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, -2.0)]
    for s in (False, True):
        prism(ADD, 'bout_bas', 'X', low, E - 0.05, L, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine', mirror_x=s)
        if not NARROW: box(ADD, 'bout_haut', E - 0.05, L, CI, -3.0, 10.95, WY, 'courtine', top='walk', mirror_x=s)
    if NARROW: box(ADD, 'rebord', -E, E, CI, -3.0, WY - 0.05, 15.3, 'parapet')
    elif ESC:                      # le rebord s'interrompt devant le palier haut de l'escalier (x jeu -9,5 .. -6,2)
        box(ADD, 'rebord', -L, -ST['xB1'], CI, LIP, WY - 0.05, 15.2, 'parapet'); box(ADD, 'rebord', -ST['xTop0'], L, CI, LIP, WY - 0.05, 15.2, 'parapet')
    elif ESC4: box(ADD, 'rebord', E4['XT'], L, CI, LIP, WY - 0.05, 15.2, 'parapet')          # the lip stops at the landing (game x 5 .. 10)
    else: box(ADD, 'rebord', -L, L, CI, LIP, WY - 0.05, 15.2, 'parapet')
    if ESC4 == 'pierre':
        e = E4; XF, XT2, ZL, NST2, RT2, RH = e['XF'], e['XT'], e['ZL'], e['NST'], e['RT'], e['RH']
        dx = (XF - XT2) / NST2; dy = WY / NST2; P = [(XF, e['FOUND'])]; R = []
        for i in range(NST2):
            h = (i + 0.5) * dy; P += [(XF - i * dx, h), (XF - (i + 1) * dx, h)]; R += ['courtine', 'walk']
        P += [(XT2, WY), (-L, WY), (-L, e['FOUND'])]; R += ['courtine', 'walk', 'courtine', 'x']
        prism(ADD, 'escalier', 'Y', P, ZL, CI + 0.05, R, cap='courtine')
        rail = [(XF, e['FOUND']), (XF, RH), (XT2, WY + RH), (-L, WY + RH), (-L, e['FOUND'])]
        prism(ADD, 'garde_corps', 'Y', rail, ZL - RT2, ZL, ['courtine', 'dessus', 'dessus', 'courtine', 'x'], cap='courtine')
        box(ADD, 'garde_bout', -L, -L + RT2, ZL, CI, WY - 0.05, WY + RH, 'parapet')
        ch = 0.08; cp = [(XF, RH), (XF, RH + ch), (XT2, WY + RH + ch), (-L - 0.04, WY + RH + ch), (-L - 0.04, WY + RH), (XT2, WY + RH)]
        prism(ADD, 'chaperon', 'Y', cp, ZL - RT2 - 0.04, ZL + 0.06, 'courtine', cap='courtine')
        box(ADD, 'chaperon_bout', -L - 0.04, -L + RT2 + 0.06, ZL, CI, WY + RH, WY + RH + ch, 'parapet')
        YG = ZL - RT2
        for u0, u1, sp in e['ARCS']:
            G.arch_cut(CUT, 'niche', XF - u1, XF - u0, sp, -2.1, YG - 0.2, YG + 0.6, G.arch_points(XF - u1, XF - u0, sp, 12), 'courtine', 'courtine')
    if ARCHES:
        for a_, b_ in AB:
            ap = G.arch_points(a_, b_, ASP, 12)
            G.arch_cut(CUT, 'arcade', a_, b_, ASP, -2.1, CI - 0.2, AFOND, ap, 'courtine', 'courtine')
    if ESC == 'pierre':
        # ---- escalier en pierre a deux volees contre la face cote ville (STAIR du generateur, memes plateformes que le fichier tech) :
        # volee basse (couloir exterieur, z jeu 12,3 .. 15,3) du sol x -7,2 au palier x 6,5 (7,5 m) ; palier jusqu'a x 9,7 sur les deux couloirs ;
        # volee haute (couloir contre le mur, z 9,3 .. 12,3) du palier a x -6,2 (15 m) ; palier haut x -9,5 .. -6,2 de plain-pied avec le chemin de ronde.
        s = ST; nA = int(round(s['y_mid'] / s['riser'])); nB = int(round((s['y_top'] - s['y_mid']) / s['riser'])); rh = s['rail_h']
        dx = (s['xMid'] - s['xA0']) / nA; dy = s['y_mid'] / nA
        P = [(-s['xA0'], -2.0)]; R = []
        for i in range(nA):
            h = (i + 0.5) * dy; P += [(-(s['xA0'] + i * dx), h), (-(s['xA0'] + (i + 1) * dx), h)]; R += ['courtine', 'walk']
        P += [(-s['xMid'], s['y_mid']), (-s['landing_x1'], s['y_mid']), (-s['landing_x1'], -2.0)]; R += ['courtine', 'walk', 'courtine', 'x']
        prism(ADD, 'volee_basse', 'Y', P, -s['zA1'], -s['zB1'] + 0.02, R, cap='courtine')
        dxb = (s['xMid'] - s['xB1']) / nB; dyb = (s['y_top'] - s['y_mid']) / nB
        P = [(-s['xTop0'], -2.0), (-s['xTop0'], s['y_top']), (-s['xB1'], s['y_top'])]; R = ['courtine', 'walk']
        for i in range(nB):
            h = s['y_top'] - (i + 0.5) * dyb; P += [(-(s['xB1'] + i * dxb), h), (-(s['xB1'] + (i + 1) * dxb), h)]; R += ['courtine', 'walk']
        P += [(-s['xMid'], s['y_mid']), (-s['landing_x1'], s['y_mid']), (-s['landing_x1'], -2.0)]; R += ['courtine', 'walk', 'courtine', 'x']
        prism(ADD, 'volee_haute', 'Y', P, -s['zB1'], CI + 0.1, R, cap='courtine')
        # garde-corps maconnes : cote ville de la volee basse et du palier, bout du palier, cote vide de la volee haute et du palier haut
        rail = [(-s['xA0'], -2.0), (-s['xA0'], rh), (-s['xMid'], s['y_mid'] + rh), (-s['landing_x1'] - 0.25, s['y_mid'] + rh), (-s['landing_x1'] - 0.25, -2.0)]
        prism(ADD, 'garde_corps', 'Y', rail, -s['zA1'] - s['rail_t'], -s['zA1'] + 0.02, 'courtine', cap='courtine')
        box(ADD, 'mur_palier', -s['landing_x1'] - 0.25, -s['landing_x1'] + 0.02, -s['zA1'], CI + 0.1, -2.0, s['y_mid'] + rh, 'courtine')
        rb = [(-s['xTop0'], s['y_top'] - 0.5), (-s['xTop0'], s['y_top'] + rh), (-s['xB1'], s['y_top'] + rh), (-s['xMid'], s['y_mid'] + rh), (-s['xMid'], s['y_mid'] - 0.5), (-s['xB1'], s['y_top'] - 0.5)]
        prism(ADD, 'garde_corps_haut', 'Y', rb, -s['zB1'], -s['zB1'] + 0.37, 'courtine', cap='courtine')       # passage libre de la volee haute : z 9,3 .. 13,3
        box(ADD, 'bout_palier_haut', -s['xTop0'] - 0.25, -s['xTop0'], -s['zB1'], CI + 0.02, s['y_top'] - 0.05, s['y_top'] + rh, 'parapet')
    merlons(ADD, CUT, -E, E)
    if PORTE:
        # ---- escalier en pierre contre la face cote ville : une volee de x jeu -7,2 (sol) a 6,5 (palier a 7,5 m), palier jusqu'a 9,7.
        # Blender : X = -x. Le dessus de chaque marche passe par la pente de la plateforme inclinee du fichier tech (milieu de marche).
        n = int(round(ST['y_mid'] / ST['riser'])); dx = (ST['xMid'] - ST['xA0']) / n; dy = ST['y_mid'] / n
        P = [(-ST['xA0'], -2.0)]; R = []
        for i in range(n):
            h = (i + 0.5) * dy; P += [(-(ST['xA0'] + i * dx), h), (-(ST['xA0'] + (i + 1) * dx), h)]; R += ['courtine', 'walk']
        P += [(-ST['xMid'], ST['y_mid']), (-ST['landing_x1'], ST['y_mid']), (-ST['landing_x1'], -2.0)]; R += ['courtine', 'walk', 'courtine', 'x']
        prism(ADD, 'escalier', 'Y', P, -ST['zB1'], CI + 0.1, R, cap='courtine')
        rh = ST['rail_h']; rail = [(-ST['xA0'], -2.0), (-ST['xA0'], rh), (-ST['xMid'], ST['y_mid'] + rh), (-ST['landing_x1'] - 0.25, ST['y_mid'] + rh), (-ST['landing_x1'] - 0.25, -2.0)]
        prism(ADD, 'garde_corps', 'Y', rail, -ST['zB1'] - ST['rail_t'], -ST['zB1'] + 0.02, 'courtine', cap='courtine')
        box(ADD, 'mur_palier', -ST['landing_x1'] - 0.25, -ST['landing_x1'] + 0.02, -ST['zB1'], CI + 0.1, -2.0, ST['y_mid'] + rh, 'courtine')
        # 05/12 (decision de l'auteur, finitions proposees par la direction artistique) : chaperon sur le garde-corps, 8 cm d'epaisseur, 4 cm de debord
        ch = 0.08; cp = [(-ST['xA0'], rh), (-ST['xA0'], rh + ch), (-ST['xMid'], ST['y_mid'] + rh + ch), (-ST['landing_x1'] - 0.29, ST['y_mid'] + rh + ch), (-ST['landing_x1'] - 0.29, ST['y_mid'] + rh), (-ST['xMid'], ST['y_mid'] + rh)]
        prism(ADD, 'chaperon', 'Y', cp, -ST['zB1'] - ST['rail_t'] - 0.04, -ST['zB1'] + 0.06, 'parapet', cap='parapet')
        box(ADD, 'chaperon_palier', -ST['landing_x1'] - 0.29, -ST['landing_x1'] + 0.06, -ST['zB1'], CI + 0.1, ST['y_mid'] + rh, ST['y_mid'] + rh + ch, 'parapet')
        # ---- porte du palier : baie en arc brise et couloir creuse dans le mur, fond noirci (les unites y entrent puis sont teleportees)
        y0 = ST['y_mid']
        for xcd in DOORS:
          a, b = -xcd - DOOR['w'] / 2, -xcd + DOOR['w'] / 2
          ap = G.drop_arch(a, b, y0 + DOOR['hs'], 12, 0.6)          # meme arc que les portes des tours (l'arc en tiers-point a 4 segments par cote etait facette)
          # v3 : plus de couloir a fond noirci (on voyait ou il s'arrete). Meme dessin que les portes des tours : mur de 1,0 m, palier de 1 m,
          # puis une volee droite qui monte dans le massif, plafond rampant ; le haut de la volee se perd dans le noir.
          YD = CI + 1.0
          dc = G.arch_cut(CUT, 'couloir', a, b, y0 + DOOR['hs'], y0, CI - 0.3, YD, ap, 'courtine', 'x')
          for p in dc.data.polygons:
              if abs(p.normal.z) > 0.9 and p.center.z < y0 + 0.5: p.material_index = G.RI['walk']
          Pv = [(YD - 0.05, y0), (YD + 1.0, y0)]; Rv = ['walk']
          for k in range(10):
              yy = YD + 1.0 + 0.3 * k; Pv += [(yy, y0 + 0.2 * (k + 1)), (yy + 0.3, y0 + 0.2 * (k + 1))]; Rv += ['courtine', 'walk' if k < 6 else 'noir']
          Pv += [(YD + 4.0, y0 + 5.2), (YD - 0.05, y0 + 4.0)]; Rv += ['noir', 'noir', 'noir']
          prism(CUT, 'volee_porte', 'X', Pv, a, b, Rv, cap='courtine')
        # ---- sorties sur le chemin de ronde : 2 tremies d'escalier en pierre comme eastern_fort_straight_with_doors_a.
        # Disposition du vanilla : volees PARALLELES au bord du rempart, DOS A DOS (elles descendent l'une vers l'autre), entree a
        # l'extremite exterieure de chacune. Les marches continuent SOUS le sol du chemin de ronde (pont de dalle de 1,1 m entre les
        # deux ouvertures, 0,35 m d'epaisseur) : on entrevoit l'escalier qui s'enfonce, le noir n'est qu'au fond sous la dalle.
        LIPG = 9.02; XC, Y0, Y1 = XCT, -8.55, -7.25                    # axe de symetrie (x jeu), volee de 1,3 m (z jeu 7,25 .. 8,55) : avec les margelles le trou va de z 7,0 a 8,8 -> 4,0 m de chemin de ronde libre meme a l'etat endommage (z 3 .. 7)
        def profil(sg):                                    # (X Blender, Z) ; sg = +1 : volee qui descend vers les x jeu croissants
            gx = lambda x: -(XC + sg * (x - XC))           # x jeu de la volee A -> X Blender (B = miroir autour de XC)
            o = XC - 4.75; P = [(1.9, 15.4), (1.9, 14.8)]; R = ['courtine']
            for k in range(9):
                x = 1.9 + 0.3 * (k + 1); P += [(x, 14.8 - 0.2 * k), (x, 14.8 - 0.2 * (k + 1))]; R += ['walk' if x <= 4.25 else 'noir', 'courtine']
            P += [(XC + 0.01, 13.0), (XC + 0.01, 14.65), (4.2, 14.65), (4.2, 15.4)]; R += ['noir', 'noir', 'dessus', 'courtine', 'x']
            return [(gx(x + o), z) for x, z in P], R
        for sg in (1, -1):
            P, R = profil(sg); prism(CUT, 'tremie', 'Y', P, Y0, Y1, R, cap='courtine')
            o = XC - 4.75; gx = lambda x: -(XC + sg * (x + o - XC)); xa, xb = sorted((gx(1.9), gx(4.2)))
            for ya, yb in ((-LIPG, Y0), (Y1, Y1 + 0.25)): box(ADD, 'margelle', xa, xb, ya, yb, WY - 0.05, 15.2, 'parapet')        # margelles des deux longs cotes
            xe = gx(4.2); xf = gx(4.45); box(ADD, 'margelle', min(xe, xf), max(xe, xf), -LIPG, Y1 + 0.25, WY - 0.05, 15.2, 'parapet')  # margelle du fond, sur le pont
    def decor(bm):
        if PORTE:
            y0 = ST['y_mid']; fw = 0.3; DP = []
            for xcd in DOORS:
                a, b = -xcd - DOOR['w'] / 2, -xcd + DOOR['w'] / 2
                inn = [(a, y0)] + G.drop_arch(a, b, y0 + DOOR['hs'], 12, 0.6) + [(b, y0)]; out = [(a - fw, y0)] + G.drop_arch(a - fw, b + fw, y0 + DOOR['hs'], 12, 0.6) + [(b + fw, y0)]
                DP.append(('archivolte_porte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), CI, CI - 0.15)))
            zi = y0 + DOOR['hs']; xs = [ST['xMid']] + [v for xcd in DOORS for v in (xcd - DOOR['w'] / 2 - fw, xcd + DOOR['w'] / 2 + fw)] + [ST['landing_x1']]
            for x0, x1 in zip(xs[0::2], xs[1::2]):
                if x1 - x0 > 0.05: DP.append(('cordon', open_box(bm, -x1, -x0, CI - 0.1, CI, zi - 0.12, zi + 0.12, 'cordon', back='y1', ends=False)))      # imposte reliant les deux arcs
            # 05/12 : arc de decharge surbaisse au-dessus des deux portes (portee 5,0 m, fleche 0,8 m, claveaux de 0,3 m, saillie 5 cm)
            xa_, xb_ = min(DOORS) - DOOR['w'] / 2 - 0.15, max(DOORS) + DOOR['w'] / 2 + 0.15; S_ = xb_ - xa_; f_ = 0.8; R_ = (S_ * S_ / 4 + f_ * f_) / (2 * f_); ys_ = y0 + DOOR['hs'] + 1.2
            xc_ = -(xa_ + xb_) / 2; yc_ = ys_ + f_ - R_; a0_ = math.asin((S_ / 2) / R_)
            arc = lambda r: [(xc_ + r * math.sin(-a0_ + 2 * a0_ * i / 14.0), yc_ + r * math.cos(-a0_ + 2 * a0_ * i / 14.0)) for i in range(15)]
            DP.append(('arc_decharge', K.anneau(bm, arc(R_), arc(R_ + 0.3), lambda p, d: (p[0], d, p[1]), CI, CI - 0.05)))
            # 05/12 : corniche cote ville sous le rebord du chemin de ronde, meme profil que la corniche exterieure
            DP.append(('corniche_ville', open_box(bm, -L, L, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False)))
        elif ARCHES:
            DP = [('corniche_ville', open_box(bm, -L, L, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False))]
            for a_, b_ in AB:
                ap = G.arch_points(a_, b_, ASP, 12); op = G.arch_points(a_ - ARW, b_ + ARW, ASP, 12)
                DP.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), CI, CI - 0.06)))
                for ia, ib in ((a_ - 0.6, a_), (b_, b_ + 0.6)): DP.append(('imposte', open_box(bm, ia, ib, CI - 0.08, CI, ASP - AIH, ASP, 'cordon', back='y1')))
        elif ESC4 == 'pierre':
            DP = []; YG = E4['ZL'] - E4['RT']
            for u0, u1, sp in E4['ARCS']:
                a_, b_ = E4['XF'] - u1, E4['XF'] - u0; ap = G.arch_points(a_, b_, sp, 12); op = G.arch_points(a_ - E4['ARW'], b_ + E4['ARW'], sp, 12)
                DP.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), YG, YG - 0.06)))
                for ia, ib in ((a_ - 0.6, a_), (b_, b_ + 0.6)): DP.append(('imposte', open_box(bm, ia, ib, YG - 0.08, YG, sp - E4['AIH'], sp, 'cordon', back='y1')))
        else: DP = []
        return DP + decor0(bm)
    def decor0(bm):
        if HOURDS: return []          # sous les hourds : ni cordon, ni corniche, ni gargouilles (comme le generateur)
        D = [('cordon', open_box(bm, -L, L, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)),
             ('corniche', open_box(bm, -L, L, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False))]
        for gx in (-4.0, 4.0): D.append(('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0')))
        return D
    return body, decor
def bout(s):
    def b(tmp, ADD, CUT):
        x0, x1 = (E, L) if s > 0 else (-L, -E)
        body = box(tmp, 'bout', x0, x1, CI if NARROW else -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        if NARROW: box(ADD, 'rebord', x0, x1, CI, -3.0, WY - 0.05, 15.3, 'parapet')
        merlons(ADD, CUT, x0, x1)
        def decor(bm): return []
        return body, decor
    return b
P1 = piece('piece01', b01); P2 = piece('piece02', bout(+1)); P3 = piece('piece03', bout(-1))     # piece02 = x jeu -10..-8 = X Blender +8..+10
if ESC4 and (CF.CFG['toit'] or ESC4 == 'bois'):
    import kit2_bois as KB
    MB = MC.copy(); MB.name = 'bois'; ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
    ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); ti.image.pack()
    # walkway shelter as before, plus a canopy over the landing (answer of the author, 27 Dec): no city-row post in front of the landing, the rafters run on to posts on the guard wall
    bmb, rep, cot = KB.abri(palier=(-L, E4['XT'], 14.65, WY + E4['RH'] + 0.08)) if CF.CFG['toit'] else KB.escalier4(E4, CI, WY)
    ob = K.to_object(bmb, 'piece01_bois', bpy.data.collections['piece01'], [MB]); print('bois', rep, cot, K.cg.stats(ob.data))
elif CF.CFG['toit'] or HOURDS or ESC == 'bois':
    import kit2_bois as KB
    MB = MC.copy(); MB.name = 'bois'; ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
    ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); ti.image.pack()
    # trappes : une par sortie des 6 passages logiques du fichier tech (x jeu 2,25 .. 7,25 tous les metres, z jeu 7,0)
    bmb, rep, cot = KB.abri() if CF.CFG['toit'] else KB.hourds() if HOURDS else KB.escalier(ST, CI)
    ob = K.to_object(bmb, 'piece01_bois', bpy.data.collections['piece01'], [MB]); print('bois', rep, cot, K.cg.stats(ob.data))
if PORTE:
    # 05/12 (decision de l'auteur) : vantaux aux deux portes du palier. Deux vantaux rectangulaires de 1,0 m par porte, OUVERTS a 90 degres contre les
    # tableaux (le passage reste libre, on voit toujours la volee qui monte) ; hauteur = naissance de l'arc (un vantail cintre ne peut pas
    # s'ouvrir contre un couloir voute). Bois : planches verticales.
    import kit2_bois as KB
    if 'MB' not in globals():
        MB = MC.copy(); MB.name = 'bois'; ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
        ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); ti.image.pack()
    Bv = KB.Bois(); y0v = ST['y_mid']
    for xcd in DOORS:
        a, b = -xcd - DOOR['w'] / 2, -xcd + DOOR['w'] / 2
        for xa, xb in ((a + 0.01, a + 0.08), (b - 0.08, b - 0.01)):
            Bv.membre('vantail', [(CI + 0.12, y0v + 0.03), (CI + 1.10, y0v + 0.03), (CI + 1.10, y0v + DOOR['hs'] - 0.03), (CI + 0.12, y0v + DOOR['hs'] - 0.03)], xa, xb, (0, 0, 1), 0)
    ov = K.to_object(Bv.finir(), 'piece01_vantaux_portes', bpy.data.collections['piece01'], [MB]); print('vantaux des portes', K.cg.stats(ov.data))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

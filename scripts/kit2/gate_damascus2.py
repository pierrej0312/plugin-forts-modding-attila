# -*- coding: utf-8 -*-
"""Porte de Damas jerusalem_fort_gate_damascus reconstruite selon la doc 21 (LOD 0, un seul etat : les portes ne se detruisent pas).
Cotes de build_damascus() / DM de jerusalem_wall_kit.py : module de 60 m, tours x +-(10..28) avancees jusqu'a z -15, flanc oblique
de (15, -15) a (10, -2,5), sommet a 22,5 m ; bloc central x +-10, face a z -2,5, sommet a 19,5 m ; grand arc en renfoncement
(x +-6,2, naissance 8,5 m) ; passage de 9 x 8,5 m.
v2 (decision de l'auteur, 04/12) : les deux tours suivent la logique de toutes les tours du mod :
  - elles DEPASSENT A L'ARRIERE (z 13,8, comme la tour courante) et le chemin de ronde les TRAVERSE par un tunnel (z 2..7) ;
  - 2 portes en contrebas sur leur face cote ville, 2 sorties encadrees dans le tunnel, cage d'escalier en quart de tour (plus d'impasse).
Pieces : piece01 (pierre + chemin), piece02 (vantaux de la tour-porte), piece03 (bout x jeu positif), piece04 (bout x jeu negatif).
Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.      usage : python gate_damascus2.py -- <base.blend> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K
from gh2_build import prism, box, open_box, drop_arch, pyramid, RI
from mathutils import Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
KEY = 'jerusalem_fort_gate_damascus'; COLL = KEY + '_reconstruction'
H, E = 28.0, 28.0;      # 18 Dec (author, doc 32): the gate stops at the faces of its towers (was H = 30: 2 m of wall at each end); the end tiles piece03/04 are now the last 2 m of the tunnel floor (26..28), without merlons
OZ, CI, PI_, LIP, WY = 0.1, -9.3, -0.6, -9.0, 15.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
CX, TW, YFT, FX, YFC, YBT = 10.0, 28.0, 15.0, 15.0, 2.5, -13.8      # tours : X 10..28, face avant Y 15, angle du flanc X 15, face du bloc central Y 2,5, arriere Y -13,8
TOPT, TOPC, DECK, BK = 22.5, 19.5, 0.8, -0.6                         # sommets des tours et du bloc central, epaisseur du bandeau, arriere du bloc central (z jeu 0,6)
PX, PH, AXR, YR = 4.5, 8.5, 6.2, 1.9                                  # passage ; grand arc en renfoncement (demi-largeur 6,2), fond du renfoncement (z jeu -1,9)
JX, JY, JTOP = 5.6, -9.3, 14.6          # 6 Dec (author): the projecting city-side portal is removed ("l'espece d'arcade a l'arriere"); the passage opens flush in the rear wall (JY = CI)
XC = 19.0; PZ0, PZ1, SPRING, SEG = 2.0, 7.0, 18.0, 12                 # axe des tours ; tunnel z jeu 2..7
GEM = (XC - 2.55, XC + 2.55); GW, GS, GSP = 1.5, 8.6, 10.9; GL, GLW, GLS = 0.72, 1.0, 10.4      # walled-up twin windows (baies geminees emmurees, author 6 Dec), one above each ground door: axes; half-width, sill, springing of the relieving arch; lights: offset, width, springing
DG = (1.0, 4.1, 2.4, 1.0); DH = (1.4, 4.2, 16.0); CG, CP = 5.45, 1.9  # portes en contrebas, sorties, cage : memes cotes que la tour courante
ABLAQ = os.environ.get('ABLAQ', 'cordon')
TRX = 2.3          # half-width of the turret over the gate: covers whole merlons (5 Dec, it cut three of them and shared their front plane)
GX, GN, GT = 7.4, 21, 0.3                                              # firing steps (5 Dec): half-width, number of risers, tread; 2.6 m landings left free in front of the tunnel mouths
MED = ((6.0, 8.4), (13.4, 8.4)); MEDR = 0.5                            # octagonal medallions (old model: radius 0.5, 0.15 deep, at y 6.0 and 11.5, |x| 8.1; moved onto the slit axis, between the slits)
MY0, MY1, MPR = 16.4, 18.6, 1.6                                       # breteches d'angle
REG = ((9.6, 11.2), (15.6, 17.2)); AXT, AYS, AXC = 21.5, 8.5, 8.4      # archeres : 2 registres (bas, haut) ; axe de la face avant des tours, du cote exterieur, du bloc central
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(COLL); sc.collection.children.link(ROOT)
def bxs(col, name, s, xa, xb, y0, y1, z0, z1, role, **kw):
    a, b = sorted((s * xa, s * xb)); return box(col, name, a, b, y0, y1, z0, z1, role, **kw)
def flanc(s):
    """repere du flanc oblique de la tour du cote s : origine a l'angle (15, 15), u le long du flanc vers le bloc central, n vers l'INTERIEUR du massif"""
    C = Vector((s * FX, YFT)); D = Vector((s * CX, YFC)); u = (D - C).normalized(); n = Vector((-u.y, u.x)) * s
    return C, u, n, (D - C).length
def place(o, C, u, n):
    """deplace un volume construit dans un repere local (X = le long de u, Y = le long de n) et remet ses normales vers l'exterieur"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: p = C + u * v.co.x + n * v.co.y; v.co = (p.x, p.y, v.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)      # recalc peut retourner tout le volume : on impose le volume positif
    bm.to_mesh(o.data); bm.free(); return o
def offset_poly(pts, dists):
    """polygone convexe ; dists[i] = decalage vers l'exterieur du cote pts[i] -> pts[i + 1]"""
    n = len(pts); c = Vector((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)); L = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n]); u = (b - a).normalized(); nn = Vector((u.y, -u.x))
        if nn.dot((a + b) / 2 - c) < 0: nn = -nn
        L.append((a + nn * dists[i], u))
    out = []
    for i in range(n):
        (p0, u0), (p1, u1) = L[i - 1], L[i]; den = u0.x * u1.y - u0.y * u1.x; t = ((p1.x - p0.x) * u1.y - (p1.y - p0.y) * u1.x) / den; q = p0 + u0 * t; out.append((q.x, q.y))
    return out
def tour_poly(s): return [(s * TW, YBT), (s * TW, YFT), (s * FX, YFT), (s * CX, YFC), (s * CX, YBT)]
def ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))); return P if a > 0 else P[::-1]
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    top = MTOP; box(col, 'merlon', x0 + (0.5 if x0 < 0 else 0.0), x1 - (0.5 if x0 > 0 else 0.0), PI_, OZ, SILL - 0.05, top - CAPH + 0.01, 'parapet')
    box(col, 'chaperon', x0 + (0.5 if x0 < 0 else 0.0), x1 - (0.5 if x0 > 0 else 0.0), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
OTT = []
def ottoman(col, C, u, n, L, z0, th=0.6, step=1.7):
    """merlons ottomans (corps + pointe dans le meme profil) le long d'un bord : C origine, u le long du bord, n vers l'interieur.
    Ils sont poses APRES les booleens, en pieces separees sans face de dessous (comme les decors) : 111 merlons ajoutes a l'union
    faisaient echouer le booleen exact ailleurs dans le modele (faces en double aux portes et aux cages, 173 aretes non fermees)."""
    OTT.append((Vector(C), Vector(u), Vector(n), L, z0, th, step))
def ottoman_faces(bm):
    out = []
    for C, u, n, L, z0, th, step in OTT:
        k = max(1, int(L / step)); off = (L - k * step) / 2
        for i in range(k):
            c = off + (i + 0.5) * step
            pr = [(c - 0.5, z0), (c + 0.5, z0), (c + 0.5, z0 + 1.2), (c + 0.3, z0 + 1.2), (c, z0 + 1.85), (c - 0.3, z0 + 1.2), (c - 0.5, z0 + 1.2)]
            W = lambda a, d, z: (C.x + u.x * a + n.x * d, C.y + u.y * a + n.y * d, z)
            A = [bm.verts.new(W(a, 0.0, z)) for a, z in pr]; B = [bm.verts.new(W(a, th, z)) for a, z in pr]; fs = []
            for q in range(1, 7): fs.append(bm.faces.new((A[q], A[(q + 1) % 7], B[(q + 1) % 7], B[q])))
            fs += [bm.faces.new(A), bm.faces.new(B[::-1])]
            for f in fs: f.material_index = RI['parapet']
            out.append(('merlon_ottoman', fs))
    return out
def piece(name, build, **kw):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    if not ADD.objects: box(ADD, 'rien', 500, 500.01, 500, 500.01, -1.99, -1.98, 'x')
    if os.environ.get('DEBUG'):
        for o in list(ADD.objects) + list(CUT.objects) + [body]:
            t = bmesh.new(); t.from_mesh(o.data); nm = sum(1 for e in t.edges if len(e.link_faces) != 2); vol = t.calc_volume(signed=True)
            if nm or vol <= 1e-6: print('OPERANDE', o.name, 'aretes non fermees', nm, 'volume', round(vol, 3))
            t.free()
    if os.environ.get('DEBUG'):
        from collections import Counter as _C; print('OPERANDES', _C(o.name.split('.')[0] for o in ADD.objects).most_common(), _C(o.name.split('.')[0] for o in CUT.objects).most_common())
    me = G.boolean(body, ADD, CUT)
    if os.environ.get('DEBUG'):
        t = bmesh.new(); t.from_mesh(me); bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-4); from collections import Counter
        cc = Counter((round((e.verts[0].co.x + e.verts[1].co.x) / 2), round((e.verts[0].co.y + e.verts[1].co.y) / 2), round((e.verts[0].co.z + e.verts[1].co.z) / 2)) for e in t.edges if len(e.link_faces) != 2)
        print('NON MANIFOLD', sum(cc.values()), cc.most_common(12))
        for f in t.faces:
            c = f.calc_center_median()
            if 19.5 < c.x < 23.6 and -13.9 < c.y < -12.0 and -0.1 < c.z < 0.6: print('  F', [round(q, 3) for q in c], 'n', [round(q, 2) for q in f.normal], 'aire', round(f.calc_area(), 3), 'mat', G.ROLES[f.material_index], [len(e.link_faces) for e in f.edges])
        t.free()
    bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data)); sys.stdout.flush()
    return o1, o2
DA = drop_arch(-AXR, AXR, PH, SEG, 0.6); V = drop_arch(-PX, PX, PH, SEG, 0.6); VA = drop_arch(PZ0, PZ1, SPRING, SEG, 0.6)
def b01(tmp, ADD, CUT):
    # massif central sous le chemin de ronde (du devant du bloc au cote ville), bloc central au-dessus, portail cote ville
    body = box(tmp, 'massif', -CX - 0.05, CX + 0.05, CI, YFC, -2.0, WY, 'courtine', top='walk')
    for p in body.data.polygons:                                           # facade du bloc central en pierre de taille (P6), d'un seul tenant de 0 a 19,5 m
        if p.normal.y > 0.9: p.material_index = RI['bossage']
    box(ADD, 'bloc_haut', -CX - 0.05, CX + 0.05, BK, YFC, WY - 0.05, TOPC, 'bossage', top='dessus')      # 'courtine' (P7, tranches de 15,2 m) etirait la texture au-dessus de 15,2 m
    box(ADD, 'bandeau_c', -CX, CX, BK, YFC + 0.2, TOPC, TOPC + DECK, 'corniche', top='dessus')
    prism(ADD, 'talus_bloc', 'X', [(YFC - 0.1, -2.0), (YFC + 0.5, -2.0), (YFC + 0.5, 0.0), (YFC, 2.0), (YFC - 0.1, 2.0)], AXR, CX, ['x', 'fond', 'fond', 'x', 'x'], cap='fond')
    prism(ADD, 'talus_bloc', 'X', [(YFC - 0.1, -2.0), (YFC + 0.5, -2.0), (YFC + 0.5, 0.0), (YFC, 2.0), (YFC - 0.1, 2.0)], AXR, CX, ['x', 'fond', 'fond', 'x', 'x'], cap='fond', mirror_x=True)
    # 6 Dec (author): the firing steps are removed (they stood in front of the tunnel mouths and there is no room for them). The top of the central
    # block is not reachable: flat court at walkway level between the two tunnels. Tried and refused the same day: a staircase inside the towers
    # (gate_damascus2_v_essai_escalier_tours.py), roofed (2 m door, too small) or open to the sky (ugly).
    box(ADD, 'rebord', -CX - 0.05, CX + 0.05, CI, LIP, WY - 0.05, 15.2, 'parapet')
    ottoman(ADD, Vector((-CX + 0.3, YFC + 0.2)), Vector((1, 0)), Vector((0, -1)), 2 * CX - 0.6, TOPC + DECK)
    box(ADD, 'tourelle', -TRX, TRX, YFC - 3.0, YFC + 0.26, TOPC + DECK - 0.05, TOPC + DECK + 2.4, 'bossage', top='dessus')        # tourelle au-dessus de la porte
    ottoman(ADD, Vector((-TRX + 0.1, YFC + 0.26)), Vector((1, 0)), Vector((0, -1)), 2 * TRX - 0.2, TOPC + DECK + 2.4, th=0.5, step=1.15)
    # breteche du bloc central (meme dessin que les tours) et deux echauguettes octogonales
    w, z0, z1, proj = 2.0, MY0, MY1, 0.9; yo = YFC + proj
    box(ADD, 'breteche', -w / 2, w / 2, YFC - 0.1, yo, z0, z1, 'bossage')
    prism(ADD, 'toit_breteche', 'X', [(yo + 0.12, z1 - 0.02), (yo + 0.12, z1 + 0.2), (YFC - 0.1, z1 + 0.7), (YFC - 0.1, z1 - 0.02)], -w / 2 - 0.12, w / 2 + 0.12, ['corniche', 'dessus', 'x', 'dessus'], cap='corniche')
    for xk in (-0.8, 0.8): prism(ADD, 'console_b', 'X', [(YFC - 0.05, z0 - 1.0), (yo - 0.05, z0 - 0.18), (yo - 0.05, z0 + 0.02), (YFC - 0.05, z0 + 0.02)], xk - 0.16, xk + 0.16, 'corniche')
    box(CUT, 'meurtriere_b', -0.07, 0.07, yo - 0.35, yo + 0.1, z0 + 0.5, z1 - 0.4, 'noir')
    octo = lambda xc, yc, r: [(xc + r * math.cos(math.pi / 8 + k * math.pi / 4), yc + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    for s in (1, -1):
        xc = s * 4.6
        for r, za in ((0.35, 15.0), (0.56, 15.6)): prism(ADD, 'cul_de_lampe', 'Z', octo(xc, YFC + r - 0.1, r), za, za + 0.62, 'corniche', cap='dessus')
        prism(ADD, 'echauguette', 'Z', octo(xc, YFC + 0.65, 0.75), 16.2, 18.9, 'bossage', cap='dessus')
        prism(ADD, 'larmier_e', 'Z', octo(xc, YFC + 0.65, 0.87), 18.9, 19.1, 'corniche', cap='dessus')
        pyramid(ADD, 'toit_e', xc - 0.6, xc + 0.6, YFC + 0.05, YFC + 1.25, 19.08, 20.0, 'corniche')
        box(CUT, 'meurtriere_e', xc - 0.06, xc + 0.06, YFC + 1.05, YFC + 1.5, 16.8, 18.3, 'noir')
        for zc, xm in MED: prism(CUT, 'medaillon', 'Y', [(s * xm + MEDR * math.cos(math.radians(22.5 + 45 * k)), zc + MEDR * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], YFC - 0.15, YFC + 0.1, ['courtine'] * 8, cap='courtine')
        for z0, z1 in REG: bxs(CUT, 'meurtriere', s, AXC - 0.07, AXC + 0.07, YFC - 0.35, YFC + 0.1, z0, z1, 'noir')      # paire superposee entre l'arc et la tour
    # ---- les deux tours : contour a pan coupe, socle taluse, bandeau, merlons, breteche d'angle, bouts de mur
    low = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, -2.0)]
    for s in (1, -1):
        T = tour_poly(s); C, u, n, LF = flanc(s)
        prism(ADD, 'tour', 'Z', ccw(T), -2.0, TOPT, 'bossage', cap='dessus')
        Sb = offset_poly(T, [0.6] * 5); bm = bmesh.new(); R = [ccw(Sb), ccw(Sb), ccw(T)]; Z = (-2.0, 0.0, 2.5)
        Vv = [[bm.verts.new((x, y, z)) for x, y in r] for r, z in zip(R, Z)]
        for k in range(2):
            for i in range(5): bm.faces.new((Vv[k][i], Vv[k][(i + 1) % 5], Vv[k + 1][(i + 1) % 5], Vv[k + 1][i])).material_index = RI['fond']
        bm.faces.new(Vv[0][::-1]).material_index = RI['x']; bm.faces.new(Vv[2]).material_index = RI['x']; G.new_obj('socle', bm, ADD)
        Dk = offset_poly(T, [0.25, 0.25, 0.25, 0.0, 0.0]); prism(ADD, 'bandeau_t', 'Z', ccw(Dk), TOPT, TOPT + DECK, 'corniche', cap='dessus')
        cen = Vector((sum(p[0] for p in Dk) / 5, sum(p[1] for p in Dk) / 5))
        for i in range(5):                                                   # merlons ottomans sur tout le tour du sommet
            P, Q = Vector(Dk[i]), Vector(Dk[(i + 1) % 5]); uu = (Q - P).normalized(); nn = Vector((uu.y, -uu.x))
            if nn.dot(cen - (P + Q) / 2) < 0: nn = -nn
            ottoman(ADD, P + uu * 0.75, uu, nn, (Q - P).length - 1.5, TOPT + DECK)      # 0,75 m de retrait aux angles : les merlons de deux bords ne se croisent pas
        # breteche d'angle : 3,3 m sur la face avant et 4,2 m sur le flanc, saillie 1,6 m
        A = Vector((s * (FX + 3.3), YFT)); Bp = C + u * 4.2; nf = -n
        Mo = offset_poly([(A.x, A.y), (C.x, C.y), (Bp.x, Bp.y), (C.x + (Bp.x - C.x) * 0.5 + s * 1.5, C.y - 2.0)], [MPR, MPR, 0.0, 0.0])
        Mq = [(A.x, A.y - 0.1), (A.x, Mo[0][1]), Mo[1], (Bp.x + nf.x * MPR, Bp.y + nf.y * MPR), (Bp.x - nf.x * 0.1, Bp.y - nf.y * 0.1), (C.x + s * 0.3, C.y - 0.4)]
        prism(ADD, 'breteche_angle', 'Z', ccw(Mq), MY0, MY1, 'bossage', cap='dessus')
        prism(ADD, 'toit_angle', 'Z', ccw(offset_poly(Mq, [0.0, 0.12, 0.12, 0.0, 0.0, 0.0])), MY1, MY1 + 0.25, 'corniche', cap='dessus')
        for xk in (0.5, 1.9):                                                # consoles : face avant, puis flanc (repere local)
            xx = s * (FX + xk + 0.9); prism(ADD, 'console_a', 'X', [(YFT - 0.05, MY0 - 1.1), (YFT + MPR - 0.05, MY0 - 0.18), (YFT + MPR - 0.05, MY0 + 0.02), (YFT - 0.05, MY0 + 0.02)], xx - 0.16, xx + 0.16, 'corniche')
            place(prism(ADD, 'console_a', 'X', [(0.05, MY0 - 1.1), (-MPR + 0.05, MY0 - 0.18), (-MPR + 0.05, MY0 + 0.02), (0.05, MY0 + 0.02)], xk + 0.8 - 0.16, xk + 0.8 + 0.16, 'corniche'), C, u, n)
        bxs(CUT, 'meurtriere_a', s, FX + 1.6, FX + 1.74, YFT + MPR - 0.35, YFT + MPR + 0.1, MY0 + 0.5, MY1 - 0.4, 'noir')
        place(box(CUT, 'meurtriere_a', 2.2, 2.34, -MPR - 0.1, -MPR + 0.35, MY0 + 0.5, MY1 - 0.4, 'noir'), C, u, n)
        # archeres (v2, d'apres la photo de reference) : DEUX REGISTRES (REG) communs a toutes les faces, une paire superposee au MILIEU de chaque
        # face visible : face avant, flanc oblique, cote exterieur devant le mur ; symetrie par rapport a l'axe de la porte ; cote ville inchange
        for z0, z1 in REG:
            bxs(CUT, 'meurtriere', s, AXT - 0.07, AXT + 0.07, YFT - 0.35, YFT + 0.1, z0, z1, 'noir')
            place(box(CUT, 'meurtriere', LF / 2 - 0.07, LF / 2 + 0.07, -0.1, 0.35, z0, z1, 'noir'), C, u, n)
            bxs(CUT, 'meurtriere', s, TW - 0.35, TW + 0.1, AYS - 0.07, AYS + 0.07, z0, z1, 'noir')
        for xx in (12.5, 25.5): bxs(CUT, 'meurtriere', s, xx - 0.07, xx + 0.07, YBT - 0.1, YBT + 0.35, 18.8, 20.2, 'noir')
        for gc in GEM:          # 6 Dec (author: the city faces of the towers were too smooth): walled-up twin windows. Relieving arch 0.12 m deep, two lights 0.3 m deep, stone infill
            a_, b_ = sorted((s * (gc - GW), s * (gc + GW))); G.arch_cut(CUT, 'baie_geminee', a_, b_, GSP, GS, YBT - 0.1, YBT + 0.12, drop_arch(a_, b_, GSP, 10, 0.6), 'bossage', 'bossage')
            for o_ in (-GL, GL):
                a_, b_ = sorted((s * (gc + o_ - GLW / 2), s * (gc + o_ + GLW / 2))); G.arch_cut(CUT, 'jour_emmure', a_, b_, GLS, GS, YBT - 0.1, YBT + 0.3, drop_arch(a_, b_, GLS, 8, 0.6), 'bossage', 'courtine')
        # bout de mur (raccord au rempart voisin)
        if H > E + 0.01: prism(ADD, 'bout_bas', 'X', low, E - 0.05, H, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine', mirror_x=(s < 0))
        if H > E + 0.01: box(ADD, 'bout_haut', E - 0.05, H, CI, -3.0, 10.95, WY, 'courtine', top='walk', mirror_x=(s < 0))
        if H > E + 0.01: box(ADD, 'rebord', E - 0.05, H, CI, LIP, WY - 0.05, 15.2, 'parapet', mirror_x=(s < 0))
        # ---- logique des tours du mod : tunnel du chemin de ronde, 2 sorties encadrees + cage en quart de tour, 2 portes en contrebas
        prof = [(-PZ0, WY), (-PZ1, WY)] + [(-z, y) for z, y in VA[::-1]]
        a, b = sorted((s * (CX - 1.0), s * (TW + 1.0))); prism(CUT, 'tunnel', 'X', prof, a, b, ['walk', 'bossage'] + ['voute'] * (len(VA) - 1) + ['bossage'], cap='bossage')
        xc = s * XC
        for sg in (1, -1):
            a, b = sorted((xc + sg * DG[0], xc + sg * DG[1])); ap = drop_arch(a, b, DG[2], 8, 0.6); Y0 = YBT + DG[3]
            dc = G.arch_cut(CUT, 'porte_sol', a, b, DG[2], 0.03, YBT - 1.4, Y0, ap, 'bossage', 'x')
            for p in dc.data.polygons:
                if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
            P = [(Y0 - 0.05, 0.03), (Y0 + 1.0, 0.03)]; R = ['walk']      # recouvrement de 5 cm avec la baie
            for k in range(14):
                y = Y0 + 1.0 + 0.3 * k; P += [(y, 0.2 * (k + 1)), (y + 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
            P += [(Y0 + 5.2, 6.1), (Y0 - 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
            prism(CUT, 'volee_sol', 'X', P, a, b, R, cap='bossage')
            a, b = sorted((xc + sg * DH[0], xc + sg * DH[1])); ap = drop_arch(a, b, DH[2], 8, 0.6)
            G.arch_cut(CUT, 'sortie_haut', a, b, DH[2], WY, -PZ1 - 0.62, -PZ1 + 0.3, ap, 'bossage', 'x')
            gx = lambda x: xc + sg * x; XB = DH[0] + 3.0; ZB = WY - 1.0
            P = [(DH[0] - 0.05, WY), (DH[0] + 1.5, WY)]; R = ['walk']
            for k in range(5):
                x = DH[0] + 1.5 + 0.3 * (k + 1); P += [(x - 0.3, WY - 0.2 * (k + 1)), (x, WY - 0.2 * (k + 1))]; R += ['bossage', 'walk']
            P += [(CG, ZB), (CG, WY + 2.8), (DH[0] - 0.05, WY + 2.8)]; R += ['walk', 'bossage', 'noir', 'bossage']
            P = [(gx(x), z) for x, z in P]
            if sg < 0: P = P[::-1]; R = R[-2::-1] + R[-1:]
            yb = -PZ1 - 0.6 - CP; prism(CUT, 'cage_escalier', 'Y', P, yb, -PZ1 - 0.6, R, cap='bossage')
            Q = [(yb + 0.05, ZB), (yb - 0.3, ZB)]; RQ = ['walk']
            for k in range(6):
                y = yb - 0.3 - 0.3 * k; Q += [(y, ZB - 0.2 * (k + 1)), (y - 0.3, ZB - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
            Q += [(yb - 2.1, ZB - 1.2 + 1.9), (yb + 0.05, ZB + 1.9)]; RQ += ['noir', 'noir', 'x']
            a, b = sorted((gx(XB), gx(CG))); prism(CUT, 'descente', 'X', Q, a, b, RQ, cap='bossage')
    # ---- grand arc en renfoncement, passage, voute (elle commence derriere les vantaux : tympan plein au-dessus d'eux)
    G.arch_cut(CUT, 'renfoncement', -AXR, AXR, PH, -2.5, YR, YFC + 0.8, DA, 'bossage', 'bossage')
    dr = box(CUT, 'porte', -PX, PX, JY - 0.2, YR + 0.1, -2.5, PH, 'courtine')
    for p in dr.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['dessus']
    prism(CUT, 'voute_passage', 'Y', [(-PX, PH - 0.05), (PX, PH - 0.05)] + V[::-1], JY - 0.2, -2.35, ['x', 'courtine'] + ['voute'] * (len(V) - 1) + ['courtine'], cap='courtine')
    def decor(bm):
        Dc = ottoman_faces(bm); fw = 0.7
        ro = drop_arch(-AXR - fw, AXR + fw, PH, SEG, 0.6)
        Dc.append(('archivolte', K.anneau(bm, ([(-AXR, 2.2)] + DA + [(AXR, 2.2)])[::-1], ([(-AXR - fw, 2.2)] + ro + [(AXR + fw, 2.2)])[::-1], lambda p, d: (p[0], d, p[1]), YFC, YFC + 0.25)))
        Dc.append(('linteau', open_box(bm, -PX - 0.3, PX + 0.3, YR - 0.02, YR + 0.12, PH, PH + 0.9, 'claveaux', back='y0')))
        Dc.append(('fronton', open_box(bm, -3.4, 3.4, YR - 0.02, YR + 0.15, PH + 1.1, PH + 2.6, 'cordon', back='y0')))
        Dc.append(('plaque', open_box(bm, -2.2, 2.2, YR - 0.02, YR + 0.06, PH + 3.0, PH + 4.3, 'bossage', back='y0')))
        for s in (1, -1):
            for zc, xm in MED:
                oc = lambda r: [(s * xm + r * math.cos(math.radians(157.5 - 45 * k)), zc + r * math.sin(math.radians(157.5 - 45 * k))) for k in range(9)]
                Dc.append(('cadre_medaillon', K.anneau(bm, oc(MEDR + 0.03)[::-1], oc(MEDR + 0.21)[::-1], lambda p, d: (p[0], d, p[1]), YFC, YFC + 0.07)))
            # ablaq of the old model: 0.75 m courses on the jambs of the recess (|x| 4.5..6.2), every other course in another stone
            a_, b_ = sorted((s * (PX + 0.02), s * (AXR - 0.02)))
            for k in range(6): Dc.append(('assise_ablaq', open_box(bm, a_, b_, YR - 0.02, YR + 0.03, 0.25 + 1.5 * k, 1.0 + 1.5 * k, ABLAQ, back='y0')))
        rv = drop_arch(-PX - 0.45, PX + 0.45, PH, SEG, 0.6)
        Dc.append(('archivolte_portail', K.anneau(bm, [(-PX, PH - 0.3)] + V + [(PX, PH - 0.3)], [(-PX - 0.45, PH - 0.3)] + rv + [(PX + 0.45, PH - 0.3)], lambda p, d: (p[0], d, p[1]), JY, JY - 0.15)))
        rvt = drop_arch(PZ0 - 0.45, PZ1 + 0.45, SPRING, SEG, 0.6)
        inn_t = [(-PZ0, WY)] + [(-z, y) for z, y in VA] + [(-PZ1, WY)]; out_t = [(-PZ0 + 0.45, WY)] + [(-z, y) for z, y in rvt] + [(-PZ1 - 0.45, WY)]
        for s in (1, -1):
            C, u, n, LF = flanc(s); xc = s * XC
            Dc.append(('archivolte_ronde', K.anneau(bm, inn_t, out_t, lambda p, d: (d, p[0], p[1]), s * TW, s * (TW + 0.18))))          # bouche du tunnel cote rempart
            Dc.append(('archivolte_ronde', K.anneau(bm, inn_t, out_t, lambda p, d: (d, p[0], p[1]), s * CX, s * (CX - 0.18))))          # bouche cote bloc central
            for sg in (1, -1):
                a, b = sorted((xc + sg * DG[0], xc + sg * DG[1])); f = 0.35
                inn = [(a, 2.5)] + drop_arch(a, b, DG[2], 8, 0.6)[1:-1] + [(b, 2.5)]; out = [(a - f, 2.5)] + drop_arch(a - f, b + f, DG[2], 8, 0.6)[1:-1] + [(b + f, 2.5)]
                Dc.append(('archivolte_porte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), YBT, YBT - 0.15)))
                a, b = sorted((xc + sg * DH[0], xc + sg * DH[1])); f = 0.3
                inn = [(a, WY)] + drop_arch(a, b, DH[2], 8, 0.6) + [(b, WY)]; out = [(a - f, WY)] + drop_arch(a - f, b + f, DH[2], 8, 0.6) + [(b + f, WY)]
                Dc.append(('archivolte_sortie', K.anneau(bm, inn[::-1], out[::-1], lambda p, d: (p[0], d, p[1]), -PZ1, -PZ1 + 0.12)))
            # cordons (2,5..2,8) : face avant, flanc oblique, cote exterieur devant le mur, face cote ville (interrompu aux 2 portes), bout de mur
            a, b = sorted((s * (FX - 0.05), s * (TW + 0.12))); Dc.append(('cordon', open_box(bm, a, b, YFT, YFT + 0.12, 2.5, 2.8, 'cordon', back='y0')))
            fs = open_box(bm, 0.0, LF, -0.12, 0.0, 2.5, 2.8, 'cordon', back='y1', ends=False)
            for v in {v for f in fs for v in f.verts}: p = C + u * v.co.x + n * v.co.y; v.co = (p.x, p.y, v.co.z)
            Dc.append(('cordon', fs))
            x0, x1 = sorted((s * TW, s * (TW + 0.12)))
            Dc.append(('cordon', open_box(bm, x0, x1, 2.0, YFT, 2.5, 2.8, 'cordon', back='x0' if s > 0 else 'x1', ends=False)))
            Dc.append(('cordon', open_box(bm, x0, x1, YBT - 0.12, CI, 2.5, 2.8, 'cordon', back='x0' if s > 0 else 'x1', ends=False)))
            for xa, xb in ((CX, XC - DG[1] - 0.35), (XC - DG[0] + 0.35, XC + DG[0] - 0.35), (XC + DG[1] + 0.35, TW + 0.12)):
                a, b = sorted((s * xa, s * xb)); Dc.append(('cordon', open_box(bm, a, b, YBT - 0.12, YBT, 2.5, 2.8, 'cordon', back='y1')))
            # 6 Dec (author): relief on the city side of the towers: cornice at walkway level on the three city-side faces, frames and sill of the
            # twin windows, three stone spouts under the crown
            a, b = sorted((s * (CX - 0.15), s * (TW + 0.15))); Dc.append(('corniche', open_box(bm, a, b, YBT - 0.15, YBT, 14.75, 15.0, 'corniche', back='y1')))
            x0, x1 = sorted((s * TW, s * (TW + 0.15))); Dc.append(('corniche', open_box(bm, x0, x1, YBT, CI, 14.75, 15.0, 'corniche', back='x0' if s > 0 else 'x1', ends=False)))
            for gc in GEM:
                a, b = sorted((s * (gc - GW), s * (gc + GW))); f = 0.25
                inn = [(a, GS)] + drop_arch(a, b, GSP, 10, 0.6) + [(b, GS)]; out = [(a - f, GS)] + drop_arch(a - f, b + f, GSP, 10, 0.6) + [(b + f, GS)]
                Dc.append(('archivolte_fenetre', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), YBT, YBT - 0.1)))
                a, b = sorted((s * (gc - GW - 0.35), s * (gc + GW + 0.35))); Dc.append(('appui', open_box(bm, a, b, YBT - 0.14, YBT, GS - 0.25, GS, 'cordon', back='y1')))
            for gx in (XC - 6.0, XC, XC + 6.0):
                a, b = sorted((s * (gx - 0.13), s * (gx + 0.13))); Dc.append(('gargouille', open_box(bm, a, b, YBT - 0.6, YBT, TOPT + 0.3, TOPT + 0.5, 'corniche', back='y1')))
            a, b = sorted((s * (TW + 0.6), s * H))
            if H > TW + 0.6: Dc.append(('cordon', open_box(bm, a, b, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)))
            a, b = sorted((s * TW, s * H))
            if H > TW: Dc.append(('corniche', open_box(bm, a, b, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)))
        # central rear wall, flush now: cornice at walkway level and string course on both sides of the passage
        Dc.append(('corniche', open_box(bm, -CX + 0.15, CX - 0.15, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False)))
        for s in (1, -1):
            a, b = sorted((s * (PX + 0.5), s * CX)); Dc.append(('cordon', open_box(bm, a, b, CI - 0.12, CI, 2.5, 2.8, 'cordon', back='y1', ends=False)))
        return Dc
    return body, decor
def bout(s):
    def b(tmp, ADD, CUT):
        x0, x1 = (H - 2.0, H) if s > 0 else (-H, -H + 2.0)
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        if H - 2.0 >= TW: merlons(ADD, CUT, x0, x1)
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01, z_parapet_refs=(15.0, TOPC + DECK, TOPC + DECK + 2.4, TOPT + DECK)); P4 = piece('piece04', bout(+1)); P3 = piece('piece03', bout(-1))
# ---- vantaux (piece02) : ceux de la tour-porte (doc 21, 6)
with bpy.data.libraries.load('/root/w/geo/kit2/vantaux_ref.blend') as (src, dst): dst.objects = [n for n in src.objects if n == 'vantaux_ref']
o2 = dst.objects[0]; o2.name = 'piece02_vantaux'; mv = o2.data; c2 = bpy.data.collections.new('piece02'); ROOT.children.link(c2); c2.objects.link(o2)
used = {ge.group for v in mv.vertices for ge in v.groups}
for g in [g for g in o2.vertex_groups if g.index not in used]: o2.vertex_groups.remove(g)
for g in o2.vertex_groups: g.name = g.name.split('.')[0]
# ---- 5 Dec (author): wooden leaves at the ground doors, two per door, open at 90 degrees against the reveals (the way in stays free). Rectangular,
# as high as the springing of the arch; vertical planks. Hinged 10 cm behind the outer face, 1.5 m long: they end before the first step.
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; _ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
_ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
Bv = KB.Bois()
for _a, _b, _y, _h in [(min(s_ * XC + sg * DG[0], s_ * XC + sg * DG[1]), max(s_ * XC + sg * DG[0], s_ * XC + sg * DG[1]), YBT, DG[2]) for s_ in (1, -1) for sg in (1, -1)]:
    for xa, xb in ((_a + 0.02, _a + 0.09), (_b - 0.09, _b - 0.02)):      # review v9: at 1 cm two leaves lay in the plane of their reveal (x +-23.09)
        Bv.membre('vantail', [(_y + 0.10, 0.04), (_y + 1.60, 0.04), (_y + 1.60, _h - 0.05), (_y + 0.10, _h - 0.05)], xa, xb, (0, 0, 1), 0)
_ov = K.to_object(Bv.finir(), 'piece01_bois_portes', bpy.data.collections['piece01'], [MB]); print('door leaves', K.cg.stats(_ov.data))
# ---- chaines d'angle (calque P9) sur les angles exterieurs des deux tours : avant-exterieur, avant-flanc, arriere-exterieur, arriere-interieur
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.02; WCH = 1.2
def bande(corner, d_along, n_out, gauche, k_var, zs, zt):
    cx, cy = corner; z = zs; da = Vector((d_along[0], d_along[1], 0)).normalized(); no = Vector((n_out[0], n_out[1], 0)).normalized()
    while z < zt - 1e-6:
        k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, zt); var = (k + k_var) % 2
        o = Vector((cx, cy, 0)) + no * EPS; a = da * WCH
        q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(no) < 0: f.normal_flip()
        for l in f.loops:
            p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
            px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
            l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
        z = z1
ZT = TOPT - 0.05
for s in (1, -1):
    C, u, n, LF = flanc(s); g = s > 0
    bande((s * TW, YFT), (0, -1), (s, 0), g, 0, 2.8, ZT); bande((s * TW, YFT), (-s, 0), (0, 1), not g, 0, 2.8, ZT)             # angle avant exterieur
    bande((s * FX, YFT), (s, 0), (0, 1), g, 1, 2.8, MY0 - 1.2); bande((s * FX, YFT), (u.x, u.y), (-n.x, -n.y), not g, 1, 2.8, MY0 - 1.2)   # angle du pan coupe, sous la breteche d'angle
    bande((s * TW, YBT), (0, 1), (s, 0), not g, 1, 2.8, ZT); bande((s * TW, YBT), (-s, 0), (0, -1), g, 1, 2.8, ZT)             # angle arriere exterieur
    bande((s * CX, YBT), (s, 0), (0, -1), not g, 0, 2.8, ZT); bande((s * CX, YBT), (0, 1), (-s, 0), g, 0, WY + 0.25, ZT)        # angle arriere interieur (flanc : au-dessus du chemin de ronde)
me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); nch = len(bm.faces); bm.free(); me.materials.append(MA)
oc = bpy.data.objects.new('piece01_chaine', me); bpy.data.collections['piece01'].objects.link(oc); print('chaines : faces', nch)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name != COLL and not c.name.startswith('piece0'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

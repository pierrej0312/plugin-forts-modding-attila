# -*- coding: utf-8 -*-
"""Porte simple jerusalem_fort_gateway reconstruite selon la doc 21 (LOD 0, un seul etat : les portes ne se detruisent pas).
Cotes de build_gateway() / GATE de jerusalem_wall_kit.py : module de 20 m, passage de 9 x 8,5 m (vantaux vanilla), bloc avance facon
porte de Jaffa (deux avancees x +-5,27..9,35 jusqu'a z -2,5, porche en arc brise entre elles, dessus a 16 m), portail voute cote ville
(z 9,3..12,15), breteche au-dessus du porche (piece05). Passage voute en arc brise surbaisse comme la tour-porte (sommet 13,8 m).
Pieces : piece01 (pierre + chemin de ronde), piece02 (vantaux : ceux de la tour-porte, valides), piece03 / piece04 (bouts), piece05 (breteche).
Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu.      usage : python gateway2.py -- <base.blend> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K
from gh2_build import prism, box, open_box, drop_arch, arch_points, RI
from mathutils import Vector, Matrix
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
KEY = os.environ.get('GWKEY', 'jerusalem_fort_gateway'); COLL = KEY + '_reconstruction'
FD = float(os.environ.get('FOUND', -2.0))          # bottom of the masonry: -2 m for the kit; -18 m for the citadel gates p1 / p2 (author, 6 Dec), GWKEY=jerusalem_citadel_fort_p1 NOLEAVES=1
GEX, GEW, GES, GESP, GEL, GELW, GELS = 6.55, 1.15, 8.8, 10.4, 0.55, 0.75, 10.0      # 6 Dec (author): walled-up twin windows on the rear wall, one each side of the passage: axis |x|, half width, sill, springing; lights: offset, width, springing
L, E = 10.0, 8.0; OZ, CI, PI_, LIP, WY = 0.1, -9.3, -0.6, -9.0, 15.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
PX, PH = 4.5, 8.5                                   # passage : demi-largeur, hauteur sous linteau (vantaux)
AX0, AX1, AY, ATOP = 5.27, 9.35, 2.5, 16.0          # avancees : |x| 5,27..9,35, face avant a z jeu -2,5, dessus a 16 m
PSP = 6.5                                           # naissance de l'arc du porche
JX, JY, JTOP = 5.6, -9.3, 14.6          # 6 Dec (author): no projecting portal on the city side of any gate; the passage opens flush in the rear wall (JY = CI). Before: -12.15
#                   # portail cote ville : jambages jusqu'a |x| 5,6, z jeu 12,15, dessus a 14,6 m
OCY, OCR = 10.6, 0.45                               # oculi (old model): height of the centre, radius
BZ0, BZ1, BPR = 14.4, 16.4, 1.2                     # breteche (piece05)
SEG = 12
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(COLL); sc.collection.children.link(ROOT)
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
    if not ADD.objects: box(ADD, 'rien', 500, 500.01, 500, 500.01, -1.99, -1.98, 'x')
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
PA = drop_arch(-AX0, AX0, PSP, SEG, 0.6); V = drop_arch(-PX, PX, PH, SEG, 0.6); NX = (AX0 + AX1) / 2
def b01(tmp, ADD, CUT):
    wall = [(2.0, FD), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, FD)]; low = [(2.0, FD), (2.0, 0.0), (OZ, 2.5), (OZ, 11.0), (CI, 11.0), (CI, FD)]
    body = prism(tmp, 'courtine', 'X', wall, -E, E, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
    for s in (False, True):
        prism(ADD, 'bout_bas', 'X', low, E - 0.05, L, ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine', mirror_x=s)
        box(ADD, 'bout_haut', E - 0.05, L, CI, -3.0, 10.95, WY, 'courtine', top='walk', mirror_x=s)
        # talus du devant des avancees
        prism(ADD, 'talus_avancee', 'X', [(AY - 0.1, FD), (AY + 0.6, FD), (AY + 0.6, 0.0), (AY, 2.5), (AY - 0.1, 2.5)], AX0, AX1, ['x', 'fond', 'fond', 'x', 'x'], cap='fond', mirror_x=s)
    box(ADD, 'rebord', -L, L, CI, LIP, WY - 0.05, 15.2, 'parapet')
    merlons(ADD, CUT, -E, E)
    # bloc avance (deux avancees + massif au-dessus du porche), dessus a 16 m, creneaux sur le front (place de la breteche au milieu)
    # 05/12 (decision de l'auteur) : la terrasse va jusqu'au mur du bloc avance. Le dessus du bloc descend au niveau du chemin de ronde (15,0) et devient
    # praticable ; parapet crenele sur le front et retours sur les deux cotes (creneaux en L) ; le parapet du mur est supprime derriere le bloc.
    box(ADD, 'bloc', -AX1, AX1, OZ - 0.05, AY, FD, WY, 'bossage', top='walk')
    box(ADD, 'bahut_bloc', -AX1, AX1, AY - 0.6, AY, WY - 0.05, ATOP, 'parapet')
    for s_ in (False, True):
        box(ADD, 'bahut_cote', AX1 - 0.6, AX1, OZ - 0.05, AY - 0.55, WY - 0.05, ATOP, 'parapet', mirror_x=s_)
        box(ADD, 'merlon_cote', AX1 - 0.6, AX1, OZ + 0.35, OZ + 1.25, ATOP - 0.05, ATOP + 0.8, 'parapet', mirror_x=s_)
    box(CUT, 'parapet_retire', -(AX1 - 0.6), AX1 - 0.6, PI_ - CAPO - 0.02, OZ + CAPO + 0.02, WY, MTOP + 1.0, 'walk')      # 14 Dec: wider than the chaperons (CAPO each side). Before, PI_ - 0.02 .. OZ + 0.02: the cut left the two 0.02 m lips of every chaperon floating over the terrace (author's screenshot of p2)
    k = 0
    while True:
        a = -AX1 + k * 1.6; k += 1
        if a + 0.9 > AX1 + 1e-6: break
        if abs(a + 0.45) < 2.1: continue
        box(ADD, 'merlon_bloc', a, a + 0.9, AY - 0.6, AY, ATOP - 0.05, ATOP + 0.8, 'parapet')
    # portail cote ville
    # ---- ouvertures : porche, passage voute d'un bout a l'autre, niches et meurtrieres des avancees
    G.arch_cut(CUT, 'porche', -AX0, AX0, PSP, -2.5, OZ - 0.02, AY + 0.8, PA, 'bossage', 'courtine')
    dr = box(CUT, 'porte', -PX, PX, JY - 0.2, OZ + 0.1, -2.5, PH, 'courtine')
    for p in dr.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['dessus']
    prism(CUT, 'voute_passage', 'Y', [(-PX, PH - 0.05), (PX, PH - 0.05)] + V[::-1], JY - 0.2, -2.35, ['x', 'courtine'] + ['voute'] * (len(V) - 1) + ['courtine'], cap='courtine')      # la voute commence DERRIERE les vantaux (z jeu 2,35) : au-dessus d'eux, un tympan plein ; sinon on voit le jour par-dessus la porte
    for sg in (1, -1):
        xm = sg * NX; na = arch_points(xm - 1.1, xm + 1.1, 4.4, 8)
        nc = G.arch_cut(CUT, 'niche', xm - 1.1, xm + 1.1, 4.4, 2.8, AY - 0.3, AY + 0.3, na, 'bossage', 'courtine')
        for p in nc.data.polygons:
            if abs(p.normal.z) > 0.9: p.material_index = RI['dessus']
        box(CUT, 'meurtriere_niche', xm - 0.08, xm + 0.08, AY - 0.7, AY - 0.25, 3.3, 5.0, 'noir')
        for z0 in (7.5, 13.2): box(CUT, 'meurtriere', xm - 0.07, xm + 0.07, AY - 0.35, AY + 0.1, z0, z0 + 1.3, 'noir')
        # oculus of the old model (measured on jerusalem_wall_gateway piece01: blind octagonal recess, centre |x| 7.31, y 10.6, radius 0.45, 0.15 deep)
        prism(CUT, 'oculus', 'Y', [(xm + OCR * math.cos(math.radians(22.5 + 45 * k)), OCY + OCR * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], AY - 0.15, AY + 0.1, ['courtine'] * 8, cap='noir')
    for sg in (1, -1):          # walled-up twin windows of the rear wall (as on the Damascus gate): relieving arch 0.12 m deep, two lights 0.3 m deep
        a_, b_ = sg * GEX - GEW, sg * GEX + GEW; G.arch_cut(CUT, 'baie_geminee', a_, b_, GESP, GES, CI - 0.1, CI + 0.12, drop_arch(a_, b_, GESP, 10, 0.6), 'courtine', 'courtine')
        for o_ in (-GEL, GEL):
            a_, b_ = sg * GEX + o_ - GELW / 2, sg * GEX + o_ + GELW / 2; G.arch_cut(CUT, 'jour_emmure', a_, b_, GELS, GES, CI - 0.1, CI + 0.3, drop_arch(a_, b_, GELS, 8, 0.6), 'courtine', 'courtine')
    def decor(bm):
        Dc = []; fw = 0.45
        for sg in (1, -1):
            a, b = sg * GEX - GEW, sg * GEX + GEW; f = 0.2
            inn = [(a, GES)] + drop_arch(a, b, GESP, 10, 0.6) + [(b, GES)]; out = [(a - f, GES)] + drop_arch(a - f, b + f, GESP, 10, 0.6) + [(b + f, GES)]
            Dc.append(('archivolte_fenetre', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), CI, CI - 0.1)))
            Dc.append(('appui', open_box(bm, a - f, b + f, CI - 0.14, CI, GES - 0.25, GES, 'cordon', back='y1')))
        ro = drop_arch(-AX0 - fw, AX0 + fw, PSP, SEG, 0.6)
        inn = [(-AX0, 2.8)] + PA + [(AX0, 2.8)]; out = [(-AX0 - fw, 2.8)] + ro + [(AX0 + fw, 2.8)]
        Dc.append(('archivolte', K.anneau(bm, inn[::-1], out[::-1], lambda p, d: (p[0], d, p[1]), AY, AY + 0.2)))                     # porche
        for sg in (1, -1):
            xm = sg * NX; na = arch_points(xm - 1.1, xm + 1.1, 4.4, 8); nr = arch_points(xm - 1.4, xm + 1.4, 4.4, 8)
            inn = [(xm - 1.1, 2.8)] + na + [(xm + 1.1, 2.8)]; out = [(xm - 1.4, 2.8)] + nr + [(xm + 1.4, 2.8)]
            Dc.append(('archivolte_niche', K.anneau(bm, inn[::-1], out[::-1], lambda p, d: (p[0], d, p[1]), AY, AY + 0.12)))
            oc = lambda r: [(xm + r * math.cos(math.radians(157.5 - 45 * k)), OCY + r * math.sin(math.radians(157.5 - 45 * k))) for k in range(9)]
            Dc.append(('cadre_oculus', K.anneau(bm, oc(OCR + 0.03)[::-1], oc(OCR + 0.21)[::-1], lambda p, d: (p[0], d, p[1]), AY, AY + 0.07)))    # moulded frame, 3 cm outside the recess edge
            a, c = sorted((sg * (AX0 + fw), sg * (AX1 + 0.12)))
            Dc.append(('cordon', open_box(bm, a, c, AY, AY + 0.12, 2.5, 2.8, 'cordon', back='y0')))                                  # devant des avancees
            x0, x1 = sorted((sg * AX1, sg * (AX1 + 0.12)))
            Dc.append(('cordon', open_box(bm, x0, x1, OZ + 0.12, AY, 2.5, 2.8, 'cordon', back='x0' if sg > 0 else 'x1', ends=False))) # flanc du bloc
            x0, x1 = sorted((sg * (AX1 + 0.12), sg * L))
            Dc.append(('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', back='y0', ends=False)))                      # mur, hors du bloc
            x0, x1 = sorted((sg * AX1, sg * L))
            Dc.append(('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)))
            a, c = sorted((sg * (AX0 - 0.1), sg * (AX0 + fw + 0.1)))
            Dc.append(('imposte', open_box(bm, a, c, AY, AY + 0.3, PSP - 0.3, PSP, 'cordon', back='y0')))
        Dc.append(('linteau', open_box(bm, -PX, PX, OZ - 0.02, OZ + 0.13, PH, PH + 0.45, 'claveaux', back='y0', ends=False)))          # au fond du porche
        Dc.append(('plaque', open_box(bm, -2.2, 2.2, OZ - 0.02, OZ + 0.06, PH + 0.9, PH + 1.9, 'bossage', back='y0')))
        rv = drop_arch(-PX - 0.45, PX + 0.45, PH, SEG, 0.6)                                                                           # portail cote ville
        Dc.append(('archivolte_portail', K.anneau(bm, [(-PX, PH - 0.3)] + V + [(PX, PH - 0.3)], [(-PX - 0.45, PH - 0.3)] + rv + [(PX + 0.45, PH - 0.3)], lambda p, d: (p[0], d, p[1]), JY, JY - 0.15)))
        return Dc
    return body, decor
def bout(s):
    def b(tmp, ADD, CUT):
        x0, x1 = (E, L) if s > 0 else (-L, -E)
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk'); merlons(ADD, CUT, x0, x1)
        sg_ = 1 if s > 0 else -1; xa, xb = sorted((sg_ * E, sg_ * (AX1 - 0.6)))
        ya_, yb_ = PI_ - CAPO - 0.02, OZ + CAPO + 0.02; ro = ['walk', 'parapet', 'walk', 'walk'] if s > 0 else ['walk', 'walk', 'walk', 'parapet']      # 14 Dec: the face of the cut that becomes the end of the remaining merlon is parapet stone, not 'courtine' whose UV is clamped above 15.2 m ('walk' there gave a striped face, 1.24 m2, seen from the terrace)
        prism(CUT, 'parapet_retire', 'Z', [(xa - 0.02, ya_), (xb + 0.02, ya_), (xb + 0.02, yb_), (xa - 0.02, yb_)], WY, MTOP + 1.0, ro, cap='walk')      # 05/12 : pas de parapet du mur derriere le bloc avance (terrasse continue)
        return body, (lambda bm: [])
    return b
def b05(tmp, ADD, CUT):
    """breteche au-dessus du porche (piece05, a la place du coffre a huile vanilla) : corps, toit, 3 consoles, 3 meurtrieres noircies"""
    w = 3.0; x0, x1 = -w / 2, w / 2; yo = AY + BPR
    body = box(tmp, 'breteche', x0, x1, AY - 0.02, yo, BZ0, BZ1, 'bossage')
    prism(ADD, 'toit_breteche', 'X', [(yo + 0.12, BZ1 - 0.02), (yo + 0.12, BZ1 + 0.2), (AY - 0.02, BZ1 + 0.7), (AY - 0.02, BZ1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'corniche', 'dessus'], cap='corniche')      # 14 Dec: the back of the roof was declared hidden ('x', UV collapsed): it stands 0.7 m above the terrace and is seen from the walkway, as stripes
    for k in range(3):
        xk = x0 + 0.2 + (w - 0.4) * k / 2
        prism(ADD, 'console_b', 'X', [(AY - 0.02, BZ0 - 1.0), (yo - 0.05, BZ0 - 0.18), (yo - 0.05, BZ0 + 0.02), (AY - 0.02, BZ0 + 0.02)], xk - 0.16, xk + 0.16, 'corniche')
    for k in range(3):
        xs = x0 + w * (k + 1) / 4; box(CUT, 'meurtriere_b', xs - 0.07, xs + 0.07, yo - 0.35, yo + 0.1, BZ0 + 0.5, BZ1 - 0.4, 'noir')
    return body, (lambda bm: [])
P1 = piece('piece01', b01, z_parapet_refs=(15.0, 16.0)); P4 = piece('piece04', bout(+1)); P3 = piece('piece03', bout(-1)); P5 = piece('piece05', b05)
# ---- vantaux (piece02) : ceux de la tour-porte, valides par l'auteur (doc 21, 6) ; meme passage de 9 x 8,5 m, memes cotes (z jeu 1,5..2)
if not os.environ.get('NOLEAVES'):
    with bpy.data.libraries.load('/root/w/geo/kit2/vantaux_ref.blend') as (src, dst): dst.objects = [n for n in src.objects if n == 'vantaux_ref']     # extrait par vantaux_ref.py
    o2 = dst.objects[0]; o2.name = 'piece02_vantaux'; mv = o2.data; c2 = bpy.data.collections.new('piece02'); ROOT.children.link(c2); c2.objects.link(o2)
    used = {ge.group for v in mv.vertices for ge in v.groups}
    for g in [g for g in o2.vertex_groups if g.index not in used]: o2.vertex_groups.remove(g)
    for g in o2.vertex_groups: g.name = g.name.split('.')[0]
    xs = [v.co.x for v in mv.vertices]; ys = [v.co.y for v in mv.vertices]; zs = [v.co.z for v in mv.vertices]
    print('vantaux : x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), [m.name for m in mv.materials], [g.name for g in o2.vertex_groups])
# ---- chaines d'angle (calque P9) : les 2 angles exterieurs du bloc avance, du dessus du cordon (2,8) au dessus du bloc (16,0)
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.02; WCH = 1.2
def bande(corner, d_along, n_out, gauche, k_var, zs, zt):
    cx, cy = corner; z = zs
    while z < zt - 1e-6:
        k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, zt); var = (k + k_var) % 2
        o = Vector((cx + n_out[0] * EPS, cy + n_out[1] * EPS, 0)); a = Vector((d_along[0], d_along[1], 0)) * WCH
        q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(Vector((n_out[0], n_out[1], 0))) < 0: f.normal_flip()
        for l in f.loops:
            p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
            px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
            l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
        z = z1
for sx in (1, -1):
    fg = sx > 0; kv = 0 if sx > 0 else 1
    bande((sx * AX1, AY), (0, -1), (sx, 0), fg, kv, 2.8, ATOP); bande((sx * AX1, AY), (-sx, 0), (0, 1), not fg, kv, 2.8, ATOP)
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

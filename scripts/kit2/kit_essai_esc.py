# -*- coding: utf-8 -*-
"""26 Dec 2026. TEST piece (circulation only): kit wall of 20 m with a wide straight stair on the city side, perpendicular to the wall.
Stair: 7.5 m clear between two rails, 20 m run (game z 9.3 .. 29.3), 60 risers of 0.25 m, 36.9 degrees; no landing: its top edge is the city edge of the walkway.
One piece, one state. Measured models: stairs of another mod (7 to 9 m wide, 18 to 31 degrees, several polygons); ours until now 4 to 5 m wide.
usage: KIT=essai_esc python kit_essai_esc.py -- <base.blend> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
S = CF.CFG['marche']
XBP, YFP = 6.7, 8.2
def MFLANKN(x): return Matrix(((0, -1, 0, -x + OZ), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))       # a face looking -X at X = -x: local x = +Y
L, E = 10.0, 8.0; OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -2.0
CAPH, CAPO = 0.14, 0.04
H = 25.0                                  # high walkway and terrace
XS0, XS1 = 5.78, -6.2                     # foot (15 m) and head (25 m) of the stair
XB, XT, YF, YT = 7.0, 5.7, 7.0, -5.0      # low flank of the bastion, low side of the high block behind the face line, front of the bastion, terrace side of the stair
NST, RH = 40, 1.0                         # risers, rail height
WALL = [(2.0, -2.0), (2.0, 0.0), (OZ, 2.5), (OZ, WY), (CI, WY), (CI, -2.0)]
json.dump(dict(S=S, H=H, XS0=XS0, XS1=XS1, XB=XB, XT=XT, YF=YF, YT=YT, NST=NST), open(f'{CF.W}/{CF.KIT}_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC_ = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
MFRONT = Matrix.Translation((0.0, YF - OZ, 0.0)); MFRONT_P = Matrix.Translation((0.0, 8.2 - OZ, 0.0))                                                    # front of the bastion: the kit parapet moved to Y = YF
def MFLANK(x): return Matrix(((0, 1, 0, x - OZ), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))       # a face looking +X at X = x: local x = -Y, local y (outside) = +X
MHIGH = Matrix(((0, -1, 0, -L + OZ), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                    # the flank at X = -10 looking -X: local x = +Y
def moved(cols, M, fn):
    before = {o for c in cols for o in c.objects}; fn()
    for c in cols:
        for o in c.objects:
            if o not in before: o.data.transform(M); o.data.update()
def merlons(col, cut, x0, x1, base, cc, solid=(0.0, 0.0)):
    """kit parapet on a walkway at 'base': sill 1 m, merlons to 1.8 m, crenels of 1 m at cc + 4k, none within 'solid' of the two ends"""
    box(col, 'bahut', x0, x1, PI_, OZ, base - 0.05, base + 1.0, 'parapet')
    cuts = sorted((cc + 4 * k - 0.5, cc + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if (solid[0] and a < x0 + solid[0]) or (solid[1] and c > x1 - solid[1]): continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = base + 1.8 + random.Random(1212 + int(abs(centre) * 100) + int(base)).uniform(-1, 1) * 0.06
        if (solid[0] and abs(a - x0) < 1e-6) or (solid[1] and abs(c - x1) < 1e-6): top = base + 1.8          # corner merlons: same top on both runs
        box(col, 'merlon', a, c, PI_, OZ, base + 0.95, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, PI_ - 0.2, OZ + 0.2, base + 1.15, base + 1.6, 'parapet')
def mirror_me(me):
    if S > 0: return
    me.transform(Matrix.Scale(-1.0, 4, (1, 0, 0))); me.flip_normals(); me.update()
def piece(name, build, refs):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT); mirror_me(me)
    bm, bw, info = K.finish(me, decor, z_parapet_refs=refs)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC_]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
# v2 (author, 26 Dec: the stair ALONG the wall, on the 20 m module, one flight): flight of 15 m at 45 degrees, 7.5 m wide, landing of 4.7 m at the top.
# Blender X = -x game. Foot at X = +10 (game x = -10), top of the flight at X = -5, landing X -10 .. -5. Lane: game z 10.5 .. 18.0 (clear of the 1.2 m hard band of the neighbour
# behind the foot); the steps themselves start at the city face (9.3). Outer rail z 18.0 .. 18.3, end rail on the last 0.3 m of the landing.
ARW, AIH = 0.35, 0.25
ARCS = [(3.6, 6.0, 0.6), (7.0, 10.2, 2.6), (11.2, 14.6, 5.6), (15.8, 19.2, 8.0)]          # (distance from the foot u0, u1, springing): pointed arches that grow with the flight, the last one under the landing
XF, XT2, ZL, NST2, RT2 = 10.0, -5.0, -(10.5 + CF.CFG.get('esc_w', 7.5)), 60, 0.3          # lane width: 7.5 m in the first test, 4 or 5 m in the variants
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'mur', 'X', WALL, -L, L, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='x')
    dx = (XF - XT2) / NST2; dy = WY / NST2; P = [(XF, FOUND)]; R = []
    for i in range(NST2):
        h = (i + 0.5) * dy; P += [(XF - i * dx, h), (XF - (i + 1) * dx, h)]; R += ['courtine', 'walk']
    P += [(XT2, WY), (-L, WY), (-L, FOUND)]; R += ['courtine', 'walk', 'courtine', 'x']
    prism(ADD, 'escalier', 'Y', P, ZL, CI + 0.05, R, cap='courtine')
    rail = [(XF, FOUND), (XF, RH), (XT2, WY + RH), (-L, WY + RH), (-L, FOUND)]
    prism(ADD, 'garde_corps', 'Y', rail, ZL - RT2, ZL, ['courtine', 'dessus', 'dessus', 'courtine', 'x'], cap='courtine')
    box(ADD, 'garde_bout', -L, -L + RT2, ZL, CI, WY - 0.05, WY + RH, 'parapet')
    # 26 Dec (author: details on the stair wall, as on the elbow piece): caps on the guard walls, blind arcade of pointed arches under the flight and the landing
    ch = 0.08; cp = [(XF, RH), (XF, RH + ch), (XT2, WY + RH + ch), (-L - 0.04, WY + RH + ch), (-L - 0.04, WY + RH), (XT2, WY + RH)]
    prism(ADD, 'chaperon', 'Y', cp, ZL - RT2 - 0.04, ZL + 0.06, 'courtine', cap='courtine')
    box(ADD, 'chaperon_bout', -L - 0.04, -L + RT2 + 0.06, ZL, CI, WY + RH, WY + RH + ch, 'parapet')
    YG = ZL - RT2
    for u0, u1, sp in ARCS:
        G.arch_cut(CUT, 'niche', XF - u1, XF - u0, sp, -2.1, YG - 0.2, YG + 0.6, G.arch_points(XF - u1, XF - u0, sp, 12), 'courtine', 'courtine')
    box(ADD, 'rebord', XT2, L, CI, LIP, WY - 0.05, 15.2, 'parapet')
    merlons(ADD, CUT, -L, L, WY, 2.0)
    def decor(bm):
        D = []
        def ob(nom, x0, x1, y0, y1, z0, z1, role, back, ends=False): D.append((nom, open_box(bm, x0, x1, y0, y1, z0, z1, role, back=back, ends=ends)))
        ob('cordon', -L, L, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', 'y0'); ob('corniche', -L, L, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', 'y0')
        YG = ZL - RT2
        for u0, u1, sp in ARCS:
            a_, b_ = XF - u1, XF - u0; ap = G.arch_points(a_, b_, sp, 12); op = G.arch_points(a_ - ARW, b_ + ARW, sp, 12)
            D.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), YG, YG - 0.06)))
            for ia, ib in ((a_ - 0.6, a_), (b_, b_ + 0.6)): D.append(('imposte', open_box(bm, ia, ib, YG - 0.08, YG, sp - AIH, sp, 'cordon', back='y1')))
        return D
    return body, decor
P1 = piece('piece01', b01, (15.0,))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""Kit of the town: straight wall with a square bastion and a stair, joining a wall whose walkway is at 15 m to a wall standing 10 m higher (walkway at 25 m).
PILOT, LOD 0, intact state. Author, 14 Dec 2026: the vanilla building eastern_fort_straight_stepped_up_10m_square_bastion_a suits as the model.
Measured in the vanilla tech (doc 25): 20 m long (x -10 .. 10), low walkway at 15 m on the side x < -5.78, high walkway at 25 m on the side x > 6.2, bastion x -7 .. 10
standing 7 m in front of the face line, terrace at 25 m (x -5 .. 8, z -5 .. 4.5), stair = a sloped platform 4.0 m wide (z 5 .. 9), 12.0 m long, rising 10 m.
Ours: the kit wall section (outer face 0.1 m outside the face line, city face at 9.3 m, parapet 0.7 m, battered base 1.9 m), same footprint and levels;
40 risers of 0.25 m, the top of each step through the vanilla slope; 4.0 m clear between the bastion and the city-side rail (rule of the stairs).
Blender frame: X = -x game, Y = -z game (outside = +Y), Z = y game. So the LOW end is at X = +10 and the HIGH end at X = -10 ('up'); 'down' is the mirror in X.
piece02 = the low end (2 m, as on the kit walls); piece03 = the high end (the same strip 10 m higher), as in the vanilla building.
Stone: the faces that rise above 15.2 m (bastion, flanks of the stair, high city face) use the tower stone ('bossage', bands of 10.08 m): the wall stone zone stops at 15.2 m.
usage: KIT=marche_up | marche_down python kit_marche.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
S = CF.CFG['marche']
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
MFRONT = Matrix.Translation((0.0, YF - OZ, 0.0))                                                    # front of the bastion: the kit parapet moved to Y = YF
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
def b01(tmp, ADD, CUT):
    AC = [ADD, CUT]
    body = prism(tmp, 'mur', 'X', WALL, -L, L, ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'], cap='x')
    # the high block: bastion in front of the face line, its part behind the face line, the high walkway
    box(ADD, 'bastion', -L, XB, PI_, YF, FOUND, H, 'bossage', top='walk')
    box(ADD, 'bloc_haut', -L, XT, YT, PI_ + 0.02, WY - 0.1, H, 'bossage', top='walk')
    box(ADD, 'chemin_haut', -L, XS1, CI, YT + 0.02, WY - 0.1, H, 'bossage', top='walk')
    C.strip(ADD, [(XB, OZ), (XB, YF), (-L, YF)], [(FOUND, 1.9), (0.0, 1.9), (2.5, 0.0)], 'fond')
    # the stair: NST risers, the top of each step through the slope of the vanilla platform (middle of the tread)
    dx = (XS0 - XS1) / NST; dy = (H - WY) / NST; P = [(XS0, WY - 0.1)]; R = []
    for i in range(NST):
        h = WY + (i + 0.5) * dy; P += [(XS0 - i * dx, h), (XS0 - (i + 1) * dx, h)]; R += ['bossage', 'walk']
    P += [(XS1, H), (XS1 - 0.3, H), (XS1 - 0.3, WY - 0.1)]; R += ['bossage', 'walk', 'x', 'x']
    prism(ADD, 'escalier', 'Y', P, CI, YT + 0.02, R, cap='bossage')
    rail = [(XS0, WY - 0.05), (XS0, WY + RH), (XS1, H + RH), (XS1, WY - 0.05)]
    prism(ADD, 'garde_corps', 'Y', rail, CI, LIP, ['bossage', 'dessus', 'bossage', 'x'], cap='bossage')
    box(ADD, 'rebord_bas', XS0 - 0.02, L, CI, LIP, WY - 0.05, 15.2, 'parapet')
    box(ADD, 'rebord_haut', -L, XS1 + 0.02, CI, LIP, H - 0.05, H + RH, 'parapet')          # the rail goes on level along the high walkway down to the kerb height of the neighbour? no: kept at rail height, see doc
    box(ADD, 'garde_terrasse', XS1, XT, YT, YT + 0.5, H - 0.05, H + RH, 'parapet')         # between the terrace and the stair below it
    # parapets
    merlons(ADD, CUT, XB, E, WY, 2.0)                                                       # low wall between the bastion and piece02 (kit phase)
    moved(AC, MFRONT, lambda: merlons(ADD, CUT, -L, XB, H, -1.5, solid=(1.5, 1.5)))
    moved(AC, MFLANK(XB), lambda: merlons(ADD, CUT, -YF, -PI_, H, -3.2, solid=(1.5, 1.5)))
    moved(AC, MHIGH, lambda: merlons(ADD, CUT, OZ, YF, H, 3.55, solid=(1.5, 1.5)))
    moved(AC, MFLANK(XT), lambda: merlons(ADD, CUT, -PI_ - 0.7, -YT, H, 500.0, solid=(1.5, 1.5)))
    box(ADD, 'retour', XT - 0.7, XB, PI_, PI_ + 0.7, H - 0.05, H + 1.8, 'parapet')          # the short return of the bastion above the low walkway
    # seats of the two end pieces
    box(CUT, 'siege_bas', E, L + 0.5, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus')
    box(CUT, 'siege_haut', -L - 0.5, -E, -3.0, OZ, H - 4.0, H + 3.0, 'bossage')          # 'dessus' left 3 faces without texture height here (above the 15.2 m of the wall stone): seen when piece03 falls
    def decor(bm):
        D = []
        def ob(nom, x0, x1, y0, y1, z0, z1, role, back, ends=False):
            if S < 0: x0, x1 = -x1, -x0; back = {'x0': 'x1', 'x1': 'x0'}.get(back, back)
            D.append((nom, open_box(bm, x0, x1, y0, y1, z0, z1, role, back=back, ends=ends)))
        ob('cordon', XB + 1.9, L, OZ, OZ + 0.12, 2.5, 2.8, 'cordon', 'y0')
        ob('corniche', XB, L, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', 'y0')
        ob('corniche_ville', -L, L, CI - 0.15, CI, 14.75, 15.0, 'corniche', 'y1')          # all along: it also marks the change of stone at 15 m under the stair and the high walkway
        ob('corniche_ville', -L, XS1, CI - 0.15, CI, H - 0.25, H, 'corniche', 'y1')
        ob('cordon', -L, XB + 0.12, YF, YF + 0.12, 2.5, 2.8, 'cordon', 'y0'); ob('cordon', XB, XB + 0.12, OZ, YF, 2.5, 2.8, 'cordon', 'x0')
        ob('corniche', -L, XB + 0.15, YF, YF + 0.15, H - 0.25, H, 'corniche', 'y0'); ob('corniche', XB, XB + 0.15, PI_, YF, H - 0.25, H, 'corniche', 'x0')
        ob('gargouille', 8.37, 8.63, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', 'y0', True)
        for gx in (-5.5, 2.5): ob('gargouille', gx - 0.13, gx + 0.13, YF, YF + 0.6, H - 0.47, H - 0.27, 'corniche', 'y0', True)
        return D
    return body, decor
def bout(x0, x1, base):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, base - 4.0, base, 'courtine' if base < 16 else 'bossage', top='walk')
        merlons(ADD, CUT, x0, x1, base, 2.0)
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01, (15.0, 25.0)); P2 = piece('piece02', bout(E, L, WY), (15.0,)); P3 = piece('piece03', bout(-L, -E, H), (25.0,))
n = C.chains('piece01', MA, [((S * XB, YF), S, 1, 2.8), ((-S * L, YF), -S, 1, 2.8)], H - 0.25, EPS=0.015625)          # 24 Dec (author: plates stand off the wall): 15.6 mm = whole steps of the half-float grid at 7 and 10 m (3.9 and 7.8 mm); 12 mm came out as 11.7; print('chains: faces', n)          # corner chains on the two front corners of the bastion, from the string course to the cornice
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

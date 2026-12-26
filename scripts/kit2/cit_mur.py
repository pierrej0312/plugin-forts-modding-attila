# -*- coding: utf-8 -*-
"""Citadel of Jerusalem: straight curtain wall with open arcades on the court side, any length (pilot: m4). LOD 0, intact state.
Same section, parapet, merlons, string course, cornice and spouts as the kit wall (straight2.py, ARCHES variant); the length and the position
come from the draft tech file: xr = x range of the building (game), 2 m end pieces (piece02 on the low x side, piece03 on the high x side),
dz = shift of the kit section along z (game). Bays of 5.5 m like the kit; the piers share what is left (m4: 4 bays, piers of 2.94 m).
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_m4 python cit_mur.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, open_box
from mathutils import Matrix
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
XA, XB = -CF.CFG['xr'][1], -CF.CFG['xr'][0]; EA, EB = XA + 2.0, XB - 2.0; DY = -CF.CFG['dz']
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
BAY, ASP, AFOND, ARW, AIH = 5.5, 8.0, -3.15, 0.35, 0.25
NB = max(1, int(round((XB - XA - 3.0) / (BAY + 3.0)))); PIER = (XB - XA - NB * BAY) / (NB + 1)
AB = [(XA + PIER + k * (BAY + PIER), XA + PIER + k * (BAY + PIER) + BAY) for k in range(NB)]
TAPER = CF.CFG.get('ci_taper')      # 14 Dec (m7): court face oblique in plan. Every vertex of the court face (Y < -8.5: face, kerb, cornice, arch mouths, imposts) moves towards the wall by a shift linear in X
def taper_y(x): return TAPER[0] + (TAPER[1] - TAPER[0]) * (x - XA) / (XB - XA) if TAPER else 0.0
ARCH = CF.CFG.get('arches', True); BLOC = CF.CFG.get('bloc', False)      # 6 Dec (m6b): no arcade, and neither kerb nor court cornice when the court face stands against a solid block
if not ARCH: AB = []
print('bays', len(AB), 'pier', round(PIER, 3))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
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
    if not CUT.objects: box(CUT, 'vide', (XA + XB) / 2 - 0.2, (XA + XB) / 2 + 0.2, -2.0, -1.6, 12.0, 12.4, 'x')      # dummy operand inside the body, never far away (rule of 13 Dec)
    me = G.boolean(body, ADD, CUT)
    if TAPER:
        for v in me.vertices:
            if v.co.y < -8.5: v.co.y += taper_y(v.co.x)
        me.update(); decor0 = decor
        def decor(bm, decor0=decor0):
            D = decor0(bm); seen = set()
            for _, fs in D:
                for f in fs:
                    for v in f.verts:          # the vertices themselves, not their index: new vertices all have the index -1 (first build of 14 Dec: one vertex in every decor moved, the cornice was twisted)
                        if v not in seen and v.co.y < -8.5: v.co.y += taper_y(v.co.x)
                        seen.add(v)
            return D
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o3 = None
    if CF.CFG.get('terre') and len(bw.faces):          # 19 Dec: terre-plein v2, the ground (behind the stone platform) becomes its own object *_sol (terrain paint after export)
        PLE = PI_ - CF.CFG['terre'].get('plateau', 4.0) - 0.01; bs = bw.copy()
        bmesh.ops.delete(bs, geom=[f for f in bs.faces if f.calc_center_median().y > PLE], context='FACES')
        bmesh.ops.delete(bw, geom=[f for f in bw.faces if f.calc_center_median().y <= PLE], context='FACES')
        # 19 Dec 18:39 (author): the ground is a single-sided surface like the vanilla low wall, only its top: no underside, no sides, no end face.
        # Everything beyond the court face (the ramp volume) is dropped except the upward faces of the ground.
        bmesh.ops.delete(bs, geom=[f for f in bs.faces if f.normal.z < 0.3], context='FACES')
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < CI - 0.02], context='FACES')
        for b_ in (bs, bm): bmesh.ops.delete(b_, geom=[v for v in b_.verts if not v.link_faces], context='VERTS')
        if len(bs.faces): o3 = K.to_object(bs, name + '_sol', col, [MC])
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    TERRE = CF.CFG.get('terre')
    if TERRE:          # 18 Dec evening: terre-plein wall. Outer face battered from the foot (2.0 m forward at ground level) up to the cornice (14.75); no string course.
        # 19 Dec (author: v2): behind the parapet a STONE platform TERRE['plateau'] deep at 15 m (floor atlas, the EF lines stand on it), ended by a retaining face
        # TERRE['marche'] high capped by an overhanging coping; behind it the GROUND (terrain paint, see sol_terrain.py) TERRE['marche'] lower, flat to the
        # court face, then a ramp down TERRE['chute'] over TERRE['z_rampe']. Batter in wall stone ('courtine', the kit's 0-15.2 m zone, no stretch); below 0 'fond'.
        TT = TERRE['talus']; ZC = 14.75; PL = PI_ - TERRE.get('plateau', 4.0); MH = TERRE.get('marche', 0.3); GY = WY - MH
        wall = [(OZ + TT, FOUND), (OZ + TT, 0.0), (OZ, ZC), (OZ, WY), (PL, WY), (PL, GY), (CI, GY), (CI, FOUND)]
        body = prism(tmp, 'mur', 'X', wall, EA, EB, ['fond', 'courtine', 'courtine', 'walk', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
        low = [(OZ + TT, FOUND), (OZ + TT, 0.0), (OZ, ZC), (OZ, 11.0), (CI, 11.0), (CI, FOUND)]
        for a, b in ((XA, EA + 0.05), (EB - 0.05, XB)):
            prism(ADD, 'bout_bas', 'X', low, a, b, ['fond', 'courtine', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine')
            prism(ADD, 'bout_haut', 'X', [(-3.0, 10.95), (-3.0, WY), (PL, WY), (PL, GY), (CI, GY), (CI, 10.95)], a, b, ['courtine', 'walk', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
        ZR = TERRE['z_rampe']; CH = TERRE['chute']
        # 19 Dec evening (author): the ramp is rounded, 4 edges, gentle at the top, steeper in the middle, easing out at the bottom (s(t) = (1 - cos(pi t)) / 2)
        NR = TERRE.get('rampe_segments', 4); ts = [i / NR for i in range(NR + 1)]; s_ = lambda t: (1 - math.cos(math.pi * t)) / 2
        top = [(CI + (0.05 if t == 0 else -ZR * t), GY - CH * s_(t)) for t in ts]; bot = [(y, z - 0.6) for y, z in top[::-1]]
        prism(ADD, 'rampe', 'X', top + bot, XA, XB, ['walk'] * NR + ['x'] + ['x'] * NR + ['x'], cap='walk')
        merlons(ADD, CUT, EA, EB)
        def decor(bm):
            return [('corniche', open_box(bm, XA, XB, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)),
                    ('chaperon_soutenement', open_box(bm, XA, XB, PL - 0.12, PL, WY - 0.15, WY, 'corniche', back='y1', ends=False))]
        return body, decor
    TH = CF.CFG.get('talus_h', 2.5)          # height of the battered base (16 Dec, m6b: 9.0)
    TV = CF.CFG.get('talus_v', 0.0)          # top of the vertical plinth under the batter (16 Dec, m6b: 7.0, profile | / |)
    TO = CF.CFG.get('talus_o', 2.0)          # 16 Dec evening, m6b: plinth 1.0 m in front of the face (1.1 from the wall axis)
    wall = [(TO, FOUND), (TO, TV), (OZ, TH), (OZ, WY), (CI, WY), (CI, FOUND)] if TV > 0 else [(2.0, FOUND), (2.0, 0.0), (OZ, TH), (OZ, WY), (CI, WY), (CI, FOUND)]
    RT = 'courtine' if TV > 0 else 'fond'          # 16 Dec (m6b, profile | / |): wall stone on the plinth and the batter ('fond' follows the slope and streaks on a vertical face)
    body = prism(tmp, 'mur', 'X', wall, EA, EB, (['fond', 'fond', 'courtine', 'walk', 'courtine', 'x'] if TV > 0 else ['fond', 'fond', 'courtine', 'walk', 'courtine', 'x']), cap='courtine')
    low = [(TO, FOUND), (TO, TV), (OZ, TH), (OZ, 11.0), (CI, 11.0), (CI, FOUND)] if TV > 0 else [(2.0, FOUND), (2.0, 0.0), (OZ, TH), (OZ, 11.0), (CI, 11.0), (CI, FOUND)]
    for a, b in ((XA, EA + 0.05), (EB - 0.05, XB)):
        prism(ADD, 'bout_bas', 'X', low, a, b, (['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x'] if TV > 0 else ['fond', 'fond', 'courtine', 'dessus', 'courtine', 'x']), cap='courtine')
        box(ADD, 'bout_haut', a, b, CI, -3.0, 10.95, WY, 'courtine', top='walk')
    if not BLOC: box(ADD, 'rebord', XA, XB, CI, LIP, WY - 0.05, 15.2, 'parapet')
    merlons(ADD, CUT, EA, EB)
    for a, b in AB: G.arch_cut(CUT, 'arcade', a, b, ASP, -2.1, CI - 0.2, AFOND, G.arch_points(a, b, ASP, 12), 'courtine', 'courtine')
    def decor(bm):
        D = ([] if BLOC else [('corniche_ville', open_box(bm, XA, XB, CI - 0.15, CI, 14.75, 15.0, 'corniche', back='y1', ends=False))]) + [
             ('cordon', open_box(bm, XA, XB, OZ, OZ + 0.12, TH, TH + 0.3, 'cordon', back='y0', ends=False)),
             ('corniche', open_box(bm, XA, XB, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False))]
        for a, b in AB:
            ap = G.arch_points(a, b, ASP, 12); op = G.arch_points(a - ARW, b + ARW, ASP, 12)
            D.append(('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), CI, CI - 0.06)))
            for ia, ib in ((a - 0.6, a), (b, b + 0.6)): D.append(('imposte', open_box(bm, ia, ib, CI - 0.08, CI, ASP - AIH, ASP, 'cordon', back='y1')))
        gx = math.ceil((EA + 1.0 - 4.0) / 8.0) * 8.0 + 4.0
        while gx < EB - 1.0:
            D.append(('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'))); gx += 8.0
        return D
    return body, decor
def bout(x0, x1):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1)
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01); P2 = piece('piece02', bout(EB, XB)); P3 = piece('piece03', bout(XA, EA))     # piece02 = low x game = high X Blender
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
    elif DY: o.data.transform(Matrix.Translation((0, DY, 0)))
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

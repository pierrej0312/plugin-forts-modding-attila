# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, wall m6c: the north-west corner wall of the bastion, ONE building in three pans. LOD 0, intact state.
INDESTRUCTIBLE (one state per piece): with the kit chain a breach needs the two bridging columns (4.2 m each, 8.4 m in all); the free part of the west pan is 6 m and
that of the north pan 7.5 m, the rest being the corner block and the stub that turns towards m7.
Footprint read in the hard outline of the draft tech: pan W (outer face on the west) from m6b north to the outer corner, pan N (outer face on the north) from the
corner east to the west face of m7, pan S (a stub of 3.6 m in the direction of m7, 3.54 degrees off the north) up to the south end line of m7. The east end of
the building (12.4 m, in line with the court face of m7) is a court face: kerb and court cornice there; the other court faces stand against the bastion block.
Section of the kit walls everywhere. Frame (as m6b): kit frame of pan W, x axis at 270 degrees: x = -(draft z), z = draft x + 9.3.
Blender frame: X = -x game = draft z (north), Y = -z game (west); pan W is the kit pan (outside towards +Y).
piece02 = the 2 m end of pan W against m6b; piece03 = the 2 m end of pan S against m7 (parapet + walkway strip of 2.5 m, as on the kit walls).
usage: KIT=citadel_m6c python cit_m6c.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
BAY, ASP, AFOND, ARW, AIH = 5.5, 8.0, -3.15, 0.35, 0.25
def bl(xw, zw): return (zw + 75.5, -xw - 9.3)         # world (draft pose 0, -75.5) -> Blender
XS_, XB = -10.25, 5.18                    # south end of pan W (m6b), outer (north) face of pan N; Blender X
MB = Matrix(((0, 1, 0, XB - OZ), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))      # frame of pan N -> Blender: local x = -Y (east), local y (outside) = +X
PC = Vector((XB, -16.775)); PD = Vector(bl(7.696, -66.747))                       # west face of m7 where it meets the north face; and at the south end line of m7
TS = (PD - PC).normalized(); NS = Vector((-TS.y, TS.x)); LS = (PD - PC).length
if NS.y < 0: NS = -NS
OS = PC - OZ * NS
MS = Matrix(((TS.x, NS.x, 0, OS.x), (TS.y, NS.y, 0, OS.y), (0, 0, 1, 0), (0, 0, 0, 1)))      # frame of pan S (the stub towards m7): local x from C to D, local y outside
def ws(x, y): v = MS @ Vector((x, y, 0)); return (v.x, v.y)
# Author, 13 Dec 23:27: 'm6c doit avoir sa face interieure de la citadelle alignee a celle de bastion' (stair e1 then runs straight along both). The east face
# is the line world x = 16.03 (Blender Y = YE) from the bastion (world z -79.72) to the end line towards m7. Before: parallel to m7, 0.28 to 1.05 m further east
# (PE = bl(17.08, -67.33), PF = bl(16.31, -79.72)).
YE = bl(16.03, 0.0)[1]; _e0 = Vector(bl(17.08, -67.33)); _t = (YE - PD.y) / (_e0.y - PD.y); PE = PD + _t * (_e0 - PD); PF = Vector((XB - 9.4, YE)); XF = (PF - PC).dot(TS)       # east face (court): local y = CI in the frame of pan S, from XF to LS
POLY = [(XS_, OZ), (XB, OZ), tuple(PC), tuple(PD), tuple(PE), tuple(PF), (XB - 9.4, CI), (XS_, CI)]
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
if area(POLY) < 0: POLY = POLY[::-1]
LN1 = -PC.y                               # pan N along its local x: from 0.6 (back of the parapet of W) to the face line of pan S
CCW_, CCN = -9.25, 4.9                    # crenel centres (+ 4k): pan W in phase with m6b (0.5 m of merlon then a crenel, as at the end of a kit wall), pan N
print('stub', round(LS, 3), 'skew', round(math.degrees(math.atan2(-TS.y, TS.x)), 2), 'E in S frame', [round(v, 3) for v in ((PE - OS).dot(TS), (PE - OS).dot(NS))], 'XF', round(XF, 3))
json.dump(dict(YE=YE, PE=list(PE), XS=XS_, XB=XB, PC=list(PC), TS=list(TS), NS=list(NS), OS=list(OS), LS=LS, XF=XF, CCW=CCW_, CCN=CCN, LN1=LN1), open(f'{CF.W}/citadel_m6c_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC_ = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def moved(cols, M, fn):
    """runs fn (which adds objects to the collections, built in the frame of a pan) and moves what it added by M"""
    before = {o for c in cols for o in c.objects}; fn()
    for c in cols:
        for o in c.objects:
            if o not in before: o.data.transform(M); o.data.update()
def merlons(col, cut, x0, x1, cc, solid=(0.0, 0.0)):
    cuts = sorted((cc + 4 * k - 0.5, cc + 4 * k + 0.5) for k in range(-20, 21)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a < x0 + solid[0] or c > x1 - solid[1]: continue          # no crenel near a corner
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    whole = spans == [(x0, x1)]           # no crenel at all: one block from the walkway up (a low wall plus a merlon of the same footprint breaks the boolean)
    if not whole: box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = MTOP + random.Random(1212 + int(abs(centre) * 100)).uniform(-1, 1) * 0.06
        box(col, 'merlon', a, c, PI_, OZ, (WY if whole else SILL) - 0.05, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, PI_ - 0.2, OZ + 0.2, 16.15, 16.6, 'parapet')
def piece(name, build, M=None):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT)
    if M is not None: me.transform(M); me.update()          # a piece built square in the frame of its pan, turned after the booleans (coplanar faces stay exact)
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC_]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'mur', 'Z', POLY, FOUND, WY, 'courtine', cap='courtine')
    for p in body.data.polygons:
        if p.normal.z > 0.9: p.material_index = RI['walk']
    # battered base along the three outer faces (outside on the right of the polyline), mitred at the two corners
    C.strip(ADD, [tuple(PC), (XB, OZ), (XS_, OZ)], [(FOUND, 1.0), (7.0, 1.0), (10.0, 0.0)], 'fond')          # 16 Dec evening (author): plinth 1.0 m in front (2 m hit siege towers and ladders; vanilla wall: 0.4 m at 6 m), vertical to 6 m, 3 m of batter, foundations zone of the atlas          # 16 Dec: wall stone, see cit_m6a.py          # 16 Dec (author): up to 9 m on pans W and N (was 2.5)
    C.strip(ADD, [tuple(PD), tuple(PC)], [(FOUND, 1.9), (0.0, 1.9), (2.5, 0.0)], 'fond')          # ... but not on the stub in line with m7: kept at 2.5 m
    AC = [ADD, CUT]
    merlons(ADD, CUT, XS_ + 2.0, XB, CCW_, solid=(0.0, 1.5))
    moved(AC, MB, lambda: merlons(ADD, CUT, -PI_, LN1, CCN, solid=(1.5, 1.5)))
    moved(AC, MS, lambda: merlons(ADD, CUT, PI_ - OZ, LS - 2.0, 0.0, solid=(50.0, 50.0)))       # the stub: no crenel
    # kerb along the east end (court face)
    _q = PD + (PE - PD) * ((YE + 0.3 - PD.y) / (PE.y - PD.y)); prism(ADD, 'rebord', 'Z', [(XB - 9.4, YE), (PE.x, PE.y), (_q.x, _q.y), (XB - 9.4, YE + 0.3)], WY - 0.05, 15.2, 'parapet', cap='parapet')
    # seats of the two end pieces
    box(CUT, 'siege_sud', XS_ - 0.5, XS_ + 2.0, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus')
    moved(AC, MS, lambda: box(CUT, 'siege_m7', LS - 2.0, LS + 0.5, -3.0, OZ + 3.0, 11.0, 18.0, 'dessus'))
    def decor(bm):
        D = []
        def add(nom, fs, M=None):
            if M is not None:
                for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
            D.append((nom, fs))
        def run(x0, x1, M=None, garg=(), ch=10.0):
            add('cordon', open_box(bm, x0, x1, OZ, OZ + 0.12, ch, ch + 0.3, 'cordon', back='y0', ends=False), M)
            add('corniche', open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False), M)
            for gx in garg: add('gargouille', open_box(bm, gx - 0.13, gx + 0.13, OZ, OZ + 0.6, 14.53, 14.73, 'corniche', back='y0'), M)
        run(XS_, XB + 0.15, None, garg=(-4.25, 3.0))
        run(-OZ - 0.15, LN1, MB, garg=(6.0, 14.0))
        run(0.15, LS, MS, ch=2.5)
        add('corniche_ville', open_box(bm, XB - 9.4, PE.x, YE - 0.15, YE, 14.75, 15.0, 'corniche', back='y1', ends=False))
        return D
    return body, decor
def bout(x0, x1, cc, M=None, solid=(0.0, 0.0)):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, x0, x1, cc, solid=solid)
        if M is not None:
            for o in [body] + list(ADD.objects) + list(CUT.objects): o.data.transform(M); o.data.update()
        return body, (lambda bm: [])
    return b
P1 = piece('piece01', b01); P2 = piece('piece02', bout(XS_, XS_ + 2.0, CCW_)); P3 = piece('piece03', bout(LS - 2.0, LS, 0.0, None, solid=(50.0, 50.0)), M=MS)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

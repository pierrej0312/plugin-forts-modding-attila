# -*- coding: utf-8 -*-
"""Kit stone bridge (author, 21 Dec 2026: 'et si on faisait nos propres ponts ?'; flat + fixed ramps, footprint of the vanilla bridge, kit stone, one state).
Footprint and frame of the vanilla bridge_stone_1 (measured): length 29.46 m along game z (z -14.73 to 14.73), walked deck 16.2 m wide (x -8.1 to 8.1),
deck ends 14.55 m above the origin. Ours: a FLAT deck at 14.55 (vanilla is humped, 17.06 in the middle), or a straight ramp that starts at 14.55 at
game z -14.73 and climbs towards game z +14.73 (12 or 15 degrees). Two pointed arches (kit arch_points), abutments 2.6 m, pier 3.2 m with cutwaters,
solid parapets 0.6 m thick and 1.1 m high OUTSIDE the 16.2 m of free passage, a stone approach ramp beyond each foot (AD, AL), masonry down to -6 m (the terrain of the moat is above the origin).
Blender frame: X = -x game, Y = -z game, Z = y game. The low foot is at Y = +14.73.
usage: KIT=pont|pont_r12|pont_r15 python kit_pont.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF
from gh2_build import prism, box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
HL, HW, PT, PH, D0, FOUND = CF.CFG['pont'].get('hl', 14.73), 8.1, 0.6, 1.1, 14.55, -36.0
UNE = CF.CFG['pont'].get('arches', 2) == 1          # 22 Dec (author: small bridges, half length): one arch between the two abutments, no pier          # 21 Dec 22:59 (author: arches '+ 30 metres', to chain ramps into the bridge of the citadel of Aleppo): masonry 30 m deeper
SHIFT = 40.32          # the model is built 4 tower-stone slices higher, then moved down: kit2_lib maps everything below z = 0 as buried foundation, and these piers are seen
BW = HW + PT; DEG = CF.CFG['pont']['deg']; RISE = round(2 * HL * math.tan(math.radians(DEG)), 3)
AB, PW, CW, CH, SEG, OV = 2.6, 3.2, 2.6, 2.5, 12, 0.08
AD, AL, AI, AT = 1.25, 2.5, 0.3, 3.0          # 21 Dec 22:59 (author: 'pas aussi grosses les pentes'): approach ramp 1.25 m down over 2.5 m (26.6 degrees), 0.3 m narrower than the body on each side and 3 m thick, so that it hides inside the 2.6 m abutment of the next bridge when bridges are chained foot to foot
SPAN = (2 * HL - 2 * AB) if UNE else (2 * HL - 2 * AB - PW) / 2; ARCH_H = SPAN * math.sin(math.pi / 3); CROWN = 0.9
def h(Y): return SHIFT + D0 + RISE * (HL - Y) / (2 * HL)
ARCS = [(-SPAN / 2, SPAN / 2)] if UNE else [(PW / 2, PW / 2 + SPAN), (-PW / 2 - SPAN, -PW / 2)]          # (y0, y1) of each opening; the first is on the low side
def spring(a, b): return round(h((a + b) / 2) - CROWN - ARCH_H - abs(RISE) * 0.0, 2)
CZ = spring(*ARCS[0]) + 1.5
FZ = FOUND + SHIFT
GEO = dict(HL=HL, HW=HW, PT=PT, PH=PH, D0=D0, FOUND=FOUND, BW=BW, DEG=DEG, RISE=RISE, AB=AB, PW=PW, CW=CW, CH=CH, CZ=CZ - SHIFT, SPAN=SPAN, AD=AD, AL=AL, AI=AI, AT=AT, OV=OV, ARCS=ARCS, SPRINGS=[round(spring(a, b) - SHIFT, 2) for a, b in ARCS], ARCH_H=ARCH_H)
json.dump(GEO, open(f'{CF.W}/{CF.KIT}_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def piece(name, build):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor, z_parapet_refs=(D0 + SHIFT,), bossage_slices=tuple(10.08 * i for i in range(1, 8)))
    import bmesh as _b
    _b.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 and f.calc_center_median().z < FZ + 0.01], context='FACES')
    for q in (bm, bw): _b.ops.translate(q, verts=q.verts, vec=(0, 0, -SHIFT))
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'corps', 'X', [(-HL, FZ), (HL, FZ), (HL, h(HL)), (-HL, h(-HL))], -BW, BW, ['x', 'bossage', 'walk', 'bossage'], cap='bossage')
    for e in (1, -1):          # approach ramps
        hf = h(e * HL); prism(ADD, 'rampe_acces', 'X', [(e * (HL - 0.2), hf - AT), (e * (HL + AL), hf - AT), (e * (HL + AL), hf - AD), (e * HL, hf), (e * (HL - 0.2), hf - 0.1)], -BW + AI, BW - AI, ['x', 'bossage', 'walk', 'x', 'x'], cap='bossage')
    for sg in (1, -1):
        a, b = sorted((sg * (BW - PT), sg * (BW + OV)))
        prism(ADD, 'parapet', 'X', [(-HL, h(-HL) - 0.3), (HL, h(HL) - 0.3), (HL, h(HL) + PH), (-HL, h(-HL) + PH)], a, b, ['dessus', 'bossage', 'dessus', 'bossage'], cap='bossage')
        # cutwater of the pier: triangular prism, then a sloping cap that dies into the wall
        if UNE: continue
        x0, x1 = sg * (BW - 0.3), sg * (BW + CW)
        prism(ADD, 'avant_bec', 'Z', [(x0, -PW / 2), (x1, 0.0), (x0, PW / 2)], FZ, CZ, 'bossage', cap='dessus')
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((x0, -PW / 2, CZ - 0.02), (x1, 0.0, CZ - 0.02), (x0, PW / 2, CZ - 0.02), (x0, 0.0, CZ + CH))]
        for i, j, k in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)): bm.faces.new((vs[i], vs[j], vs[k])).material_index = RI['dessus']
        G.new_obj('bec_chapeau', bm, ADD)
    for a, b in ARCS:
        s = spring(a, b); arch = G.arch_points(a, b, s, SEG)
        prism(CUT, 'arche', 'X', [(a, FZ - 1.0), (b, FZ - 1.0)] + arch[::-1], -BW - 3.5, BW + 3.5, ['x', 'bossage'] + ['voute'] * (len(arch) - 1) + ['bossage'], cap='x')
    def decor(bm):
        D = []
        for a, b in ARCS:
            s = spring(a, b); ap = G.arch_points(a, b, s, SEG); op = G.arch_points(a - 0.4, b + 0.4, s, SEG)
            for sg in (1, -1):
                fs = K.anneau(bm, ap if sg > 0 else ap[::-1], op if sg > 0 else op[::-1], lambda p, d: (d, p[0], p[1]), sg * BW, sg * (BW + 0.06))
                D.append(('archivolte_pont', fs))
        return D
    return body, decor
print('PONT', CF.KEY, 'deg', DEG, 'rise', RISE, 'span', round(SPAN, 3), 'arch height', round(ARCH_H, 3), 'springs', GEO['SPRINGS'], 'cutwater top', GEO['CZ'])
P1 = piece('piece01', b01)
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

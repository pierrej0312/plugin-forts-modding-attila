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
HL, HW, PT, PH, D0, FOUND = CF.CFG['pont'].get('hl', 14.73), CF.CFG['pont'].get('hw', 8.1), 0.6, 1.1, 14.55, -36.0          # 29 Dec: 'hw' = half width of the free passage (wide bridges for siege engines: 12.0)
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
# 29 Dec 2026 (author: 'une rangee de pierre alignee le long de l'arche un peu comme corner mais courbe'): voussoirs in relief along each arch edge.
# One stone of the corner-chain zone P9 of the stone atlas per voussoir (36 stones, opaque part of each, inset 2 px), alternately 1.05 and 0.75 m deep (toothed like a
# corner chain), 0.10 m proud of the face. Joints are radial (centre of each half arc), so neighbours share their sides. Three voussoirs per facet of the arch.
P9 = [(0, 62), (62, 120), (120, 172), (172, 232), (232, 288), (288, 338), (338, 400), (400, 454), (454, 512), (512, 568), (568, 620), (620, 680), (680, 734), (734, 792), (792, 848), (848, 898), (898, 960), (960, 1024),
      (1024, 1086), (1086, 1144), (1144, 1196), (1196, 1256), (1256, 1312), (1312, 1362), (1362, 1424), (1424, 1478), (1478, 1536), (1536, 1592), (1592, 1644), (1644, 1704), (1704, 1758), (1758, 1816), (1816, 1872), (1872, 1922), (1922, 1984), (1984, 2048)]
P9Y = json.load(open('/root/w/geo/kit2/p9_rows.json'))          # per stone: first and last opaque row of the atlas (px)
def claveaux(bm, a, b, s, ap, sg, NB=3, PROUD=0.03, DEEP=(1.05, 0.75), UNDER=0.12):          # 29 Dec 03:08 (author: 'plus colle, ca ressort trop et ca passe devant la rembarde'): 3 cm proud instead of 10, and no stone rises above deck level - UNDER
    from mathutils import Vector
    uvl = bm.loops.layers.uv['UVMap']; fx = bm.faces.layers.int['uvfixe']; fs = []; n = len(ap); half = (n - 1) // 2; wall = sg * BW; face = sg * (BW + PROUD)
    pts = []          # (point 2D, radial unit 2D) at each voussoir boundary
    for i in range(n - 1):
        c = (b, s) if i < half else (a, s)
        for j in range(NB + (1 if i == n - 2 else 0)):
            t = j / NB; p = (ap[i][0] + (ap[i + 1][0] - ap[i][0]) * t, ap[i][1] + (ap[i + 1][1] - ap[i][1]) * t)
            if i == half and j == 0: r = (0.0, 1.0)          # apex: vertical joint
            else:
                r = (p[0] - c[0], p[1] - c[1]); L = math.hypot(*r); r = (r[0] / L, r[1] / L)
            pts.append((p, r))
    def P(p, d): return (d, p[0], p[1])
    def quad(vs, uvs, want):
        f = bm.faces.new([bm.verts.new(v) for v in vs]); f.material_index = RI['claveaux']; f[fx] = 1
        for l, (px, py) in zip(f.loops, uvs): l[uvl].uv = (px / 2048, 1 - py / 4096)
        f.normal_update()
        if f.normal.dot(Vector(want)) < 0: f.normal_flip()
        fs.append(f)
    for k in range(len(pts) - 1):
        (p0, r0), (p1, r1) = pts[k], pts[k + 1]; d = DEEP[k % 2]; x0, x1 = P9[k % 36][0] + 2, P9[k % 36][1] - 2; y0, y1 = P9Y[k % 36][0] + 2, P9Y[k % 36][1] - 1
        def lim(p, r, dd): return min(dd, (h(p[0]) - UNDER - p[1]) / r[1]) if r[1] > 1e-6 else dd          # depth cut where the stone would pass the deck line
        d0, d1 = max(0.05, lim(p0, r0, d)), max(0.05, lim(p1, r1, d))
        o0 = (p0[0] + r0[0] * d0, p0[1] + r0[1] * d0); o1 = (p1[0] + r1[0] * d1, p1[1] + r1[1] * d1); yo = y1 - d * 100; rm = ((r0[0] + r1[0]) / 2, (r0[1] + r1[1]) / 2)
        quad([P(p0, face), P(o0, face), P(o1, face), P(p1, face)], [(x0, y1), (x0, y1 - d0 * 100), (x1, y1 - d1 * 100), (x1, y1)], (sg, 0, 0))          # front: the stone
        quad([P(o0, wall), P(o0, face), P(o1, face), P(o1, wall)], [(x0, y0 + 10), (x0, y0), (x1, y0), (x1, y0 + 10)], (0, rm[0], rm[1]))          # outer edge
        RS = CF.CFG['pont'].get('ressaut')
        if RS:          # 29 Dec 08:56 (author: inside the arch, on the tighter part, the corner-chain texture, without its transparent zones): each stone runs through the whole depth of the face arch, its opaque rectangle stretched over it; 1 cm inside the opening, over the vault face
            q0 = (p0[0] - r0[0] * 0.01, p0[1] - r0[1] * 0.01); q1 = (p1[0] - r1[0] * 0.01, p1[1] - r1[1] * 0.01); back = sg * (BW - RS[0])
            quad([P(q0, back), P(q0, face), P(q1, face), P(q1, back)], [(x0, y0), (x0, y1), (x1, y1), (x1, y0)], (0, -rm[0], -rm[1]))
        else:
            quad([P(p0, wall), P(p0, face), P(p1, face), P(p1, wall)], [(x0, y1 - 10), (x0, y1), (x1, y1), (x1, y1 - 10)], (0, -rm[0], -rm[1]))          # edge on the opening
        if d == max(DEEP):          # the two sides of a deep voussoir beyond its shallow neighbours
            ds = min(DEEP); tg = (p1[0] - p0[0], p1[1] - p0[1])
            for (p, r, o, de), w in (((p0, r0, o0, d0), -1), ((p1, r1, o1, d1), 1)):
                if de <= lim(p, r, ds) + 0.02: continue
                m = (p[0] + r[0] * lim(p, r, ds), p[1] + r[1] * lim(p, r, ds)); quad([P(m, wall), P(m, face), P(o, face), P(o, wall)], [(x0, y1 - ds * 100), (x0 + 10, y1 - ds * 100), (x0 + 10, yo), (x0, yo)], (0, w * tg[0], w * tg[1]))
    return fs
DET = bool(CF.CFG['pont'].get('details'))
def b01(tmp, ADD, CUT):
    body = prism(tmp, 'corps', 'X', [(-HL, FZ), (HL, FZ), (HL, h(HL)), (-HL, h(-HL))], -BW, BW, ['x', 'bossage', 'walk', 'bossage'], cap='bossage')
    for e in (1, -1):          # approach ramps
        hf = h(e * HL); prism(ADD, 'rampe_acces', 'X', [(e * (HL - 0.2), hf - AT), (e * (HL + AL), hf - AT), (e * (HL + AL), hf - AD), (e * HL, hf), (e * (HL - 0.2), hf - 0.1)], -BW + AI, BW - AI, ['x', 'bossage', 'walk', 'x', 'x'], cap='bossage')
    for sg in (1, -1):
        a, b = sorted((sg * (BW - PT), sg * (BW + OV)))
        prism(ADD, 'parapet', 'X', [(-HL, h(-HL) - 0.3), (HL, h(HL) - 0.3), (HL, h(HL) + PH), (-HL, h(-HL) + PH)], a, b, ['dessus', 'bossage', 'dessus', 'bossage'], cap='bossage')
        if DET:          # 29 Dec 08:39 (author agreed to: string course, water spouts, kerbs, course under the cutwater caps), wide bridge only
            a, b = sorted((sg * (BW - 0.05), sg * (BW + 0.20)))
            prism(ADD, 'cordon_pont', 'X', [(-HL, h(-HL) - 0.50), (HL, h(HL) - 0.50), (HL, h(HL) - 0.22), (-HL, h(-HL) - 0.22)], a, b, 'cordon', cap='cordon')          # string course under the parapet
            a, b = sorted((sg * (BW - PT - 0.28), sg * (BW - PT + 0.02)))
            prism(ADD, 'bordure', 'X', [(-HL, h(-HL) - 0.05), (HL, h(HL) - 0.05), (HL, h(HL) + 0.12), (-HL, h(-HL) + 0.12)], a, b, 'dessus', cap='dessus')          # kerb at the foot of the parapet (visual only: 12 cm, not in the collision nor in the relief)
            a, b = sorted((sg * (BW - 0.10), sg * (BW + 0.62)))
            for yg in ([-HL + AB + 0.9, HL - AB - 0.9] if UNE else [-HL + AB + 0.9, -PW / 2 - 0.9, PW / 2 + 0.9, HL - AB - 0.9]):          # stone water spouts under the string course, in the spandrels
                prism(ADD, 'gargouille', 'X', [(yg - 0.14, h(yg) - 0.98), (yg + 0.14, h(yg) - 0.98), (yg + 0.14, h(yg) - 0.72), (yg - 0.14, h(yg) - 0.72)], a, b, 'dessus', cap='dessus')
        # cutwater of the pier: triangular prism, then a sloping cap that dies into the wall
        if UNE: continue
        x0, x1 = sg * (BW - 0.3), sg * (BW + CW)
        prism(ADD, 'avant_bec', 'Z', [(x0, -PW / 2), (x1, 0.0), (x0, PW / 2)], FZ, CZ, 'bossage', cap='dessus')
        if DET: prism(ADD, 'bec_assise', 'Z', [(x0, -PW / 2 - 0.16), (x1 + sg * 0.22, 0.0), (x0, PW / 2 + 0.16)], CZ - 0.32, CZ, 'cordon', cap='dessus')          # projecting course under the cap of the cutwater
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((x0, -PW / 2, CZ - 0.02), (x1, 0.0, CZ - 0.02), (x0, PW / 2, CZ - 0.02), (x0, 0.0, CZ + CH))]
        for i, j, k in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)): bm.faces.new((vs[i], vs[j], vs[k])).material_index = RI['dessus']
        G.new_obj('bec_chapeau', bm, ADD)
    for a, b in ARCS:
        s = spring(a, b); arch = G.arch_points(a, b, s, SEG)
        prism(CUT, 'arche', 'X', [(a, FZ - 1.0), (b, FZ - 1.0)] + arch[::-1], -BW - 3.5, BW + 3.5, ['x', 'bossage'] + ['voute'] * (len(arch) - 1) + ['bossage'], cap='x')
        RS = CF.CFG['pont'].get('ressaut')          # 29 Dec 08:50 (author: arches 'plus resserres vers les extremites', sketch |__|------|__|): (depth of each face arch, step). Between the two face arches the vault is wider and higher by the step: the face arches hang lower, as a recessed order
        if RS:
            arch2 = G.arch_points(a - RS[1], b + RS[1], s, SEG)
            prism(CUT, 'arche_dedans', 'X', [(a - RS[1], FZ - 1.0), (b + RS[1], FZ - 1.0)] + arch2[::-1], -BW + RS[0], BW - RS[0], ['x', 'bossage'] + ['voute'] * (len(arch2) - 1) + ['bossage'], cap='bossage')
    def decor(bm):
        D = []
        for a, b in ARCS:
            s = spring(a, b); ap = G.arch_points(a, b, s, SEG); op = G.arch_points(a - 0.4, b + 0.4, s, SEG)
            for sg in (1, -1):
                if CF.CFG['pont'].get('claveaux'): fs = claveaux(bm, a, b, s, ap, sg, UNDER=0.52 if DET else 0.12)          # with the string course the stones stop under it
                else: fs = K.anneau(bm, ap if sg > 0 else ap[::-1], op if sg > 0 else op[::-1], lambda p, d: (d, p[0], p[1]), sg * BW, sg * (BW + 0.06))
                D.append((('fixe_' if CF.CFG['pont'].get('claveaux') else '') + 'archivolte_pont', fs))          # 'fixe_': kit2_lib.finish keeps the facing set here (separate quads: recalc cannot know the outside)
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

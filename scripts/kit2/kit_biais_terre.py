# -*- coding: utf-8 -*-
"""20 Dec 2026 (author): terre-plein SALIENT CORNER. Footprint of the vanilla external corner (kit_biais.py), section of the terre-plein straight
(cit_mur.py, terre branch): battered outer face 2.0 m from the foot to the cornice (14.75), parapet and merlons of the kit, stone platform 4 m deep at 15 m
with retaining face 0.3 m and coping, then the GROUND (object *_sol, single-sided top faces) flat to the court face and a rounded ramp (4 steps,
s(t) = (1 - cos pi t) / 2) down 4 m over 9 m; the ramps of the two pans are MITRED on the diagonal of the inner corner. Corner chain on the battered
salient edge (P9 bands, following the slope). Foundation to -18 m. Copy of kit_biais.py for the plan.
Original kit_biais notes:
Kit of the town: the angled and corner walls of the vanilla eastern_fort family, rebuilt with the kit wall section. LOD 0, intact state.
Author, 14 Dec 2026: the seven of them, SOLID on the city side (no arcades).
Plan: read in the vanilla tech of the same building (/tmp/van_angles.json, doc 25): the ground_ad line is the axis of the wall, 5 m behind the outer face line
of the straight wall (vanilla straight: face line z = 0, axis z = 5). Directions are snapped to multiples of 45 degrees and the corner is the intersection
of the two end lines, so both ends sit exactly where the vanilla ends sit (the bridging columns of the neighbours are called there).
Section = the kit straight wall (straight2.py): outer face 0.1 m outside the face line, city face 9.3 m inside, walkway at 15 m, parapet 0.7 m,
battered base 1.9 m, kerb on the city side, string course, cornices, gargoyles. Crenels of 1 m every 4 m, in phase with the kit walls at each end
(a crenel astride each joint, then every 4 m); no crenel within 1.5 m of a corner.
Each pan is built AND finished in its own frame (x along the face line in the travel direction, y > 0 = outside, the face line at y = 0), cut along the mitre
plane at the corner, then moved and joined.
Building frame = the vanilla frame (Blender X = -x game, Y = -z game, Z = y game).
piece02 / piece03 = the 2 m ends (parapet and a walkway strip of 3.1 m), at the same ends as in the vanilla building.
usage: KIT=biais_<name> python kit_biais.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
OZ, CI, PI_, LIP, WY, FOUND = 0.1, -9.3, -0.6, -9.0, 15.0, -18.0
TERRE = CF.CFG['terre']; TB = TERRE['talus']; ZC = 14.75; PL = PI_ - TERRE.get('plateau', 4.0); MH = TERRE.get('marche', 0.3); GY = WY - MH
ZR = TERRE['z_rampe']; CH = TERRE['chute']; PLE = PL - 0.01
SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
EB = 2.0                                  # length of an end piece
VAN = json.load(open('/tmp/van_angles.json'))[CF.CFG['biais']]
P01 = next(p for p in VAN['pieces'] if p['name'] == 'piece01')
GA = next([Vector((p[0], p[1])) for p in v] for n, t, v in P01['states'][0]['lines'] if 'ground' in str(n))
def snap(d):
    a = round(math.degrees(math.atan2(d.y, d.x)) / 45.0) * 45.0; return Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))
def cross(a, b): return a.x * b.y - a.y * b.x
def inter(p, d, q, e):
    t = cross(q - p, e) / cross(d, e); return p + t * d
d0 = snap(GA[1] - GA[0]); d1 = snap(GA[-1] - GA[-2])
GP = [GA[0], GA[-1]] if len(GA) == 2 else [GA[0], inter(GA[0], d0, GA[-1], d1), GA[-1]]
# outside: the end pieces lie against the outer face (their platform centre is 3.25 m from the axis, on the outer side)
def pc(nm):
    q = next(p for p in VAN['pieces'] if p['name'] == nm)['states'][0]['plat'][0]; return Vector((sum(v[0] for v in q) / len(q), sum(v[2] for v in q) / len(q)))
C2, C3 = pc('piece02'), pc('piece03')
near0 = C2 if (C2 - GP[0]).length < (C3 - GP[0]).length else C3
if cross(d0, near0 - GP[0]) < 0: GP = GP[::-1]          # outside must be on the LEFT of the travel direction
END0 = 'piece02' if (C2 - GP[0]).length < (C3 - GP[0]).length else 'piece03'; END1 = 'piece03' if END0 == 'piece02' else 'piece02'
DIR = [(GP[i + 1] - GP[i]).normalized() for i in range(len(GP) - 1)]; LEFT = [Vector((-d.y, d.x)) for d in DIR]
# face line: the axis moved 5 m to the left; in Blender (X = -x game, Y = -z game: a half turn, left stays left)
RP = [GP[0] + 5 * LEFT[0]] + ([inter(GP[0] + 5 * LEFT[0], DIR[0], GP[-1] + 5 * LEFT[-1], DIR[-1])] if len(GP) == 3 else []) + [GP[-1] + 5 * LEFT[-1]]
RB = [Vector((-p.x, -p.y)) for p in RP]; DB = [(RB[i + 1] - RB[i]).normalized() for i in range(len(RB) - 1)]; LEN = [(RB[i + 1] - RB[i]).length for i in range(len(RB) - 1)]; NP = len(LEN)
TH = [math.atan2(cross(DB[i], DB[i + 1]), DB[i].dot(DB[i + 1])) for i in range(NP - 1)]; TT = [math.tan(t / 2) for t in TH]          # turn > 0 = to the left = towards the outside
MAT = [Matrix.Translation((RB[i].x, RB[i].y, 0)) @ Matrix.Rotation(math.atan2(DB[i].y, DB[i].x), 4, 'Z') for i in range(NP)]
def xs(i, y): return y * TT[i - 1] if i > 0 else 0.0
def xe(i, y): return LEN[i] - y * TT[i] if i < NP - 1 else LEN[i]
def W2(i, x, y): v = MAT[i] @ Vector((x, y, 0)); return (v.x, v.y)
print('BIAIS', CF.KEY, '| axe (jeu)', [(round(p.x, 2), round(p.y, 2)) for p in GP], '| pans', [round(l, 3) for l in LEN], '| angle', [round(math.degrees(t), 1) for t in TH], '| bouts', END0, END1)
POLY = [W2(0, 0, CI)] + [W2(i, xe(i, CI), CI) for i in range(NP - 1)] + [W2(NP - 1, LEN[-1], CI), W2(NP - 1, LEN[-1], OZ)] + [W2(i, xe(i, OZ), OZ) for i in range(NP - 2, -1, -1)] + [W2(0, 0, OZ)]
ROLES = ['courtine'] * NP + ['x'] + ['courtine'] * NP + ['x']
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
assert area(POLY) > 0, area(POLY)
# crenel centres per pan (local x): 4k from a docking end; the middle of a wall with two docking ends keeps the phase of its start
def centres(i):
    if i == 0: return [4 * k for k in range(0, 40)]          # kit straight wall: centres 2 + 4k on x -10 .. 10, i.e. a crenel astride each joint, then every 4 m
    return [LEN[i] - 4 * k for k in range(0, 40)]
json.dump(dict(poly=POLY, pans=[dict(m=[list(r) for r in MAT[i]], len=LEN[i]) for i in range(NP)], turn=TH, end0=END0, end1=END1, axe=[(p.x, p.y) for p in GP]), open(f'{CF.W}/{CF.KIT}_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC_ = bpy.data.materials['chemin']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
MRG = 30.0          # past the corner: more than the ramp's reach on the court side (9.3 + 9 m) and the batter on the outer side
def merlons(col, cut, i, x0, x1, c0=False, c1=False):
    """c0 / c1: the start / end of the range runs into the corner (solid there, cut by the mitre)"""
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    lo = max(xs(i, PI_), xs(i, OZ)) + 1.5 if c0 else x0; hi = min(xe(i, PI_), xe(i, OZ)) - 1.5 if c1 else x1
    cuts = sorted((c - 0.5, c + 0.5) for c in centres(i)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if (c0 and a < lo - 1e-6) or (c1 and c > hi + 1e-6): continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        s0 = c0 and abs(a - x0) < 1e-6; s1 = c1 and abs(c - x1) < 1e-6
        centre = round((a + c) / 2, 2); top = MTOP if (s0 or s1) else MTOP + random.Random(1212 + int(abs(centre) * 100) + 7 * i).uniform(-1, 1) * 0.06
        box(col, 'merlon', a, c, PI_, OZ, SILL - 0.05, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
        if (c - a) > 2.0 and not (s0 or s1):
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, PI_ - 0.2, OZ + 0.2, 16.15, 16.6, 'parapet')
def mitre_cut(CUT, i):
    if i > 0:
        t = TT[i - 1]; q = [(-90.0, -60.0), (-60.0 * t, -60.0), (60.0 * t, 60.0), (-90.0, 60.0)]; prism(CUT, 'onglet0', 'Z', q, -50.0, 50.0, 'x', cap='x')
    if i < NP - 1:
        t = TT[i]; L = LEN[i]; q = [(L + 60.0 * t, -60.0), (L + 90.0, -60.0), (L + 90.0, 60.0), (L - 60.0 * t, 60.0)]; prism(CUT, 'onglet1', 'Z', q, -50.0, 50.0, 'x', cap='x')
def drop_mitre(me, i):
    bm = bmesh.new(); bm.from_mesh(me); kill = []
    for f in bm.faces:
        for on in ([lambda v: abs(v.co.x - v.co.y * TT[i - 1]) < 2e-4] if i > 0 else []) + ([lambda v: abs(v.co.x - (LEN[i] - v.co.y * TT[i])) < 2e-4] if i < NP - 1 else []):
            if all(on(v) for v in f.verts): kill.append(f); break
    n = len(kill); bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free(); return n
def part(name, i, build, terre=False):
    """one pan of one piece, built, cut and finished in the frame of the pan; returns (stone, walkway, ground) bmeshes moved to the building frame"""
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', LEN[i] / 2 - 0.2, LEN[i] / 2 + 0.2, -2.0, -1.6, 12.0, 12.4, 'x')
    me = G.boolean(body, ADD, CUT); nk = drop_mitre(me, i)
    bm, bw, info = K.finish(me, decor); bs = bmesh.new()
    if terre and len(bw.faces):          # as cit_mur.py: ground = walk faces behind the stone platform, top faces only; no stone beyond the court face
        bs = bw.copy()
        bmesh.ops.delete(bs, geom=[f for f in bs.faces if f.calc_center_median().y > PLE], context='FACES')
        bmesh.ops.delete(bw, geom=[f for f in bw.faces if f.calc_center_median().y <= PLE], context='FACES')
        bmesh.ops.delete(bs, geom=[f for f in bs.faces if f.normal.z < 0.3], context='FACES')
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < CI - 0.02], context='FACES')
        for b_ in (bs, bm): bmesh.ops.delete(b_, geom=[v for v in b_.verts if not v.link_faces], context='VERTS')
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, 'pan', i, info, 'faces d onglet retirees', nk, 'sol', len(bs.faces))
    for b_ in (bm, bw, bs): b_.transform(MAT[i])
    return bm, bw, bs
def join(name, parts):
    col = bpy.data.collections.new(name); ROOT.children.link(col); out = []
    for k, suf, mat in ((0, '_pierre', MP), (1, '_chemin', MC_), (2, '_sol', MC_)):
        tot = bmesh.new()
        for pr in parts:
            if len(pr[k].faces) == 0: continue
            m_ = bpy.data.meshes.new('t'); pr[k].to_mesh(m_); tot.from_mesh(m_); bpy.data.meshes.remove(m_)
        if len(tot.faces):
            bmesh.ops.remove_doubles(tot, verts=tot.verts, dist=1e-4); out.append(K.to_object(tot, name + suf, col, [mat]))
    print(name, 'pierre', K.cg.stats(out[0].data)); return out
def b01(i):
    def b(tmp, ADD, CUT):
        c0, c1 = i > 0, i < NP - 1
        a = -MRG if c0 else EB; e = LEN[i] + MRG if c1 else LEN[i] - EB
        wall = [(OZ + TB, FOUND), (OZ + TB, 0.0), (OZ, ZC), (OZ, WY), (PL, WY), (PL, GY), (CI, GY), (CI, FOUND)]
        body = prism(tmp, 'mur', 'X', wall, a, e, ['fond', 'courtine', 'courtine', 'walk', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
        low = [(OZ + TB, FOUND), (OZ + TB, 0.0), (OZ, ZC), (OZ, 11.0), (CI, 11.0), (CI, FOUND)]
        ends = ([(0.0, EB + 0.05)] if not c0 else []) + ([(LEN[i] - EB - 0.05, LEN[i])] if not c1 else [])
        for xa, xb in ends:
            prism(ADD, 'bout_bas', 'X', low, xa, xb, ['fond', 'courtine', 'courtine', 'dessus', 'courtine', 'x'], cap='courtine')
            prism(ADD, 'bout_haut', 'X', [(-3.0, 10.95), (-3.0, WY), (PL, WY), (PL, GY), (CI, GY), (CI, 10.95)], xa, xb, ['courtine', 'walk', 'courtine', 'walk', 'courtine', 'x'], cap='courtine')
        NR = TERRE.get('rampe_segments', 4); ts = [k / NR for k in range(NR + 1)]; s_ = lambda t: (1 - math.cos(math.pi * t)) / 2
        top = [(CI + (0.05 if t == 0 else -ZR * t), GY - CH * s_(t)) for t in ts]; bot = [(y, z - 0.6) for y, z in top[::-1]]
        prism(ADD, 'rampe', 'X', top + bot, -MRG if c0 else 0.0, LEN[i] + MRG if c1 else LEN[i], ['walk'] * NR + ['x'] + ['x'] * NR + ['x'], cap='walk')
        merlons(ADD, CUT, i, a if c0 else EB, e if c1 else LEN[i] - EB, c0, c1)
        mitre_cut(CUT, i)
        def decor(bm):
            f0 = lambda ya, yb: min(xs(i, ya), xs(i, yb)); f1 = lambda ya, yb: max(xe(i, ya), xe(i, yb))
            g0 = lambda ya, yb: max(xs(i, ya), xs(i, yb)); g1 = lambda ya, yb: min(xe(i, ya), xe(i, yb))      # concave side (court): the coping stops at the mitre
            return [('corniche', open_box(bm, f0(OZ, OZ + 0.15), f1(OZ, OZ + 0.15), OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False)),
                    ('chaperon_soutenement', open_box(bm, g0(PL - 0.12, PL), g1(PL - 0.12, PL), PL - 0.12, PL, WY - 0.15, WY, 'corniche', back='y1', ends=False))]
        return body, decor
    return b
def bout(i, x0, x1):
    def b(tmp, ADD, CUT):
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        merlons(ADD, CUT, i, x0, x1)
        return body, (lambda bm: [])
    return b
P1 = join('piece01', [part('piece01', i, b01(i), terre=True) for i in range(NP)])
PA = join(END0, [part(END0, 0, bout(0, 0.0, EB))]); PB = join(END1, [part(END1, NP - 1, bout(NP - 1, LEN[-1] - EB, LEN[-1]))])
# corner chain on the battered salient edge(s): P9 bands of 10.08 m (as cit_lib.chains), each band a quad on the batter of one pan, 1.2 m wide, 12 mm proud
def chaine(WCH=1.2, EPS=0.012):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); n = 0
    yb = lambda z: OZ + TB * (1.0 - z / ZC)          # outer face of the batter at height z (pan frame, y > 0 outside)
    for i in range(NP - 1):
        if TH[i] > 0: continue          # only salient corners (turn towards the court)
        for side, (j, sg) in enumerate(((i, -1.0), (i + 1, +1.0))):          # pan i: band from the edge back (-x); pan i+1: forward (+x)
            nrm = Vector((0.0, 1.0, TB / ZC)).normalized(); z = 0.0
            while z < ZC - 1e-6:
                k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, ZC); var = (k + side) % 2; q = []
                for zz, w in ((z, 0.0), (z, WCH), (z1, WCH), (z1, 0.0)):
                    y = yb(zz); x = (xe(j, y) if sg < 0 else xs(j, y)) + sg * w
                    p = MAT[j] @ (Vector((x, y, zz)) + nrm * EPS); q.append((p, w))
                f = bm.faces.new([bm.verts.new(p) for p, _ in q]); f.normal_update()
                out = (MAT[j].to_3x3() @ nrm)
                if f.normal.dot(out) < 0: f.normal_flip()
                for l in f.loops:
                    p = l.vert.co; w = next(w_ for p_, w_ in q if (p_ - p).length < 1e-6); t = w / WCH
                    px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if side == 0 else 3968 + 120 * t
                    l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
                n += 1; z = z1
    me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); bm.free(); me.materials.append(MP)
    oc = bpy.data.objects.new('piece01_chaine', me); bpy.data.collections['piece01'].objects.link(oc); return n
print('chaine: faces', chaine())
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02', 'piece03'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

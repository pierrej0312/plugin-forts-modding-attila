# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, the two solid blocks m12 and massif (KIT=citadel_m12 / citadel_massif). LOD 0. One state, indestructible (author, 13 Dec 2026:
'Massif : Indestructible', 'm12 : Indestructible', 'Pars de la forme ebauche').
Shape read in the DRAFT of 29 Nov (models and tech in /root/w/cit/destr/final): a solid block level with the walkways (15 m); on its free faces a parapet of 0.7 m
with merlons of 3 m and crenels of 1 m; a battered base on the faces that had one in the draft; on one face a door at ground level (passage of 2.4 m under a
pointed arch, in a porch that stands 1.3 m out), which the tech file links by teleport to a landing at 11.4 m inside the block, lit by two pointed windows; from
the landing a flight of 12 steps climbs to the terrace through a well of 5.0 x 1.6 m.
Usual details of the citadel added: string course at 2.5 m on the battered faces, cornice under the parapets and under the kerb, archivolts, corner chains
(m12), kerb on the face that has no parapet (massif, court side), a blind pointed bay where the draft had one (massif, south face).
Footprint: the faces of the draft model, kept, except
- m12: the south-east corner gives way to the north tower of gate p1 rebuilt (its west face is at world x 77.05, the block stopped at 78.25);
- massif: the north face starts on the south-east face of t6 rebuilt (the draft started it 1.3 m inside the tower).
Pieces: piece01 = the block. massif keeps the three joint tiles of the draft: piece02 (end of the north face, towards m10), piece03 (end of the west face,
towards p2), piece04 (flat tile against t6).
Frame: the DRAFT frame (world - pose, no rotation). Blender frame: X = -x, Y = -z, Z = y.
Every face is built in its own frame ("pan": x along the face, counter-clockwise, y towards the inside, face at y = 0) and moved into place.
usage: KIT=citadel_m12 python cit_bloc.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix, Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
NAME = os.environ['KIT'].split('_', 1)[1]
WY, FOUND, SILL, MTOP, CAPH, CAPO, PT = 15.0, -18.0, 16.0, 16.8, 0.14, 0.04, 0.7
TAL = [(FOUND, 1.9), (0.0, 1.9), (2.5, 0.0)]          # battered base of the kit walls
def _x(p, d, q, e):          # intersection of the lines p + s d and q + u e
    den = d[0] * e[1] - d[1] * e[0]; s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den; return (p[0] + s * d[0], p[1] + s * d[1])
SPEC = dict(
    m12=dict(pose=(67.5, -12.5),
        # 15 Dec (author: "ne modifie pas p1 ... modifier plutot m12", then "Reculer la face de m12"): the court face goes back 2.0 m, from z -14.85 to z -12.85 = the end face of gate p1,
        # so the rear kerb of p1 ends at the corner where the parapet of m12 starts (an L, no kerb stub between the two walkways). S1 slides along the line S1-HX.
        # The tab Pa-Pb-Pc (0.30 x 0.75 m, in m1) carries the end of the parapet against the end of the kerb of p1 (x 78.25 to 78.55). Before: S1=(57.51, -14.85), Pa=(78.25, -12.85), Pb=(78.75, -12.85), Pc=(78.75, -14.85)
        V=dict(S1=(56.356, -12.85), HX=(52.95, -6.95), N1=(57.51, 0.95), N2=(70.824, 7.607), T1=(77.60, -8.17), M1=(78.25, -7.84), Pa=(78.25, -12.10), Pb=(78.55, -12.10), Pc=(78.55, -12.85)),
        order=['S1', 'HX', 'N1', 'N2', 'T1', 'M1', 'Pa', 'Pb', 'Pc'],
        faces={'S1-HX': dict(par=1, talus=1, cc=(55.26, -10.953)), 'HX-N1': dict(par=1, talus=1, cc=(55.2, -3.053)), 'N1-N2': dict(par=1, talus=1, cc=(61.53, 2.96)),
               'Pc-S1': dict(par=1, cc=(69.75, -12.85))},
        door=dict(face='Pc-S1', at=(70.43, -12.85), towards=(-1.0, 0.0), d0=0.6, style='kit', w0=4.95), bays=[], tiles=[], chains=['S1', 'HX']),
    massif=dict(pose=(15.5, -4.0),
        V=dict(A=(-7.3765, -3.917), XN=(2.632, 14.240), C=(17.32, 21.03), D=(21.14, 12.77), E=(19.566, -20.519), F=(10.176, -20.079), G=(10.49, -13.59), H=(4.870, -12.259)),          # 15 Dec evening: H was (2.39, -10.57); the south-west face H-A is lengthened by 3.0 m in its own plane so that the mouth of the gate (9 m, 26 degrees off its normal) fits between t6 and the corner
        order=['A', 'XN', 'C', 'D', 'E', 'F', 'G', 'H'],
        faces={'XN-C': dict(par=1, talus=1, cc=(7.925, 15.91)), 'D-E': dict(kerb=1, kerb_end1=0.05), 'F-G': dict(par=1, talus=1, cc=(10.44, -15.1)), 'G-H': dict(par=1, talus=1, cc=(7.68, -12.92)),
               'H-A': dict(par=1, talus=1, cc=(1.068, -9.670))},          # crenels 2 m each side of the gate axis: a merlon stands behind the brattice
        door=dict(face='D-E', at=(19.899, -13.50), towards=(0.0, 1.0), d0=0.43, style='kit'), bays=[dict(face='G-H', at=(7.68, -12.92))],          # 15 Dec evening (author's sketch): the teleport doors and their wells go south (they were at (20.245, -6.17)), the gate takes the body
        gate=dict(west='H-A', p0=(-0.710, -8.459), ang=26.0, half=4.5, spring=7.0),          # open passage as wide as gate p2 (9 m, drop arch); springing 7.0 m (p2: 8.5 for its leaves) so that the crown (12.32 m) and its archivolt stay under the corbels of the brattice (13.4 m), straight from the south-west face to the court face; p0 = its axis on the west face (6.75 m from H), ang = its direction (degrees north of east)
       
        tiles=[dict(name='piece02', kind='bout', face='XN-C', end='C'), dict(name='piece03', kind='bout', face='F-G', end='F', off=0.4, len=2.1),
               dict(name='piece04', kind='dalle', face='A-XN', pts=((-0.04, 6.26), (1.25, 8.4)), depth=2.0)], chains=[]))
# JUNCTIONS (author, 13 Dec 23:27, after two faults of mine): a block does not stop on the HARD OUTLINE of its neighbour (that outline is the foot of its
# battered base, up to 2 m outside its faces) nor exactly on its face: each free face runs 1.0 m (0.5 m against p1) INTO the body of the neighbour, with its
# parapet, base, string course and cornice. Faces of the neighbours read in horizontal sections of their models at 1, 8 and 15.6 m (audit_jonctions.py).
# - m12: N2 = the draft point (69.93, 7.16) pushed 1.0 m into t1; south-east corner back on the west face of p1 (x 78.25, as in the draft; lot v39 to v41 had
#   given a strip of 1.2 x 2.0 m to p1 on the strength of its outline: a hole down to the ground) and 0.5 m into p1.
# - massif: A = the draft point (-6.55, -4.48) pushed 1.0 m along the south-west face into t6; XN = the draft point (3.54, 14.66) pushed 1.0 m into t6 (lot v39
#   to v41 started the north face at the outline corner of t6, 1.6 m beyond its body: a bare wall and a gap).
# - massif, 14 Dec: E and F = the draft points (19.59, -20.02) and (10.2, -19.58) pushed 0.5 m into p2 (east and west faces of the neck), because p2 is
#   posed 0.1 m further south to close the wedge crack with m7 (doc 23v); the end tile piece03 keeps its place and is 0.1 m longer, to stay against the tile of p2 (off=0.4, len=2.1).
# m12, door w0 = 4.95: its door face carries a parapet, so the wells stand behind 4.0 m of free walkway (parapet 0.7 + 4.0 + kerb 0.25) and form an island
S = SPEC[NAME]; PX, PZ = S['pose']
def b(p): return Vector((-(p[0] - PX), -(p[1] - PZ)))          # world -> Blender
def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
ORDER = list(S['order']); P = [b(S['V'][n]) for n in ORDER]
if area(P) < 0: ORDER = ORDER[::-1]; P = P[::-1]
N = len(P)
def fkey(i): return {ORDER[i], ORDER[(i + 1) % N]}
def fattr(i): return next((v for k, v in S['faces'].items() if set(k.split('-')) == fkey(i)), {})
def fidx(name): return next(i for i in range(N) if fkey(i) == set(name.split('-')))
T = [(P[(i + 1) % N] - P[i]).normalized() for i in range(N)]; INN = [Vector((-t.y, t.x)) for t in T]; LEN = [(P[(i + 1) % N] - P[i]).length for i in range(N)]
MAT = [Matrix(((T[i].x, INN[i].x, 0, P[i].x), (T[i].y, INN[i].y, 0, P[i].y), (0, 0, 1, 0), (0, 0, 0, 1))) for i in range(N)]
def loc(i, pb): d = pb - P[i]; return (d.dot(T[i]), d.dot(INN[i]))
TURN = [math.atan2(T[i - 1].x * T[i].y - T[i - 1].y * T[i].x, T[i - 1].dot(T[i])) for i in range(N)]          # at vertex i, > 0 = convex (counter-clockwise polygon)
PAR = [bool(fattr(i).get('par')) for i in range(N)]; TALUS = [bool(fattr(i).get('talus')) for i in range(N)]; KERB = [bool(fattr(i).get('kerb')) for i in range(N)]
def ext(i, end, d, same):
    """lengthening of a strip of depth d (inside) or of a moulding of projection d (outside, d < 0) of face i at its start (end = 0) or end (1), so that it meets the one of the next face"""
    j = (i + 1) % N if end else i; other = (i + 1) % N if end else (i - 1) % N
    if not same[other]: return 0.0
    return -d * math.tan(TURN[j] / 2)
CCX = [loc(i, b(fattr(i)['cc']))[0] if fattr(i).get('cc') else LEN[i] / 2 for i in range(N)]
# joint tiles, in the frame of their face: (name, kind, face, x0, x1, depth)
TILES = []
for t in S['tiles']:
    i = fidx(t['face'])
    if t['kind'] == 'bout': o_ = t.get('off', 0.0); l_ = t.get('len', 2.0); x0, x1 = (LEN[i] - l_ - o_, LEN[i] - o_) if ORDER[(i + 1) % N] == t['end'] else (o_, l_ + o_); dep = 3.2          # off: the face runs that far into the neighbour beyond the tile
    else: x0, x1 = 0.0, (b(t['pts'][1]) - b(t['pts'][0])).length; dep = t['depth']
    TILES.append(dict(name=t['name'], kind=t['kind'], face=i, x0=x0, x1=x1, depth=dep, pts=t.get('pts'), last=ORDER[(i + 1) % N] == t.get('end')))
def tmat(t):
    """frame of a joint tile: the frame of its face (end tile with parapet), or its own frame on the edge given by two world points (flat tile against a
    neighbour: x along that edge, y towards the inside of the block)"""
    if t['kind'] == 'bout': return MAT[t['face']]
    p, q = b(t['pts'][0]), b(t['pts'][1]); cen = sum(P, Vector((0.0, 0.0))) / N
    if Vector((-(q - p).y, (q - p).x)).dot(cen - p) < 0: p, q = q, p
    u = (q - p).normalized(); n = Vector((-u.y, u.x)); return Matrix(((u.x, n.x, 0, p.x), (u.y, n.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1)))
def tcorners(t, y0):
    M = tmat(t); return [tuple((M @ Vector((x, y, 0.0)))[:2]) for x, y in ((t['x0'], y0), (t['x1'], y0), (t['x1'], t['depth']), (t['x0'], t['depth']))]
for t in TILES: t['box'] = tcorners(t, 0.0); t['plat'] = tcorners(t, PT if t['kind'] == 'bout' else 0.0)
def _hid(k): return not PAR[k % N] and not KERB[k % N]
def prange(i):
    """range of the crenellation of piece01 on face i (the 2 m of an end tile carry their own), and the same widened for the cap stones so that none of their
    faces passes through a corner of the block"""
    j = (i + 1) % N; e = []
    for v, far in ((i, (i - 1) % N), (j, j)):
        if PAR[far]: e.append((-PT * math.tan(TURN[v] / 2) if TURN[v] < 0 else 0.0, max(0.0, -PT * math.tan(TURN[v] / 2)) + max(0.0, CAPO * math.tan(TURN[v] / 2)) + 0.013))
        elif _hid(far): sj = PT / math.tan(math.pi - TURN[v]); e.append((0.0, max(0.0, -sj) + 0.05))
        else: e.append((0.0, 0.013))
    x0, x1, c0, c1 = -e[0][0], LEN[i] + e[1][0], -e[0][1], LEN[i] + e[1][1]
    for t in TILES:
        if t['face'] == i and t['kind'] == 'bout':
            if t['last']: x1 = c1 = t['x0']
            else: x0 = c0 = t['x1']
    return x0, x1, c0, c1
DO = S['door']; DI = fidx(DO['face']); XD, _dy = loc(DI, b(DO['at'])); tw = Vector((-DO['towards'][0], -DO['towards'][1])); SG = 1 if tw.dot(T[DI]) > 0 else -1; D0 = DO['d0']
print('door: face', DO['face'], 'x', round(XD, 3), 'distance to the face', round(_dy, 3), 'stairs towards', '+x' if SG > 0 else '-x', '| face lengths', {'-'.join(sorted(fkey(i))): round(LEN[i], 2) for i in range(N)})
STYLE = DO.get('style', 'ebauche')         # 'ebauche': one door with porch, landing at 11.4 m, one well (m12). 'kit': two doors and two wells as on jerusalem_fort_straight_stairs_door (massif, author 13 Dec 23:01)
# Building frame F = the frame of the door face (x along it, y towards the inside): the block is built there and turned into place AFTER the booleans, so the
# doors, corridors, wells and kerbs are along the axes and their shared planes are exact, as on the kit wall. The other faces are oblique in F as they were before.
PF = [Vector(loc(DI, p)) for p in P]; PF[DI] = Vector((0.0, 0.0)); PF[(DI + 1) % N] = Vector((LEN[DI], 0.0))
TF = [(PF[(i + 1) % N] - PF[i]).normalized() for i in range(N)]; TF[DI] = Vector((1.0, 0.0)); INF = [Vector((-t.y, t.x)) for t in TF]
MATF = [Matrix(((TF[i].x, INF[i].x, 0, PF[i].x), (TF[i].y, INF[i].y, 0, PF[i].y), (0, 0, 1, 0), (0, 0, 0, 1))) for i in range(N)]; MATF[DI] = Matrix.Identity(4)
Y0D, DHS, DXS = 0.03, 2.0, (-1.35, 1.35); W0 = DO.get('w0', 0.75); W1 = W0 + 1.3; ILE = 'w0' in DO; KE0 = W0 - 0.25 if ILE else 0.28; HOLE = (KE0, W1 + 0.25) if ILE else (-1.0, W1 + 0.25)          # kit doors: floor, springing above it, axes from the common axis; wells: 1.3 m wide, 0.75 m behind the face
SLOT0 = max(D0, PT)                       # the well never bites into the parapet (m12: the draft put it 0.1 m under the parapet)
U0, GO, NST, RISE = 3.55, 5.0 / 12, 12, 0.3
GT = S.get('gate'); GATE = None
if GT:
    GH, GSP = GT['half'], GT['spring']; IW = fidx(GT['west']); gp = b(GT['p0']); gu = Vector((-math.cos(math.radians(GT['ang'])), -math.sin(math.radians(GT['ang'])))); gx = Vector((gu.y, -gu.x))
    MG = Matrix(((gx.x, gu.x, 0, gp.x), (gx.y, gu.y, 0, gp.y), (0, 0, 1, 0), (0, 0, 0, 1)))          # tunnel frame (x across, y along the axis, origin on the west face) -> Blender
    XW = loc(IW, gp)[0]; KW = 1.0 / abs(gx.dot(T[IW])); GL = -loc(DI, gp)[1] / gu.dot(INN[DI]); XC = loc(DI, gp + GL * gu)[0]; KC = 1.0 / abs(gx.dot(T[DI]))          # mouths in the frames of their faces: centre, stretch of the profile (1 / cos of the obliquity)
    assert abs(loc(IW, gp)[1]) < 0.02, loc(IW, gp); GATE = dict(p0=tuple(gp), u=tuple(gu), half=GH, spring=GSP, length=GL, west=IW, xw=XW, kw=KW, xc=XC, kc=KC)
    print('gate: west face', GT['west'], 'x', round(XW, 2), 'of', round(LEN[IW], 2), 'mouth', round(2 * GH * KW, 2), '| court face x', round(XC, 2), 'of', round(LEN[DI], 2), 'mouth', round(2 * GH * KC, 2), '| length', round(GL, 2), '| stairs door x', round(XD, 2))
# footprint for the tech file: the faces, the foot of the battered base, the porch
OUTL = []
for i in range(N):
    j = (i - 1) % N; oa, ob = (1.9 if TALUS[j] else 0.0), (1.9 if TALUS[i] else 0.0); na, nb = -INN[j], -INN[i]
    if oa == ob: OUTL.append(P[i] + oa * (na + nb) / (1.0 + na.dot(nb)) if oa else P[i].copy())
    else: OUTL += [P[i] + oa * na, P[i] + ob * nb]
    if i == DI and STYLE == 'ebauche': OUTL += [P[i] + T[i] * (XD - 2.42), P[i] + T[i] * (XD - 2.42) - INN[i] * 1.42, P[i] + T[i] * (XD + 2.42) - INN[i] * 1.42, P[i] + T[i] * (XD + 2.42)]
json.dump(dict(name=NAME, pose=S['pose'], order=ORDER, world=[S['V'][n] for n in ORDER], poly=[tuple(p) for p in P], T=[tuple(t) for t in T], INN=[tuple(t) for t in INN], LEN=LEN,
               par=PAR, talus=TALUS, kerb=KERB, prange=[prange(i) for i in range(N)], gate=GATE, door=dict(face=DI, x=XD, sg=SG, d0=D0, slot0=SLOT0, u0=U0, going=GO, steps=NST, rise=RISE, style=STYLE, y0=Y0D, dxs=DXS, w0=W0, w1=W1, hole=HOLE),
               outline=[tuple(p) for p in OUTL], tiles=TILES), open(f'{CF.W}/citadel_{NAME}_geo.json', 'w'))
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC_ = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def moved(cols, M, fn):
    """runs fn (which adds objects to the collections, built in the frame of a face) and moves what it added by M"""
    before = {o for c in cols for o in c.objects}; fn()
    for c in cols:
        for o in c.objects:
            if o not in before: o.data.transform(M); o.data.update()
ZT = MTOP - CAPH + 0.01                   # top of the merlon stone, under its cap
def spans(x0, x1, cc, solid):
    cuts = sorted((cc + 4 * k - 0.5, cc + 4 * k + 0.5) for k in range(-20, 21)); sp = []; cr = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a < x0 + solid[0] or c > x1 - solid[1]: continue          # no crenel near a corner
        if a > x: sp.append((x, min(a, x1)))
        x = max(x, c); cr.append((a, c))
    if x < x1: sp.append((x, x1))
    return sp, cr
def crenels(col, cut, x0, x1, cc, solid, c0, c1):
    """crenellation of a face of the block. The block itself rises to the top of the merlons with its faces in one piece (see b01); here the crenels are cut
    through, the cap stones are added (they overhang: no face in the plane of a face of the block) and the loops are cut."""
    sp, cr = spans(x0, x1, cc, solid)
    for a, c in cr: box(cut, 'creneau', a, c, -0.3, PT + 0.3, SILL, 18.0, 'parapet')
    for a, c in sp:
        box(col, 'chaperon', c0 if a <= x0 + 1e-6 else a - CAPO, c1 if c >= x1 - 1e-6 else c + CAPO, -CAPO, PT + CAPO, ZT - 0.01, MTOP, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, -0.2, PT + 0.2, 16.15, 16.6, 'parapet')
def merlons(col, cut, x0, x1, cc, solid=(0.0, 0.0)):
    """parapet of a joint tile (built square in the frame of its face, turned after the booleans): one crenellated profile (x, z) pushed through the 0.7 m"""
    sp, cr = spans(x0, x1, cc, solid); zb = WY - 0.05; top = []
    for a, c in sp:
        top += [(a, SILL), (a, ZT)] if a > x0 + 1e-6 else [(x0, ZT)]
        top += [(c, ZT)] + ([(c, SILL)] if c < x1 - 1e-6 else [])
    if top[0][0] > x0 + 1e-6: top = [(x0, SILL)] + top
    if top[-1][0] < x1 - 1e-6: top = top + [(x1, SILL)]
    prism(col, 'parapet', 'Y', [(x0, zb)] + top + [(x1, zb)], 0.0, PT, 'parapet', cap='parapet')
    for a, c in sp:
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), -CAPO, PT + CAPO, ZT - 0.01, MTOP, 'parapet')
        if (c - a) > 2.0:
            xm = (a + c) / 2; box(cut, 'archere', xm - 0.06, xm + 0.06, -0.2, PT + 0.2, 16.15, 16.6, 'parapet')
def boolean3(body, ADD, CUT, LATE):
    """union of ADD, difference of CUT, then union of LATE (what must stand on a surface made by a cut: the kerbs of the wells on the terrace)"""
    for nm, col, op in [('union', ADD, 'UNION'), ('diff', CUT, 'DIFFERENCE')] + ([('tard', LATE, 'UNION')] if LATE.objects else []):
        m = body.modifiers.new(nm, 'BOOLEAN'); m.operation = op; m.operand_type = 'COLLECTION'; m.collection = col; m.solver = 'EXACT'
        try: m.material_mode = 'INDEX'
        except Exception: pass
    return bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def piece(name, build, M=None):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); LATE = bpy.data.collections.new('late_' + name)
    for c in (ADD, CUT, LATE): tmp.children.link(c)
    body, decor = build(tmp, ADD, CUT, LATE)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    if not ADD.objects:          # the boolean needs one object in the collection: a 10 cm cube INSIDE the body (it was at 600 m and stayed in the model: bastion piece02, found on 13 Dec)
        from mathutils import Vector as _V; c = sum((_V(v.co) for v in body.data.vertices), _V()) / len(body.data.vertices); box(ADD, 'rien', c.x - 0.05, c.x + 0.05, c.y - 0.05, c.y + 0.05, c.z - 0.05, c.z + 0.05, 'x')
    me = boolean3(body, ADD, CUT, LATE)
    if os.environ.get('NM'):
        t = bmesh.new(); t.from_mesh(me); bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-4)
        for e in t.edges:
            if len(e.link_faces) != 2: print('   NM', name, len(e.link_faces), [tuple(round(c, 2) for c in v.co) for v in e.verts])
        t.free()
    if M is not None: me.transform(M); me.update()          # a piece built square in the frame of a face, turned after the booleans
    bm, bw, info = K.finish(me, decor)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC_]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, LATE, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def sill(o, role='dessus'):
    for p in o.data.polygons:
        if p.normal.z < -0.9: p.material_index = RI[role]
    return o
def door(ADD, CUT):
    box(ADD, 'porche', XD - 2.3, XD + 2.3, -1.3, 0.02, FOUND, 5.7, 'bossage'); box(ADD, 'porche_chape', XD - 2.42, XD + 2.42, -1.42, 0.02, 5.7, 6.0, 'parapet')
    G.arch_cut(CUT, 'porte', XD - 1.2, XD + 1.2, 2.9, -0.5, -1.5, 2.6, G.arch_points(XD - 1.2, XD + 1.2, 2.9, 12), 'bossage', 'noir')
    xa, xb = sorted((XD - SG * 3.45, XD + SG * U0)); sill(box(CUT, 'palier', xa, xb, D0 - 0.15, D0 + 2.2, 11.4, 14.5, 'bossage'), 'walk')
    t1 = 11.4 + RISE / 2; Q = [(U0 - 0.05, t1), (U0 + GO, t1)]; R = ['walk']          # the first riser is the end wall of the landing: no face of the well lies in the plane of its floor
    for k in range(2, NST + 1):
        t = 11.4 + RISE * k - RISE / 2; Q += [(U0 + (k - 1) * GO, t), (U0 + k * GO, t)]; R += ['bossage', 'walk']
    Q += [(U0 + NST * GO, 15.3), (U0 - 0.05, 15.3)]; R += ['bossage', 'x', 'bossage']; assert len(Q) == len(R)
    prism(CUT, 'tremie', 'Y', [(XD + SG * u, z) for u, z in Q], SLOT0, D0 + 1.6, R, cap='bossage')
    for c in (-1.52, 1.52):
        a, e = XD + c - 0.8, XD + c + 0.8; sill(G.arch_cut(CUT, 'fenetre', a, e, 13.0, 12.4, -0.1, D0 - 0.1, G.arch_points(a, e, 13.0, 8), 'bossage', 'x'))
def door_kit(ADD, CUT, LATE):
    """the two doors and the two stair wells of jerusalem_fort_straight_stairs_door (straight2.py, validated by the author on the kit; layout of the vanilla
    eastern_fort_straight_with_doors_a), same dimensions, at ground level: doors of 2.0 m, 2.7 m apart, wall of 1.0 m, 1 m of floor, then a straight
    flight that climbs into the block and fades into the dark; on the terrace two wells parallel to the edge, back to back, 0.75 m behind the face, kerbs
    on their long sides and on the bridge between them."""
    for dx in DXS:
        a, e = XD + dx - 1.0, XD + dx + 1.0
        dc = G.arch_cut(CUT, 'couloir', a, e, Y0D + DHS, Y0D, -0.3, 1.0, G.drop_arch(a, e, Y0D + DHS, 12, 0.6), 'courtine', 'x')
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < Y0D + 0.5: p.material_index = RI['walk']
        Pv = [(0.95, Y0D), (2.0, Y0D)]; Rv = ['walk']
        for k in range(10):
            yy = 2.0 + 0.3 * k; Pv += [(yy, Y0D + 0.2 * (k + 1)), (yy + 0.3, Y0D + 0.2 * (k + 1))]; Rv += ['courtine', 'walk' if k < 6 else 'noir']
        Pv += [(5.0, Y0D + 5.2), (0.95, Y0D + 4.0)]; Rv += ['noir', 'noir', 'noir']
        prism(CUT, 'volee_porte', 'X', Pv, a, e, Rv, cap='courtine')
    for sg in (1, -1):
        Q = [(-2.85, 15.4), (-2.85, 14.8)]; R = ['courtine']
        for k in range(9):
            u = -2.85 + 0.3 * (k + 1); Q += [(u, 14.8 - 0.2 * k), (u, 14.8 - 0.2 * (k + 1))]; R += ['walk' if u <= -0.5 else 'noir', 'courtine']
        Q += [(1.51, 13.0), (1.51, 14.65), (-0.55, 14.65), (-0.55, 15.4)]; R += ['noir', 'noir', 'dessus', 'courtine', 'x']; assert len(Q) == len(R)
        prism(CUT, 'tremie', 'Y', [(XD + sg * u, z) for u, z in Q], W0, W1, R, cap='courtine')
        xa, xb = sorted((XD - sg * 2.85, XD - sg * 0.55))
        for ya, yb in ((KE0, W0), (W1, W1 + 0.25)): box(LATE, 'margelle', xa, xb, ya, yb, WY - 0.05, 15.2, 'parapet')
        xe, xf = sorted((XD - sg * 0.55, XD - sg * 0.30)); box(LATE, 'margelle', xe, xf, KE0, W1 + 0.25, WY - 0.05, 15.2, 'parapet')
def b01(tmp, ADD, CUT, LATE):
    # the block rises to the top of the merlons: every outer face is ONE plane from the foundations up (stone below 15 m, parapet above). The terrace is then
    # cut out of it, 0.7 m behind the faces that carry a parapet, 0.3 m behind the kerb, and past the hidden faces. First version: parapets added on top of a
    # block of 15 m; on the faces that are not along an axis their outer face was only nearly in the plane of the face of the block and the booleans left open
    # or triple edges (m12 face N1-N2, massif faces XN-C and H-A).
    bm = bmesh.new(); ring = [[bm.verts.new((p.x, p.y, z)) for p in PF] for z in (FOUND, WY, ZT)]
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((ring[0][i], ring[0][j], ring[1][j], ring[1][i])).material_index = RI['courtine']
        bm.faces.new((ring[1][i], ring[1][j], ring[2][j], ring[2][i])).material_index = RI['parapet']
    bm.faces.new(ring[0][::-1]).material_index = RI['courtine']; bm.faces.new(ring[2]).material_index = RI['parapet']
    body = G.new_obj('bloc', bm, tmp)
    OFF = [PT if PAR[i] else 0.3 if KERB[i] else -0.5 for i in range(N)]; IN = []
    for i in range(N):
        j = (i - 1) % N; q = _x(PF[j] + OFF[j] * INF[j], TF[j], PF[i] + OFF[i] * INF[i], TF[i]); IN.append((q[0], q[1]))
    assert area(IN) > 0, 'terrace polygon turned inside out'
    sill(prism(CUT, 'terrasse', 'Z', IN, WY, 18.0, 'parapet', cap='parapet'), 'walk')
    AC = [ADD, CUT]
    # battered base: one strip per run of consecutive battered faces (outside on the right of the polyline), mitred at the corners, square at its two ends
    runs = []; st = next((i for i in range(N) if TALUS[i] and not TALUS[i - 1]), None)
    if st is not None:
        i = st
        for _ in range(N):
            if TALUS[i]:
                if runs and runs[-1][-1] == i: runs[-1].append((i + 1) % N)
                else: runs.append([i, (i + 1) % N])
            i = (i + 1) % N
    for r in runs: C.strip(ADD, [tuple(PF[i]) for i in r], TAL, 'fond'); print('battered base along', [ORDER[i] for i in r])
    for i in range(N):
        if PAR[i]:
            x0, x1, c0, c1 = prange(i); so = (1.5, 1.5)
            moved(AC, MATF[i], lambda: crenels(ADD, CUT, x0, x1, CCX[i], so, c0, c1))
        if KERB[i]: moved(AC, MATF[i], lambda: box(CUT, 'rebord_dessus', -1.0, LEN[i] + 1.0, -0.5, 0.8, 15.2, 18.0, 'parapet'))
        if KERB[i] and fattr(i).get('kerb_end1') is not None:          # 15 Dec (author: kerbs continuous, L at the corners, no stub and no hole): the kerb stops where the kerb of the neighbour meets it; without this its tip ran 0.5 m across the neighbour's walkway (massif / m10). kerb_end1 = where it stops, measured from the END vertex of the face (local x = LEN)
            c1 = LEN[i] + fattr(i)['kerb_end1']; moved(AC, MATF[i], lambda: sill(box(CUT, 'rebord_bout', c1, LEN[i] + 2.0, -0.5, 0.45, WY, 18.0, 'parapet'), 'walk'))
    if STYLE == 'kit': door_kit(ADD, CUT, LATE)
    else: door(ADD, CUT)
    if GT:
        VA = G.drop_arch(-GH, GH, GSP, 16, 0.6); MGF = MAT[DI].inverted() @ MG
        moved(AC, MGF, lambda: G.arch_cut(CUT, 'tunnel', -GH, GH, GSP, -2.5, -8.0, GL + 6.0, VA, 'courtine', 'x'))          # as on p1 / p2: jambs down to -2.5 m, no floor (the ground)
        for sg in (1, -1):          # walled-up twin windows of the court face, one each side of the passage (gate p2: relieving arch 0.12 m deep, two lights 0.3 m deep)
            xg = XC + sg * (GH * KC + 2.05); a_, b_ = xg - 1.15, xg + 1.15; G.arch_cut(CUT, 'baie_geminee', a_, b_, 10.4, 8.8, -0.1, 0.12, G.drop_arch(a_, b_, 10.4, 10, 0.6), 'courtine', 'courtine')
            for o_ in (-0.55, 0.55):
                a_, b_ = xg + o_ - 0.375, xg + o_ + 0.375; G.arch_cut(CUT, 'jour_emmure', a_, b_, 10.0, 8.8, -0.1, 0.3, G.drop_arch(a_, b_, 10.0, 8, 0.6), 'courtine', 'courtine')
        def bret():          # brattice of gate p2 (body, roof, 3 corbels, 3 blackened loops) over the west mouth, 2.7 m wide so that it stays inside its merlon (3.0 m)
            w = 2.7; x0, x1 = -w / 2, w / 2; yo = 1.2; B0, B1 = 14.4, 16.4
            box(ADD, 'breteche', x0, x1, -0.02, yo, B0, B1, 'bossage')
            prism(ADD, 'toit_breteche', 'X', [(yo + 0.12, B1 - 0.02), (yo + 0.12, B1 + 0.2), (-0.02, B1 + 0.7), (-0.02, B1 - 0.02)], x0 - 0.12, x1 + 0.12, ['corniche', 'dessus', 'corniche', 'dessus'], cap='corniche')
            for k in range(3):
                xk = x0 + 0.2 + (w - 0.4) * k / 2; prism(ADD, 'console_b', 'X', [(-0.02, B0 - 1.0), (yo - 0.05, B0 - 0.18), (yo - 0.05, B0 + 0.02), (-0.02, B0 + 0.02)], xk - 0.16, xk + 0.16, 'corniche')
            for k in range(3):
                xs = x0 + w * (k + 1) / 4; box(CUT, 'meurtriere_b', xs - 0.07, xs + 0.07, yo - 0.35, yo + 0.1, B0 + 0.5, B1 - 0.4, 'noir')
        moved(AC, MATF[IW] @ Matrix.Translation((XW, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'), bret)          # frame turned half a turn: +y = outside
    BAYS = []
    for y in S['bays']:
        i = fidx(y['face']); xc = loc(i, b(y['at']))[0]; BAYS.append((i, xc))
        moved(AC, MATF[i], lambda: sill(G.arch_cut(CUT, 'niche', xc - 1.5, xc + 1.5, 5.4, 2.9, -0.05, 0.6, G.arch_points(xc - 1.5, xc + 1.5, 5.4, 12), 'courtine', 'courtine')))
    for t in TILES:          # seats of the joint tiles
        x0, x1 = t['x0'], t['x1']; i = t['face']
        if t['kind'] == 'bout': x0, x1 = (x0, x1 + 1.0) if t['last'] else (x0 - 1.0, x1)
        moved(AC, MAT[DI].inverted() @ tmat(t), lambda: box(CUT, 'siege_' + t['name'], x0, x1, -3.0 if t['kind'] == 'bout' else -0.7, t['depth'], 11.0, 18.0, 'dessus'))
    def decor(bm):
        D = []
        def add(nom, fs, M):
            for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
            D.append((nom, fs))
        def ring(i, a, e, s, zb, w, y):
            ap = [(a, zb)] + G.arch_points(a, e, s, 12) + [(e, zb)]; op = [(a - w, zb)] + G.arch_points(a - w, e + w, s, 12) + [(e + w, zb)]
            add('archivolte_arcade', K.anneau(bm, ap, op, lambda p, d: (p[0], d, p[1]), y, y - 0.06), MAT[i])
        for i in range(N):
            if TALUS[i] and GT and i == IW:          # the string course stops each side of the gate, with an end face
                for xa, xb, e_ in ((-ext(i, 0, -0.12, TALUS), XW - GH * KW, 1), (XW + GH * KW, LEN[i] + ext(i, 1, -0.12, TALUS), 0)):
                    fs = open_box(bm, xa, xb, -0.12, 0.0, 2.5, 2.8, 'cordon', back='y1', ends=False); xe = xb if e_ else xa
                    q = [bm.verts.new(c) for c in ((xe, -0.12, 2.5), (xe, 0.0, 2.5), (xe, 0.0, 2.8), (xe, -0.12, 2.8))]; f = bm.faces.new(q if e_ else q[::-1]); f.material_index = RI['cordon']; add('cordon', fs + [f], MAT[i])
            elif TALUS[i]: add('cordon', open_box(bm, -ext(i, 0, -0.12, TALUS), LEN[i] + ext(i, 1, -0.12, TALUS), -0.12, 0.0, 2.5, 2.8, 'cordon', back='y1', ends=False), MAT[i])
            if PAR[i]: add('corniche', open_box(bm, -ext(i, 0, -0.15, PAR), LEN[i] + ext(i, 1, -0.15, PAR), -0.15, 0.0, 14.75, 15.0, 'corniche', back='y1', ends=False), MAT[i])
            if KERB[i]: add('corniche_ville', open_box(bm, 0.0, LEN[i], -0.15, 0.0, 14.75, 15.0, 'corniche', back='y1', ends=False), MAT[i])
        if STYLE == 'kit':          # as on the kit wall: archivolt of each door, impost between them, relieving arch over both (span 5.0 m, rise 0.8 m)
            fw = 0.3; to3 = lambda p, d: (p[0], d, p[1])
            for dx in DXS:
                a, e = XD + dx - 1.0, XD + dx + 1.0
                inn = [(a, Y0D)] + G.drop_arch(a, e, Y0D + DHS, 12, 0.6) + [(e, Y0D)]; out = [(a - fw, Y0D)] + G.drop_arch(a - fw, e + fw, Y0D + DHS, 12, 0.6) + [(e + fw, Y0D)]
                add('archivolte_porte', K.anneau(bm, inn, out, to3, 0.0, -0.15), MAT[DI])
            add('cordon', open_box(bm, XD + DXS[0] + 1.0 + fw, XD + DXS[1] - 1.0 - fw, -0.1, 0.0, Y0D + DHS - 0.12, Y0D + DHS + 0.12, 'cordon', back='y1', ends=False), MAT[DI])
            S_ = 5.0; f_ = 0.8; R_ = (S_ * S_ / 4 + f_ * f_) / (2 * f_); yc_ = Y0D + DHS + 1.2 + f_ - R_; a0_ = math.asin((S_ / 2) / R_)
            arc = lambda r: [(XD + r * math.sin(-a0_ + 2 * a0_ * i / 14.0), yc_ + r * math.cos(-a0_ + 2 * a0_ * i / 14.0)) for i in range(15)]
            add('arc_decharge', K.anneau(bm, arc(R_), arc(R_ + 0.3), to3, 0.0, -0.05), MAT[DI])
        else:
            ring(DI, XD - 1.2, XD + 1.2, 2.9, 0.0, 0.35, -1.3)
            for c in (-1.52, 1.52): ring(DI, XD + c - 0.8, XD + c + 0.8, 13.0, 12.4, 0.25, 0.0)
            add('cordon', open_box(bm, XD - 3.4, XD + 3.4, -0.14, 0.0, 12.26, 12.4, 'cordon', back='y1'), MAT[DI])
        for i, xc in BAYS: ring(i, xc - 1.5, xc + 1.5, 5.4, 2.9, 0.35, 0.0)
        if GT:          # as on gate p2: archivolt round the arch of each mouth (profile stretched along the oblique face), impost each side at the springing; twin windows: archivolt and sill
            fw = 0.45; to3 = lambda p, d: (p[0], d, p[1])
            for i, xm, km in ((IW, XW, KW), (DI, XC, KC)):
                inn = [(xm + a * km, z) for a, z in [(-GH, GSP - 0.3)] + G.drop_arch(-GH, GH, GSP, 16, 0.6) + [(GH, GSP - 0.3)]]
                out = [(xm + a * km, z) for a, z in [(-GH - fw, GSP - 0.3)] + G.drop_arch(-GH - fw, GH + fw, GSP, 16, 0.6) + [(GH + fw, GSP - 0.3)]]
                add('archivolte_portail', K.anneau(bm, inn, out, to3, 0.0, -0.15), MAT[i])
                for sg in (1, -1):
                    xa, xb = sorted((xm + sg * (GH + fw) * km, xm + sg * ((GH + fw) * km + 1.4))); add('imposte', open_box(bm, xa, xb, -0.14, 0.0, GSP - 0.6, GSP - 0.3, 'cordon', back='y1'), MAT[i])
            for sg in (1, -1):
                xg = XC + sg * (GH * KC + 2.05); a_, b_ = xg - 1.15, xg + 1.15; f_ = 0.2
                inn = [(a_, 8.8)] + G.drop_arch(a_, b_, 10.4, 10, 0.6) + [(b_, 8.8)]; out = [(a_ - f_, 8.8)] + G.drop_arch(a_ - f_, b_ + f_, 10.4, 10, 0.6) + [(b_ + f_, 8.8)]
                add('archivolte_fenetre', K.anneau(bm, inn, out, to3, 0.0, -0.1), MAT[DI]); add('appui', open_box(bm, a_ - f_, b_ + f_, -0.14, 0.0, 8.55, 8.8, 'cordon', back='y1'), MAT[DI])
        return D
    return body, decor
def tile(t):
    def bt(tmp, ADD, CUT, LATE):
        i = t['face']
        body = box(tmp, t['kind'], t['x0'], t['x1'], 0.0, t['depth'], 11.0, WY, 'courtine', top='walk')
        if t['kind'] == 'bout': merlons(ADD, CUT, t['x0'], t['x1'], CCX[i], solid=(0.0, 1.5) if t['last'] else (1.5, 0.0))
        return body, (lambda bm: [])
    return bt
PIECES = ['piece01']; piece('piece01', b01, M=MAT[DI])
if STYLE == 'kit':          # wooden leaves of the two doors, open at 90 degrees against the reveals (kit rule of 5 Dec, as on t1 and t2)
    import kit2_bois as KB
    MB = MC_.copy(); MB.name = 'bois'; _ti = next(n_ for n_ in MB.node_tree.nodes if n_.type == 'TEX_IMAGE')
    _ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
    Bv = KB.Bois()
    for dx in DXS:
        a, e = XD + dx - 1.0, XD + dx + 1.0
        for xa, xb in ((a + 0.01, a + 0.08), (e - 0.08, e - 0.01)):
            Bv.membre('vantail', [(0.12, Y0D + 0.01), (1.10, Y0D + 0.01), (1.10, Y0D + DHS - 0.03), (0.12, Y0D + DHS - 0.03)], xa, xb, (0, 0, 1), 0)
    _bm = Bv.finir(); _bm.transform(MAT[DI]); _ov = K.to_object(_bm, 'piece01_bois_portes', bpy.data.collections['piece01'], [MB]); print('door leaves', K.cg.stats(_ov.data))
for t in TILES: piece(t['name'], tile(t), M=tmat(t)); PIECES.append(t['name'])
def chains(coll_name, corners, WCH=1.2, EPS=0.012):
    """corner chain overlay (P9) at a corner of any angle (same bands as cit_lib.chains, which only knows right angles): corners = [(index of the vertex, zmin, zmax)]"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1')
    def bande(corner, d, n, k_var, z0, zmax):
        gauche = d.dot(Vector((-n.y, n.x))) < 0; z = z0
        while z < zmax - 1e-6:
            k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, zmax); var = (k + k_var) % 2
            o = Vector((corner.x + n.x * EPS, corner.y + n.y * EPS, 0)); a = Vector((d.x, d.y, 0)) * WCH
            q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
            f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
            if f.normal.dot(Vector((n.x, n.y, 0))) < 0: f.normal_flip()
            for l in f.loops:
                p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
                px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
                l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
            z = z1
    for kv, (i, z0, zt) in enumerate(corners): bande(P[i], -T[i - 1], -INN[i - 1], kv, z0, zt); bande(P[i], T[i], -INN[i], kv, z0, zt)
    me = bpy.data.meshes.new(coll_name + '_chaine'); bm.to_mesh(me); n = len(bm.faces); bm.free(); me.materials.append(MA)
    oc = bpy.data.objects.new(coll_name + '_chaine', me); bpy.data.collections[coll_name].objects.link(oc); return n
if S['chains']: print('chains: faces', chains('piece01', [(ORDER.index(n), 2.8, SILL) for n in S['chains']]))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in [CF.COLL] + PIECES: bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

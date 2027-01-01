# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, tower t4 with its minaret (key jerusalem_citadel_fort_t4_minaret), FOURTH version: built from the author's own sketch drawn on the logic plan
(6 Dec, 14:44; copy in cit/refs/t4/t4_croquis_auteur_2026-12-06_1444.jpg; colours read by pixel, 10.455 px per metre). Earlier tries kept: cit_t4_v1_bloc_unique.py,
cit_t4_v2_socle_commun.py, cit_t4_v3_quatre_blocs.py. The sketch, in the frame of the draft building (world - (21, -126)), walkway level = 15 m:
- RED, "walls with parapets, +10 m": a frame of walls 2.9 m thick, top at 25 m, round the tower (x -14.05..3.3, z -14.8..6.0, open on its north side), then a wall that
  runs on from the east wall of the tower: north to z 15, east to x 12, north again to the outer face of wall m4 (z 22.55);
- GREY, "platform of the tower, +9 m": the floor inside the frame, 24 m;
- GREEN, the minaret: a square of 7.4 m in the NORTH-WEST corner of the tower;
- SKY BLUE, "arcades starting at the walkway level, +9 m": a gallery 3 to 3.6 m deep against the inner side of the red wall, from 15 to 24 m (read as: its foot at the
  walkway level, 9 m high, so its top is level with the platform of the tower);
- PURPLE, "stairs not playable, decor, from the walkway to the platform": 3.4 m wide and 12 m long beside the gallery, 15 -> 24 m (37 degrees);
- ORANGE, machicolations "at the corners and on the faces, about +4 m, 2 m high": boxes from 19 to 21 m, 2.1 m out: one L round each south corner, one of 5.25 m on
  the west face and one on the east face.
The footprint is the author's: 2.1 m further west and 1.75 m further south than the draft body (he drew along the hard outline), and nothing east of x 3.3 south of the
red wall. Minaret shape as agreed from the photos (long shaft with string courses, one corbelled gallery, drum, conical cap); its sizes are a game choice.
Nothing is playable (stairs in decor). Blender frame: X = -x local, Y = -z local, Z = y.
usage: KIT=citadel_t4m python cit_t4.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
from mathutils import Matrix
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
FOUND = -18.0; WY, PF, WT = 15.0, 25.0, 25.0          # author, 6 Dec 14:57: the platform (grey) and the gallery (sky blue) at the SAME level as the walls (before: 24 m, cit_t4_v4_plateforme_24m.py)
TX0, TX1, TY0, TY1 = -3.3, 14.05, -6.0, 10.8             # tower (Blender): east, west, north (open side), south. 18 Dec (author, doc 32): south face 4 m in, 14.8 -> 10.8
TH = 2.9                                                 # thickness of the red walls
MB0, MB1, MBY = 6.65, 14.05, 1.4                         # minaret base: X MB0..MB1, Y TY0..MBY
MX, MY = (MB0 + MB1) / 2, (TY0 + MBY) / 2
W1 = (-3.3, -0.4, -15.0, -6.0); W2 = (-12.0, -0.4, -15.0, -11.0); W3 = (-12.0, -9.1, -22.55, -15.0)      # red walls north of the tower (X0, X1, Y0, Y1)
A1 = (-0.4, 2.6, -15.0, -6.0); A2 = (-9.1, 2.6, -18.0, -15.0); A3 = (-9.1, -5.5, -22.55, -18.0)          # gallery (sky blue)
SX0, SX1, SY0 = 2.6, 6.5, -18.1                          # stair (purple): X range, foot (it climbs towards +Y up to the open side of the tower)
MZ0, MZ1, MO = 19.0, 22.5, 2.1                           # machicolations: bottom, top, projection. Author, 6 Dec 14:58: too small in height at 2 m -> 3.5 m (19 to 22.5 m), corbels 1.5 m high below
GH, GO = 2.5, 0.6          # (16 Dec, author: as t3, no high battered base; was 9.0, 2.0) 
M6A_FACE = -(-124.49 - 0.1 + 126.0)          # south (outer) face of wall m6a in this frame: pose of m6a (z -124.49), its OZ = 0.1, pose of t4 (z -126)
N = 16; ROT = math.pi / N
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new(CF.COLL); sc.collection.children.link(ROOT)
def piece(name, build, **kw):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    me = G.boolean(body, ADD, CUT)
    bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print(name, info, 'pierre', K.cg.stats(o1.data))
    return o1, o2
def ring(r): return [(MX + r * math.cos(ROT + 2 * math.pi * k / N), MY + r * math.sin(ROT + 2 * math.pi * k / N)) for k in range(N)]
def cyl(col, name, r, z0, z1, role, cap='dessus'): return prism(col, name, 'Z', ring(r), z0, z1, role, cap=cap)
def frustum(col, name, r0, r1, z0, z1, role, cap='dessus'):
    bm = bmesh.new(); A = [bm.verts.new((x, y, z0)) for x, y in ring(r0)]; B = [bm.verts.new((x, y, z1)) for x, y in ring(max(r1, 0.03))]
    for k in range(N): bm.faces.new((A[k], A[(k + 1) % N], B[(k + 1) % N], B[k])).material_index = RI[role]
    bm.faces.new(A[::-1]).material_index = RI[cap]; bm.faces.new(B).material_index = RI[cap]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return G.new_obj(name, bm, col)
def garde_corps(col, name, r_out, r_in, z0, z1):
    bm = bmesh.new(); O0 = [bm.verts.new((x, y, z0)) for x, y in ring(r_out)]; O1 = [bm.verts.new((x, y, z1)) for x, y in ring(r_out)]
    I0 = [bm.verts.new((x, y, z0)) for x, y in ring(r_in)]; I1 = [bm.verts.new((x, y, z1)) for x, y in ring(r_in)]
    for k in range(N):
        j = (k + 1) % N
        for q, r in (((O0[k], O0[j], O1[j], O1[k]), 'parapet'), ((I0[j], I0[k], I1[k], I1[j]), 'parapet'), ((O1[k], O1[j], I1[j], I1[k]), 'dessus'), ((O0[j], O0[k], I0[k], I0[j]), 'x')):
            bm.faces.new(q).material_index = RI[r]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return G.new_obj(name, bm, col)
MRH, MBW, MBS = 1.2, 0.55, 1.45          # machicolations (author, 7 Dec 14:37): rise of the sloped roof; width of a corbel pillar; largest spacing of the pillars
def mach(ADD, x0, x1, y0, y1):
    """one box machicolation: body 19 -> 22.5 m. Author, 7 Dec 14:37: 'toit de machicoulis avec angles et pas plats, et forme soutien machicoulis bonne mais en
    pilier pas sur toute la longueur' ->
    - roof: a lean-to of stone slabs that falls away from the wall (ridge against the wall face), hipped at each free end and at the corner of the tower
      (before: a flat cap, kept in cit_t4_v7_machicoulis_chape_plate.py);
    - supports (cit_lib.pilier, shared by every machicolation of the citadel): the same profile in three steps as before, noses rounded, as separate PILLARS 0.55 m wide, one near each end and at most 1.45 m apart, plus one square
      stepped pillar under the corner; between two pillars the underside of the box is open to the eye, as on a real machicolation."""
    box(ADD, 'machicoulis', x0, x1, y0, y1, MZ0, MZ1, 'bossage', top='dessus')
    south = y1 > TY1 + 0.01 and (x1 - x0) > MO + 0.2; west = x1 > TX1 + 0.01; east = x0 < TX0 - 0.01
    # ---- roof
    e = 0.1; zf0, zf1 = MZ1 - 0.02, MZ1 + 0.14; bx0, bx1, by0, by1 = x0 - (e if (east or not west) else 0.0), x1 + (e if (west or not east) else 0.0), y0 - (0.0 if south else e), y1 + e
    if south: bx0, bx1, by0 = x0 - e, x1 + e, y0
    # 7 Dec 14:48 (author): 'pas d angles sur les dernieres faces (extremites)': the ridge runs to the very end of the box, the free ends are vertical gables;
    # only the corner of the tower keeps its hip, where the roofs of two faces meet (hipped ends kept in cit_t4_v8_toits_a_croupes.py)
    if south: R = [(TX0 if east else bx0, TY1), (TX1 if west else bx1, TY1)]
    else: xw = TX1 if west else TX0; R = [(xw, by0), (xw, TY1 if y1 > TY1 + 0.01 else by1)]
    bm = bmesh.new()
    for z in (zf0, zf1):
        for q in ((bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)): bm.verts.new((q[0], q[1], z))
    for q in R: bm.verts.new((q[0], q[1], zf1 + MRH))
    r = bmesh.ops.convex_hull(bm, input=list(bm.verts)); junk = list(set(v for v in r.get('geom_interior', []) + r.get('geom_unused', []) if isinstance(v, bmesh.types.BMVert)))
    if junk: bmesh.ops.delete(bm, geom=junk, context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=0.002, verts=list(bm.verts), edges=list(bm.edges)); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for f in bm.faces: f.material_index = RI['corniche'] if abs(f.normal.z) < 0.1 else RI['dessus'] if f.normal.z > 0 else RI['x']
    G.new_obj('machicoulis_toit', bm, ADD)
    # ---- pillars: profile (distance out from the wall face, height), three steps
    top = MZ0 + 0.02; ST = [(MO - 0.55, MZ0 - 0.5), (MO - 1.1, MZ0 - 1.0), (MO - 1.6, MZ0 - 1.5)]
    def places(a, b):
        a, b = a + 0.1 + MBW / 2, b - 0.1 - MBW / 2; n = max(2, int(math.ceil((b - a) / MBS)) + 1); return [a + (b - a) * i / (n - 1) for i in range(n)]
    if south:
        for c in places(max(x0, TX0), min(x1, TX1)): C.pilier(ADD, 'X', 1, TY1, MO, top, 1.5, c - MBW / 2, c + MBW / 2)
        for cx_, sg in ((TX1, 1), (TX0, -1)):                                  # one pillar on the diagonal under the corner (same rounded profile, longer reach)
            if (sg > 0 and west) or (sg < 0 and east):
                o = C.pilier(ADD, 'X', 1, 0.0, MO * math.sqrt(2.0), top, 1.5, -MBW / 2, MBW / 2, name='machicoulis_pilier_angle')
                o.data.transform(Matrix.Translation((cx_, TY1, 0.0)) @ Matrix.Rotation(math.radians(-45.0 * sg), 4, 'Z'))
    else:
        sg = 1 if west else -1; w0 = TX1 if west else TX0
        for c in places(y0, min(y1, TY1)): C.pilier(ADD, 'Y', sg, w0, MO, top, 1.5, c - MBW / 2, c + MBW / 2)
BAYS = [('Y', A2[2], -1, -3.4), ('Y', A2[2], -1, 0.5), ('X', A3[1], 1, -20.3)]          # arches of the gallery: (axis, face, sign, centre)
def b01(tmp, ADD, CUT):
    body = box(tmp, 'tour', TX0, TX1, TY0, TY1, FOUND, WT, 'bossage', top='walk')
    for nm, (x0, x1, y0, y1) in (('mur1', W1), ('mur2', W2), ('mur3', W3)): box(ADD, nm, x0, x1, y0, y1 + 0.05, FOUND, WT, 'bossage', top='walk')
    for nm, (x0, x1, y0, y1) in (('galerie1', A1), ('galerie2', A2), ('galerie3', A3)): box(ADD, nm, x0, x1 + 0.02, y0, y1 + 0.05, FOUND, PF, 'bossage', top='walk')
    # the platform of the tower is the top of the block itself (25 m, level with the walls): no sunk floor any more
    # parapets (merlons) on the outer edges of the red walls
    C.merlons(ADD, CUT, 'X', TX0, TX1, TY1 - C.MT, TY1, WT); C.merlons(ADD, CUT, 'Y', MBY + 0.3, TY1 - 0.8, TX1 - C.MT, TX1, WT)
    C.merlons(ADD, CUT, 'Y', W2[3] + 0.3, TY1 - 0.8, TX0, TX0 + C.MT, WT)
    C.merlons(ADD, CUT, 'X', W2[0] + 0.8, TX0, W2[3] - C.MT, W2[3], WT); C.merlons(ADD, CUT, 'Y', W3[2], W2[3], W3[0], W3[0] + C.MT, WT)
    # decor stair from the walkway level to the platform, beside the gallery (36 steps of 0.25 m)
    L = TY0 - SY0; NS = 40; g = L / NS; P = [(SY0, FOUND), (SY0, WY)]; R = ['bossage']          # 40 steps of 0.25 m for the 10 m (39.6 degrees)
    for k in range(NS):
        y = SY0 + g * k; P += [(y, WY + 0.25 * (k + 1)), (y + g, WY + 0.25 * (k + 1))]; R += ['bossage', 'walk']
    P += [(TY0 + 0.05, FOUND)]; R += ['x', 'x']
    assert len(P) == len(R); prism(ADD, 'escalier', 'X', P, SX0, SX1, R, cap='bossage')
    # arches of the gallery (pointed, 3.0 m wide, 2.4 m deep, floor at the walkway level)
    for ax, f, sg, c in BAYS: C.baie(CUT, ax, f, sg, c - 1.5, c + 1.5, 19.6, 2.4, WY + 0.03)
    # battered base on the outer faces
    # 7 Dec (author, 13:31: 'les fondations de t4 s'arretent avant le mur et du coup on voit une coupure des fondations'): on the west face the base started at
    # y 0.5, a place left from the time m6a was longer; the south face of m6a is at y -1.41 in this frame (world z -124.59), so 1.91 m of the foot of the tower
    # had no base. It now starts 0.3 m INSIDE the body of m6a (y -1.71): its square end is hidden in the wall.
    C.strip(ADD, [(TX1, M6A_FACE - 0.3), (TX1, TY1), (TX0, TY1), (TX0, W2[3]), (W2[0], W2[3]), (W3[0], W3[2])], [(FOUND, GO), (0.0, GO), (GH, 0.0)], 'bossage')
    # machicolations: an L round each south corner, one on the west face, one on the east face
    mach(ADD, 7.7, TX1 + MO, TY1 - 0.05, TY1 + MO); mach(ADD, TX1 - 0.05, TX1 + MO, TY1 - 4.0, TY1 + MO)
    mach(ADD, TX0 - MO, 3.05, TY1 - 0.05, TY1 + MO); mach(ADD, TX0 - MO, TX0 + 0.05, TY1 - 4.0, TY1 + MO)
    mach(ADD, TX1 - 0.05, TX1 + MO, -1.85, 3.4); mach(ADD, TX0 - MO, TX0 + 0.05, -1.85, 3.4)
    for y in (-0.4, 1.95): C.slit(CUT, 'X', TX1 + MO, 1, y, MZ0 + 0.9, MZ1 - 0.9); C.slit(CUT, 'X', TX0 - MO, -1, y, MZ0 + 0.9, MZ1 - 0.9)
    for x in (11.2, 0.0): C.slit(CUT, 'Y', TY1 + MO, 1, x, MZ0 + 0.9, MZ1 - 0.9)
    C.slit(CUT, 'X', TX1 + MO, 1, TY1 - 1.8, MZ0 + 0.9, MZ1 - 0.9); C.slit(CUT, 'X', TX0 - MO, -1, TY1 - 1.8, MZ0 + 0.9, MZ1 - 0.9)
    C.slit(CUT, 'Y', TY1, 1, 5.4, 12.5, 14.0); C.slit(CUT, 'Y', W2[3], 1, -7.6, 18.5, 20.0); C.slit(CUT, 'X', W3[0], -1, -18.6, 18.5, 20.0)
    # ---- minaret: square base from the ground in the north-west corner, long shaft with four string courses, one corbelled gallery, drum, conical cap
    Z0 = 27.5; ZS_, ZG, ZD, ZC = Z0 + 0.9, Z0 + 14.0, Z0 + 16.8, Z0 + 20.2; RS = 2.8
    box(ADD, 'min_base', MB0, MB1, TY0, MBY, FOUND, Z0, 'bossage', top='dessus')
    box(ADD, 'min_corniche_base', MB0 - 0.12, MB1 + 0.12, TY0 - 0.12, MBY + 0.12, Z0 - 0.25, Z0, 'corniche', top='dessus')
    frustum(ADD, 'min_passage', 3.4, RS, Z0, ZS_, 'corniche')
    cyl(ADD, 'min_fut', RS, ZS_ - 0.05, ZG + 0.05, 'bossage')
    for k in range(4): cyl(ADD, 'min_bandeau', RS + 0.1, ZS_ + 2.4 + 2.7 * k, ZS_ + 2.62 + 2.7 * k, 'corniche')
    frustum(ADD, 'min_encorbellement', RS, RS + 0.75, ZG - 0.85, ZG, 'corniche'); cyl(ADD, 'min_dalle', RS + 0.75, ZG, ZG + 0.22, 'corniche', cap='walk')
    garde_corps(ADD, 'min_garde_corps', RS + 0.75, RS + 0.52, ZG + 0.17, ZG + 1.05)
    cyl(ADD, 'min_tambour', 1.9, ZG + 0.17, ZD, 'bossage'); cyl(ADD, 'min_rebord', 2.1, ZD - 0.22, ZD, 'corniche')
    frustum(ADD, 'min_pointe', 2.1, 0.0, ZD, ZC, 'corniche'); box(ADD, 'min_epi', MX - 0.05, MX + 0.05, MY - 0.05, MY + 0.05, ZC - 0.3, ZC + 1.2, 'corniche')
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        def trou(r, w, z0, z1, d=0.3):
            f = r * math.cos(ROT)
            if sx: lo, hi = sorted((MX + sx * (f - d), MX + sx * (f + 0.15))); box(CUT, 'min_jour', lo, hi, MY - w / 2, MY + w / 2, z0, z1, 'noir')
            else: lo, hi = sorted((MY + sy * (f - d), MY + sy * (f + 0.15))); box(CUT, 'min_jour', MX - w / 2, MX + w / 2, lo, hi, z0, z1, 'noir')
        trou(RS, 0.14, ZS_ + 3.4, ZS_ + 4.6); trou(RS, 0.14, ZS_ + 8.8, ZS_ + 10.0); trou(1.9, 0.6, ZG + 0.3, ZG + 2.0)
    box(CUT, 'min_porte', MB0 - 0.1, MB0 + 0.5, MY - 0.5, MY + 0.5, PF + 0.03, PF + 2.1, 'noir')          # door of the base, on the platform side
    def decor(bm):
        D = []; e = 0.15
        for (xa, xb, ya, yb, bk) in ((TX1, TX1 + e, M6A_FACE - 0.3, TY1 + e, 'x0'),          # 7 Dec 14:30 (author: 'on a etendu fondation mais pas la corniche et salissures de t4'): the string course follows the base into m6a
                                      (TX0 - e, TX1 + e, TY1, TY1 + e, 'y0'), (TX0 - e, TX0, W2[3], TY1 + e, 'x1'), (W2[0] - e, TX0 - e, W2[3], W2[3] + e, 'y0'), (W3[0] - e, W3[0], W3[2], W2[3] + e, 'x1')):
            D.append(('corniche', open_box(bm, xa, xb, ya, yb, GH, GH + 0.25, 'corniche', back=bk)))
        for ax, f, sg, c in BAYS:
            inn, out = G.arch_points(c - 1.5, c + 1.5, 19.6, 12), G.arch_points(c - 1.82, c + 1.82, 19.6, 12)
            D.append(('archivolte', K.anneau(bm, inn, out, (lambda p, d: (d, p[0], p[1])) if ax == 'X' else (lambda p, d: (p[0], d, p[1])), f, f + sg * 0.12)))
        return D
    return body, decor
P1 = piece('piece01', b01, z_parapet_refs=(WY, WT, 41.72), bossage_slices=(-10.08, 10.08, 20.16, 30.24, 40.32))
n = C.chains('piece01', MA, [((TX1, TY1), 1, 1, GH + 0.25), ((TX0, TY1), -1, 1, GH + 0.25)], MZ0 - 1.6); print('chains: faces', n)
json.dump(C.LOOPS, open(f'{CF.W}/citadel_t4m_loops.json', 'w'))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

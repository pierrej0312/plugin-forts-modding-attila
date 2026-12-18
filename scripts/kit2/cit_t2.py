# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, tower t2 (the big tower stretched to the east, next to gate p1), rebuilt with the kit rules. LOD 0, intact state.
From the draft tech file: body x -15.76..11.6, z -8.95..9.5 (game), walkway level 15 m crossing the tower in its west part: south mouth
x -12.8..-7.25 (wall m3a), north mouth x -7.95..-2.95 (gate p1). Author, 6 Dec: the 9.85 m vault first built over both mouths looked much bigger than the tunnels of the
city towers. The crossing is the tunnel of the kit towers, 5 m wide, drop arch, springing 18 m. Author, 6 Dec (evening): a straight tunnel cannot meet both
neighbours (walkway of p1: x -9.95..-1.45; of m3a: x -14.8..-6.3; 3.65 m in common), so the tunnel is OBLIQUE (14.1 degrees): north mouth in the middle of the
walkway of p1, south mouth on the walkway of m3a. The straight version is kept in cit_t2_v_tunnel_droit.py. Top (author, 29 Nov, confirmed 6 Dec): a COURT at 25 m, open towards the west, between three walls
4 m thick that rise to 30 m with arcades on the court side; DECOR (author, 6 Dec): no platform, no teleport. A small decor stair climbs to the wall tops. Outer faces (east, north-east, south-east): battered base 2 m thick up to 9 m,
brattices on corbels, three levels of darkened loops. Court face (west): three blind pointed bays; in each bay (author, 6 Dec) a ground door with a corridor and a flight that climbs into the dark, as on the
kit towers (3 teleport passages per door in the tech file); the three exits open in the EAST wall of the vaulted passage (author, 6 Dec: on the west side the
south cage no longer fits in the tower), each with its small stair cage.
piece01 = the tower; piece02 = the 2 m joint tile of the walkway of m3a (same place as in the draft tech).
Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_t2 python cit_t2.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
XE, XW, YS, YN = -11.6, 15.76, 8.95, -9.5            # outer faces (Blender): east, west, south, north
HW = 2.5                                             # half width of the tunnel: the 5 m of the kit towers
MN, MS = 5.7, 10.35                                  # axis of the tunnel on the north face (middle of the walkway of p1) and on the south face (walkway of m3a, 0.2 m off its middle so that the joint tile stays clear of the east jamb)
PSP = 18.0                                           # springing of its vault
FOUND, WY, SLAB, TOP, OV = -18.0, 15.0, 29.0, 30.0, C.OV
CF_, TW = 25.0, 4.0                                  # court floor, thickness of the walls around it (draft: court x -15.76..7.25, z -4.6..5.15)
CXE, CYN, CYS = -7.25, -5.15, 4.6                    # court faces of the east, north and south walls (Blender)
NSP, NOP, NDP = 26.6, 3.0, 2.5                       # bays of the court: springing, opening, depth (drop arch)
NB = [XW - 2.6 - 4.4 * k for k in range(5)]         # centres of the 5 bays of the north and south walls (X)
BAYS = (-5.6, 0.0, 5.6)                              # centres of the three bays of the court face (Y)
DGW, DGS = 3.1, 2.4                                  # ground doors: width, springing (kit towers: 3.1 m, 2.4 m)
DHW, DHS = 2.8, 16.0                                 # exits in the passage: width, springing
SR = 0.25                                            # decor stair against the east wall: 20 steps of 0.25 x 0.25
GH, GO = 2.5, 0.6          # (16 Dec, author: as t3, no high battered base; was 9.0, 2.0)                                     # battered base: height, thickness at the ground
XGN, XGS = -1.05, 5.99                               # 8 Dec: on the south face the base (and its band) goes on 0.3 m INTO wall m3a (measured in the assembly: it stopped 1.89 m short of the wall, end in view). North face: it stops at the avant-corps of gate p1 (0.1 m)
JT = (7.8, 10.3, YS - 0.35 - 2.0, YS - 0.35)         # joint tile of m3a: game x -10.3..-7.8, z -8.6..-6.6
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
from mathutils import Matrix, Vector
TH = math.atan2(MS - MN, YS - YN); CT = math.cos(TH); HWX = HW / CT            # 14.1 degrees; half width measured along X
def xc(y): return MN + (y - YN) / (YS - YN) * (MS - MN)                         # axis of the tunnel (Blender X) at Blender Y
M = Matrix.Translation((xc(0.0), 0.0, 0.0)) @ Matrix.Rotation(-TH, 4, 'Z')      # tunnel frame -> Blender: local Y along the axis (towards the south), local X towards the court
ME = M @ Matrix.Rotation(math.pi, 4, 'Z')                                       # same frame turned half a turn: its +X wall is the EAST wall of the tunnel (author, 6 Dec: the three exits on the east wall)
PA = G.drop_arch(-HW, HW, PSP, 12, 0.6)              # vault of the passage (tunnel frame)
BRE = {'E': -0.3, 'N': -6.5, 'S': -5.0}              # brattices: centre along the face (east: Y, north and south: X)
def b01(tmp, ADD, CUT):
    body = box(tmp, 'corps', XE, XW, YN, YS, FOUND, CF_, 'bossage', top='walk')
    # battered base along the outer faces
    C.strip(ADD, [(XGS, YS), (XE, YS), (XE, YN), (XGN, YN)], [(FOUND, GO), (0.0, GO), (GH, 0.0)], 'bossage')
    # 8 Dec: 0.27 m of daylight between the north face of the tower and the avant-corps of gate p1 (measured in the assembly, world x 87.66 to 89.45): a plain
    # block of 0.3 m on the north face closes it; it ends 3 cm inside p1 and stops under the top of p1 (16.84 m), so nothing of it is seen
    box(ADD, 'raccord_p1', -0.9, 1.14, YN - 0.3, YN + 0.05, FOUND, 16.8, 'bossage')          # east end 5 cm BEHIND the east face of the avant-corps (flush or proud, its end showed as a black dirty strip)
    # three walls around the court (25 -> 29), crown on corbels (29 -> 30, overhang on the outer faces), merlons on the outer edges
    box(ADD, 'mur_est', XE, CXE, YN, YS, CF_ - 0.05, SLAB, 'bossage'); box(ADD, 'mur_nord', XE, XW, YN, CYN, CF_ - 0.05, SLAB, 'bossage'); box(ADD, 'mur_sud', XE, XW, CYS, YS, CF_ - 0.05, SLAB, 'bossage')
    box(ADD, 'couronne_est', XE - OV, CXE, YN - OV, YS + OV, SLAB - 0.02, TOP, 'corniche', top='walk')
    box(ADD, 'couronne_nord', XE - OV, XW, YN - OV, CYN, SLAB - 0.02, TOP, 'corniche', top='walk'); box(ADD, 'couronne_sud', XE - OV, XW, CYS, YS + OV, SLAB - 0.02, TOP, 'corniche', top='walk')
    C.consoles(ADD, 'X', XE, -1, YN, YS, SLAB); C.consoles(ADD, 'Y', YS, 1, XE, XW, SLAB); C.consoles(ADD, 'Y', YN, -1, XE, XW, SLAB)
    x0, y0, y1 = XE - OV, YN - OV, YS + OV
    C.merlons(ADD, CUT, 'X', x0 + 1.0, XW, y0, y0 + C.MT, TOP); C.merlons(ADD, CUT, 'X', x0 + 1.0, XW, y1 - C.MT, y1, TOP)
    C.merlons(ADD, CUT, 'Y', y0 + 1.0, y1 - 1.0, x0, x0 + C.MT, TOP)
    C.coin(ADD, x0, y0, TOP); C.coin(ADD, x0, y1 - 1.0, TOP)
    C.merlons(ADD, CUT, 'Y', YN + 0.2, CYN, XW - C.MT, XW, TOP); C.merlons(ADD, CUT, 'Y', CYS, YS - 0.2, XW - C.MT, XW, TOP)      # west ends of the two long walls
    # open west edge of the court: low wall and merlons
    box(ADD, 'bahut_cour', XW - C.MT, XW, CYN, CYS, CF_ - 0.05, CF_ + 1.0, 'parapet'); C.merlons(ADD, CUT, 'Y', CYN, CYS, XW - C.MT, XW, CF_ + 1.0)
    # arcades of the court (decor)
    for c in NB:
        C.baie(CUT, 'Y', CYN, 1, c - NOP / 2, c + NOP / 2, NSP, NDP, CF_ + 0.03, pts=G.drop_arch(c - NOP / 2, c + NOP / 2, NSP, 10, 0.6))
        C.baie(CUT, 'Y', CYS, -1, c - NOP / 2, c + NOP / 2, NSP, NDP, CF_ + 0.03, pts=G.drop_arch(c - NOP / 2, c + NOP / 2, NSP, 10, 0.6))
    EB = (CYN + 0.9, CYN + 0.9 + NOP)                                    # the one bay of the east wall, north of the stair
    C.baie(CUT, 'X', CXE, 1, EB[0], EB[1], NSP, NDP, CF_ + 0.03, pts=G.drop_arch(EB[0], EB[1], NSP, 10, 0.6))
    # decor stair against the east wall (author, 6 Dec 18:02: its foot was against the south wall; turned round): foot in the court, 20 steps climbing towards the
    # south, landing of 0.6 m at 30 m against the south wall, level with the tops of the south and east walls
    P = [(CYS, CF_ - 0.05), (CYS, TOP), (CYS - 0.6, TOP)]; R = ['x', 'dessus']
    for k in range(20):
        y = CYS - 0.6 - SR * k; z = TOP - SR * (k + 1); P.append((y, z if k < 19 else CF_ - 0.05)); R.append('bossage')
        if k < 19: P.append((y - SR, z)); R.append('dessus')
    R.append('x'); assert len(R) == len(P)
    prism(ADD, 'escalier', 'X', P, CXE - 0.05, CXE + 1.1, R[:len(P)], cap='bossage')
    # the vaulted passage at the walkway level, through the whole tower
    G.arch_cut(CUT, 'passage', -HW, HW, PSP, WY, -13.0, 13.0, PA, 'bossage', 'x').data.transform(M)
    box(CUT, 'siege_02', JT[0], JT[1], JT[2], JT[3] + 0.9, 11.0, WY + 0.5, 'bossage', top='dessus')
    # brattices and loops on the outer faces
    C.breteche(ADD, CUT, 'X', XE, -1, BRE['E'], 22.6); C.breteche(ADD, CUT, 'Y', YN, -1, BRE['N'], 22.6); C.breteche(ADD, CUT, 'Y', YS, 1, BRE['S'], 22.6)
    # author, 6 Dec: not too many loops. 13 with the brattices (kit towers: 13 or 14 emitters); before: 27 (three levels and two loops on the court face)
    for d in (-6.4, 0.0, 6.4): C.slit(CUT, 'X', XE, -1, BRE['E'] + d, 19.5, 21.0)
    for d in (-3.2, 3.2): C.slit(CUT, 'Y', YN, -1, BRE['N'] + d, 19.5, 21.0); C.slit(CUT, 'Y', YS, 1, BRE['S'] + d, 19.5, 21.0)
    # court face (west): three blind pointed bays; in each, a ground door, a corridor of 1 m, a landing and a flight of 14 steps that climbs into the dark
    for c in BAYS:
        C.baie(CUT, 'X', XW, 1, c - 1.75, c + 1.75, 9.0, 0.6, 0.03)
        a, b = c - DGW / 2, c + DGW / 2; x0 = XW - 0.6 - 1.0
        dc = C.baie(CUT, 'X', XW, 1, a, b, DGS, 1.6, 0.03, pts=G.drop_arch(a, b, DGS, 8, 0.6))
        for p in dc.data.polygons:
            if abs(p.normal.z) > 0.9 and p.center.z < 0.5: p.material_index = RI['walk']
        P = [(x0 + 0.05, 0.03), (x0 - 1.0, 0.03)]; R = ['walk']
        for k in range(14):
            x = x0 - 1.0 - 0.3 * k; P += [(x, 0.2 * (k + 1)), (x - 0.3, 0.2 * (k + 1))]; R += ['bossage', 'walk' if k < 10 else 'noir']
        P += [(x0 - 5.2, 6.1), (x0 + 0.05, 4.4)]; R += ['noir', 'noir', 'noir']
        prism(CUT, 'volee_sol', 'Y', P, a, b, R, cap='bossage')
    # exits in the EAST wall of the vaulted passage (frame ME): bay of 0.6 m, then a cage: landing of 1.5 m at 15.0, 5 steps down along the wall, low landing, dark beyond
    for c in BAYS:
        a, b = c - DHW / 2, c + DHW / 2
        C.baie(CUT, 'X', HW, -1, a, b, DHS, 0.62, WY, pts=G.drop_arch(a, b, DHS, 8, 0.6)).data.transform(ME)
        P = [(a - 0.05, WY), (a + 1.5, WY)]; R = ['walk']
        for k in range(5):
            y = a + 1.5 + 0.3 * (k + 1); P += [(y - 0.3, WY - 0.2 * (k + 1)), (y, WY - 0.2 * (k + 1))]; R += ['bossage', 'walk']
        P += [(a + 4.05, WY - 1.0), (a + 4.05, WY + 2.8), (a - 0.05, WY + 2.8)]; R += ['walk', 'bossage', 'noir', 'bossage']
        xb = HW + 0.6 + 1.9; prism(CUT, 'cage_escalier', 'X', P, HW + 0.6, xb, R, cap='bossage').data.transform(ME)
        # as on the kit towers, the stair then turns a quarter (towards the court face) and goes on down into the dark: 6 steps, no end wall in sight
        ZB = WY - 1.0; Q = [(xb - 0.05, ZB), (xb + 0.3, ZB)]; RQ = ['walk']
        for k in range(6):
            x = xb + 0.3 + 0.3 * k; Q += [(x, ZB - 0.2 * (k + 1)), (x + 0.3, ZB - 0.2 * (k + 1))]; RQ += ['bossage', 'walk' if k < 3 else 'noir']
        Q += [(xb + 2.1, ZB - 1.2 + 1.9), (xb - 0.05, ZB + 1.9)]; RQ += ['noir', 'noir', 'x']
        prism(CUT, 'descente', 'Y', Q, a + 3.0, a + 4.05, RQ, cap='bossage').data.transform(ME)
    def decor(bm):
        D = []
        for z0, z1, r, e in ((2.5, 2.8, 'cordon', 0.12), (14.75, 15.0, 'corniche', 0.15)):
            if z0 > GH:                                                      # above the battered base: all round
                D.append((r, open_box(bm, XE - e, XE, YN, YS, z0, z1, r, back='x1')))
                D.append((r, open_box(bm, XE - e, xc(YN) - HWX, YN - e, YN, z0, z1, r, back='y1'))); D.append((r, open_box(bm, XE - e, xc(YS) - HWX, YS, YS + e, z0, z1, r, back='y0')))
                D.append((r, open_box(bm, xc(YN) + HWX, XW + e, YN - e, YN, z0, z1, r, back='y1'))); D.append((r, open_box(bm, xc(YS) + HWX, XW + e, YS, YS + e, z0, z1, r, back='y0')))
            if z0 > GH: D.append((r, open_box(bm, XW, XW + e, YN, YS, z0, z1, r, back='x0')))
            else:                                                            # the string course stops at the three bays
                for y0_, y1_ in ((YN, BAYS[0] - 2.1), (BAYS[0] + 2.1, BAYS[1] - 2.1), (BAYS[1] + 2.1, BAYS[2] - 2.1), (BAYS[2] + 2.1, YS)): D.append((r, open_box(bm, XW, XW + e, y0_, y1_, z0, z1, r, back='x0')))
        D.append(('corniche', open_box(bm, XE - 0.15, XE, YN - 0.15, YS + 0.15, GH, GH + 0.25, 'corniche', back='x1')))      # band on top of the battered base
        D.append(('corniche', open_box(bm, XE - 0.15, XGN, YN - 0.15, YN, GH, GH + 0.25, 'corniche', back='y1'))); D.append(('corniche', open_box(bm, XE - 0.15, XGS, YS, YS + 0.15, GH, GH + 0.25, 'corniche', back='y0')))
        for d in (-6.0, 6.0): D.append(('gargouille', open_box(bm, XE - OV - 0.6, XE - OV, BRE['E'] + d - 0.13, BRE['E'] + d + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x1')))
        for d in (-2.5, 2.5): D.append(('gargouille', open_box(bm, XW, XW + 0.6, d - 0.13, d + 0.13, CF_ - 0.3, CF_ - 0.1, 'corniche', back='x0')))      # the court drains to the west
        fn = 0.3
        for c in NB:
            a, b = c - NOP / 2, c + NOP / 2; inn = G.drop_arch(a, b, NSP, 10, 0.6); out = G.drop_arch(a - fn, b + fn, NSP, 10, 0.6)
            D.append(('archivolte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), CYN, CYN + 0.1))); D.append(('archivolte', K.anneau(bm, inn, out, lambda p, d: (p[0], d, p[1]), CYS, CYS - 0.1)))
        for d in (-4.4, 4.4, 13.0, 21.0):
            D.append(('gargouille', open_box(bm, BRE['N'] + d - 0.13, BRE['N'] + d + 0.13, YN - OV - 0.6, YN - OV, TOP - 0.3, TOP - 0.1, 'corniche', back='y1')))
            ds = min(d, XW - 1.26 - BRE['S'])      # 14 Dec: the last south gargoyle was at x 16.0, past the west face (XW 15.76): it hung in the air beyond the corner. Now at x 14.5, as on the north face
            D.append(('gargouille', open_box(bm, BRE['S'] + ds - 0.13, BRE['S'] + ds + 0.13, YS + OV, YS + OV + 0.6, TOP - 0.3, TOP - 0.1, 'corniche', back='y0')))
        fw = 0.45; inn = [(-HW, WY)] + PA + [(HW, WY)]; out = [(-HW - fw, WY)] + G.drop_arch(-HW - fw, HW + fw, PSP, 12, 0.6) + [(HW + fw, WY)]      # tunnel frame; on a face the mouth is 1 / cos wider
        D.append(('archivolte', K.anneau(bm, inn, out, lambda p, d: (xc(YS) + p[0] / CT, d, p[1]), YS, YS + 0.12))); D.append(('archivolte', K.anneau(bm, inn, out, lambda p, d: (xc(YN) + p[0] / CT, d, p[1]), YN, YN - 0.12)))
        for c in BAYS:
            a, b = c - 1.75, c + 1.75; D.append(('archivolte', K.anneau(bm, G.arch_points(a, b, 9.0, 12), G.arch_points(a - 0.35, b + 0.35, 9.0, 12), lambda p, d: (d, p[0], p[1]), XW, XW + 0.12)))
            a, b = c - DHW / 2, c + DHW / 2; fe = 0.3                       # frame of the exit, on the wall of the passage
            inn = [(a, WY)] + G.drop_arch(a, b, DHS, 8, 0.6) + [(b, WY)]; out = [(a - fe, WY)] + G.drop_arch(a - fe, b + fe, DHS, 8, 0.6) + [(b + fe, WY)]
            D.append(('archivolte_sortie', K.anneau(bm, inn, out, lambda p, d: tuple(ME @ Vector((d, p[0], p[1]))), HW, HW - 0.12)))
        return D
    return body, decor
P1 = piece('piece01', b01, z_parapet_refs=(15.0, CF_, CF_ + 1.0, TOP), bossage_slices=(-10.08, 10.08, 20.16))
def joint(tmp, ADD, CUT):
    body = box(tmp, 'bout', JT[0], JT[1], JT[2], JT[3], 11.0, WY, 'bossage', top='walk'); box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x'); return body, (lambda bm: [])
P2 = piece('piece02', joint, bossage_slices=(10.08,))
# wooden leaves at the ground doors, two per door, open at 90 degrees against the reveals (kit rule of 5 Dec)
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; _ti = next(n_ for n_ in MB.node_tree.nodes if n_.type == 'TEX_IMAGE')
_ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
Bv = KB.Bois(); xd = XW - 0.6
for c in BAYS:
    for ya, yb in ((c - DGW / 2 + 0.01, c - DGW / 2 + 0.08), (c + DGW / 2 - 0.08, c + DGW / 2 - 0.01)):
        Bv.membre_y('vantail', [(xd - 0.10, 0.04), (xd - 1.00, 0.04), (xd - 1.00, DGS - 0.05), (xd - 0.10, DGS - 0.05)], ya, yb, (0, 0, 1), 0)
_ov = K.to_object(Bv.finir(), 'piece01_bois_portes', bpy.data.collections['piece01'], [MB]); print('door leaves', K.cg.stats(_ov.data))
n = C.chains('piece01', MA, [((XE, YS), -1, 1, GH + 0.25), ((XE, YN), -1, -1, GH + 0.25), ((XW, YS), 1, 1, 2.8), ((XW, YN), 1, -1, 2.8)], SLAB - 0.7); print('chains: faces', n)
json.dump(C.LOOPS, open(f'{CF.W}/citadel_t2_loops.json', 'w'))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

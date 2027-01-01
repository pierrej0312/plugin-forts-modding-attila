# -*- coding: utf-8 -*-
"""Citadel of Jerusalem, tower t6 (the square tower that projects out of the ramparts in front of the west block 'massif'), rebuilt with the kit rules. LOD 0, intact.
From the draft tech file: a square of 21.6 m turned by 238.83 degrees in the draft frame, centre (1.81, -1.15); a PLAYABLE terrace at 20 m (platforms and EF lines),
reached from the walkway of the massif (15 m) by a stair 8.5 m wide in a notch of the back face (x -4.25..4.25, 8.3 m deep); joint tile piece02 at the foot of the stair.
The building is built in its OWN frame (kit convention: outside towards z < 0, the massif behind at z = +10.8), so it is posed with a rotation.
Changes against the draft: flat landing of 2 m at 15 m with a flat joint tile (the draft tile sloped from 15 to 16.2 m), then 20 steps for the 5 m (38.4 degrees; vanilla
stairs go up to 40, doc 21 11.7); every tread sits on the slope of the platform at its middle (rule of doc 21 11.7). Parapets of the terrace = the parapet of the kit walls
(low wall of 1 m, merlons of 3 m with a loop, crenels of 1 m every 4 m), so that the EF lines keep the action cycle of the kit (period 4 m).
Outer faces (west, front, east): battered base, one brattice and two darkened loops each.
piece01 = the tower; piece02 = the joint tile (game x -4.25..-1.75, z 8.8..10.8, as in the draft). Blender frame: X = -x game, Y = -z game, Z = y game.
usage: KIT=citadel_t6 python cit_t6.py -- <base.blend (materials)> <out.blend>"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K, kit2_cfg as CF, cit_lib as C
from gh2_build import prism, box, open_box, RI
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
H = 10.8; FOUND, WY, SLAB, TOP, OV = -18.0, 15.0, 19.0, 20.0, C.OV
NX, NY = 4.25, -2.5                                  # notch: half width, inner end (Blender Y); it opens in the back face Y = -H
LAND = 2.0; NS = 20; GOING = (NY + H - LAND) / NS; RISE = (TOP - WY) / NS      # landing, 20 steps: going 0.315, rise 0.25
PT, PB, PM = 0.65, 1.0, 1.8                          # kit parapet: thickness, low wall, merlon top (above the terrace)
GH, GO = 2.5, 0.6          # (16 Dec, author: as t3, no high battered base; was 9.0, 2.0) 
JT = (1.75, 4.25, -H, -H + LAND)                      # joint tile (Blender): game x -4.25..-1.75, z 8.8..10.8
E_ = H + OV                                          # outer edge of the crown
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
def parapet(ADD, CUT, axis, t0, t1, a0, a1):
    """kit parapet along one side: axis = the direction it runs along ('X' or 'Y'); t0..t1 = its thickness on the other axis; a0..a1 = its extent.
    Crenels of 1 m centred on 2 + 4k (measured from the middle of the tower), merlons between them, a loop in every merlon longer than 2 m."""
    def bx(col, nm, a, b, z0, z1, role='parapet'):
        return box(col, nm, a, b, t0, t1, z0, z1, role) if axis == 'X' else box(col, nm, t0, t1, a, b, z0, z1, role)
    bx(ADD, 'bahut', a0, a1, TOP - 0.05, TOP + PB)
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-6, 6)); x = a0; spans = []
    for a, c in cuts:
        if c <= a0 or a >= a1: continue
        if a > x: spans.append((x, min(a, a1)))
        x = max(x, c)
    if x < a1: spans.append((x, a1))
    for a, c in spans:
        bx(ADD, 'merlon', a, c, TOP + PB - 0.05, TOP + PM)
        if c - a > 2.0:
            m = (a + c) / 2
            if axis == 'X': box(CUT, 'archere', m - 0.06, m + 0.06, t0 - 0.2, t1 + 0.2, TOP + PB + 0.15, TOP + PB + 0.6, 'parapet')
            else: box(CUT, 'archere', t0 - 0.2, t1 + 0.2, m - 0.06, m + 0.06, TOP + PB + 0.15, TOP + PB + 0.6, 'parapet')
BRZ = 12.4
def b01(tmp, ADD, CUT):
    body = box(tmp, 'corps', -H, H, -H, H, FOUND, SLAB, 'bossage')
    C.strip(ADD, [(H, -H), (H, H), (-H, H), (-H, -H)], [(FOUND, GO), (0.0, GO), (GH, 0.0)], 'bossage')
    box(ADD, 'couronne', -E_, E_, -E_, E_, SLAB - 0.02, TOP, 'corniche', top='walk')
    C.consoles(ADD, 'X', -H, -1, -H, H, SLAB); C.consoles(ADD, 'X', H, 1, -H, H, SLAB); C.consoles(ADD, 'Y', H, 1, -H, H, SLAB); C.consoles(ADD, 'Y', -H, -1, -H, H, SLAB)
    parapet(ADD, CUT, 'X', E_ - PT, E_, -E_, E_); parapet(ADD, CUT, 'X', -E_, -E_ + PT, -E_, E_)          # front (Y = +H) and back
    parapet(ADD, CUT, 'Y', E_ - PT, E_, -E_, E_); parapet(ADD, CUT, 'Y', -E_, -E_ + PT, -E_, E_)          # the two sides
    # notch of the stair: landing of 2 m at 15 m behind the back face, then 20 steps up to the terrace; each tread on the slope of the platform at its middle
    y0 = -H + LAND; P = [(-H - 0.9, WY), (y0, WY)]; R = ['walk']
    for k in range(NS):
        y = y0 + GOING * k; z = WY + RISE * (k + 0.5); P += [(y, z), (y + GOING, z)]; R += ['bossage', 'walk']
    P += [(NY, TOP + 3.5), (-H - 0.9, TOP + 3.5)]; R += ['bossage', 'x', 'x']
    assert len(P) == len(R) and abs(P[-3][0] - NY) < 1e-6
    prism(CUT, 'entaille_escalier', 'X', P, -NX, NX, R, cap='bossage')
    box(CUT, 'siege_02', JT[0], JT[1], JT[2] - 0.9, JT[3], 11.0, WY + 0.5, 'bossage', top='dessus')
    for sx in (-1, 1):                                                       # low walls of the terrace along the two sides of the notch
        a, b = sorted((sx * NX, sx * (NX + 0.35))); box(ADD, 'bahut_entaille', a, b, -E_ + PT - 0.05, NY + 0.35, TOP - 0.05, TOP + 0.9, 'parapet')
    # brattices and loops on the three outer faces
    C.breteche(ADD, CUT, 'X', -H, -1, 0.0, BRZ); C.breteche(ADD, CUT, 'X', H, 1, 0.0, BRZ); C.breteche(ADD, CUT, 'Y', H, 1, 0.0, BRZ)
    for d in (-5.5, 5.5):
        C.slit(CUT, 'X', -H, -1, d, 13.0, 14.5); C.slit(CUT, 'X', H, 1, d, 13.0, 14.5); C.slit(CUT, 'Y', H, 1, d, 13.0, 14.5)
    def decor(bm):
        D = []; e = 0.15
        for z0, z1 in ((GH, GH + 0.25), (16.0, 16.25)):                       # band on top of the battered base; band under the crown
            D.append(('corniche', open_box(bm, -H - e, -H, -H, H + e, z0, z1, 'corniche', back='x1'))); D.append(('corniche', open_box(bm, H, H + e, -H, H + e, z0, z1, 'corniche', back='x0')))
            D.append(('corniche', open_box(bm, -H - e, H + e, H, H + e, z0, z1, 'corniche', back='y0')))
        for d in (-6.0, 6.0):
            D.append(('gargouille', open_box(bm, -E_ - 0.6, -E_, d - 0.13, d + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x1'))); D.append(('gargouille', open_box(bm, E_, E_ + 0.6, d - 0.13, d + 0.13, TOP - 0.3, TOP - 0.1, 'corniche', back='x0')))
            D.append(('gargouille', open_box(bm, d - 0.13, d + 0.13, E_, E_ + 0.6, TOP - 0.3, TOP - 0.1, 'corniche', back='y0')))
        return D
    return body, decor
P1 = piece('piece01', b01, z_parapet_refs=(15.0, TOP, TOP + PB), bossage_slices=(-10.08, 10.08))
def joint(tmp, ADD, CUT):
    body = box(tmp, 'bout', JT[0], JT[1], JT[2], JT[3], 11.0, WY, 'bossage', top='walk'); box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x'); return body, (lambda bm: [])
P2 = piece('piece02', joint, bossage_slices=(10.08,))
n = C.chains('piece01', MA, [((-H, H), -1, 1, GH + 0.25), ((H, H), 1, 1, GH + 0.25)], SLAB - 0.7); print('chains: faces', n)
json.dump(C.LOOPS, open(f'{CF.W}/citadel_t6_loops.json', 'w'))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
for o in list(bpy.data.objects):
    if not any(c.name.startswith('piece') for c in o.users_collection): bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name not in (CF.COLL, 'piece01', 'piece02'): bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

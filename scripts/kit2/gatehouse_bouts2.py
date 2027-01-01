# -*- coding: utf-8 -*-
"""End pieces (piece03, piece04) and corner chain overlay of jerusalem_fort_gatehouse, rebuilt with the kit tools (5 Dec 2026): until now the
gatehouse kept the cleaned old ends and an old chain overlay. Same ends as the gateway (top 4 m of the wall front, x 18..20, merlons of the
kit); chains on the four outer corners of the tower, from the top of the plinth string course (2.8) to the consoles of the crown (22.3),
12 mm off the stone like the towers. usage: python gatehouse_bouts2.py -- <gh2.blend> <out.blend>"""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, '/root/w/geo/kit2'); sys.path.insert(0, '/root/w/geo/gh2')
import gh2_build as G, kit2_lib as K
from gh2_build import box, RI
from mathutils import Vector
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
L = float(os.environ.get('GH_HALF', '10.0')); E = L - 2.0          # 18 Dec (author, doc 32): module of 20 m, ends = last 2 m of the walkway tunnel, without merlons (was L, E = 20, 18)
OZ, CI, PI_, WY = 0.1, -9.3, -0.6, 15.0; SILL, MTOP, CAPH, CAPO = 16.0, 16.8, 0.14, 0.04
TX, YF, YB = 11.0, 6.0, -15.2
bpy.ops.wm.open_mainfile(filepath=BASE); sc = bpy.context.scene
MP = bpy.data.materials['pierre']; MC = bpy.data.materials['chemin']; MA = bpy.data.materials['pierre_a']
for c in list(sc.collection.children): sc.collection.children.unlink(c)
ROOT = bpy.data.collections.new('gatehouse_bouts'); sc.collection.children.link(ROOT)
def merlons(col, cut, x0, x1):
    box(col, 'bahut', x0, x1, PI_, OZ, WY - 0.05, SILL, 'parapet')
    cuts = sorted((2 + 4 * k - 0.5, 2 + 4 * k + 0.5) for k in range(-8, 9)); spans = []; x = x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        centre = round((a + c) / 2, 2); top = MTOP + random.Random(1212 + int(abs(centre) * 100)).uniform(-1, 1) * 0.06
        box(col, 'merlon', a, c, PI_, OZ, SILL - 0.05, top - CAPH + 0.01, 'parapet')
        box(col, 'chaperon', max(a - CAPO, x0), min(c + CAPO, x1), PI_ - CAPO, OZ + CAPO, top - CAPH, top, 'parapet')
def piece(name, build, **kw):
    tmp = bpy.data.collections.new('tmp_' + name); sc.collection.children.link(tmp)
    ADD = bpy.data.collections.new('add_' + name); CUT = bpy.data.collections.new('cut_' + name); tmp.children.link(ADD); tmp.children.link(CUT)
    body, decor = build(tmp, ADD, CUT)
    if not CUT.objects: box(CUT, 'vide', 500, 501, 500, 501, 500, 501, 'x')
    me = G.boolean(body, ADD, CUT); bm, bw, info = K.finish(me, decor, **kw)
    col = bpy.data.collections.new(name); ROOT.children.link(col)
    o1 = K.to_object(bm, name + '_pierre', col, [MP]); o2 = K.to_object(bw, name + '_chemin', col, [MC]) if len(bw.faces) else None
    for o in list(tmp.all_objects): bpy.data.objects.remove(o)
    for c in (ADD, CUT, tmp): bpy.data.collections.remove(c)
    print('BOUT', name, info, K.cg.stats(o1.data)); return o1, o2
def bout(s):
    def b(tmp, ADD, CUT):
        x0, x1 = (E, L) if s > 0 else (-L, -E)
        body = box(tmp, 'bout', x0, x1, -3.0, OZ, 11.0, WY, 'courtine', top='walk')
        if E > 11.0: merlons(ADD, CUT, x0, x1)
        return body, (lambda bm: [('corniche', G.open_box(bm, x0, x1, OZ, OZ + 0.15, 14.75, 15.0, 'corniche', back='y0', ends=False))])      # review v7: the band stopped at x 18 with an open end
    return b
piece('piece04', bout(+1)); piece('piece03', bout(-1))
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); u2 = bm.loops.layers.uv.new('UVMap_1'); EPS = 0.012; WCH = 1.2
def bande(corner, d_along, n_out, gauche, k_var, zs, zt):
    cx, cy = corner; z = zs
    while z < zt - 1e-6:
        k = math.floor(z / 10.08 + 1e-6); z1 = min((k + 1) * 10.08, zt); var = (k + k_var) % 2
        o = Vector((cx + n_out[0] * EPS, cy + n_out[1] * EPS, 0)); a = Vector((d_along[0], d_along[1], 0)) * WCH
        q = [o + Vector((0, 0, z)), o + a + Vector((0, 0, z)), o + a + Vector((0, 0, z1)), o + Vector((0, 0, z1))]
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(Vector((n_out[0], n_out[1], 0))) < 0: f.normal_flip()
        for l in f.loops:
            p = l.vert.co; t = (Vector((p.x, p.y, 0)) - o).dot(a) / (WCH * WCH)
            px = 8 + (p.z - 10.08 * k) * 100 + 1024 * var; py = 3968 - 120 * t if gauche else 3968 + 120 * t
            l[uv].uv = l[u2].uv = (px / 2048, 1 - py / 4096)
        z = z1
for sx in (1, -1):
    fg = sx > 0; kv = 0 if sx > 0 else 1
    bande((sx * TX, YF), (0, -1), (sx, 0), fg, kv, 2.8, 22.3); bande((sx * TX, YF), (-sx, 0), (0, 1), not fg, kv, 2.8, 22.3)              # front corners
    bande((sx * TX, YB), (0, 1), (sx, 0), not fg, kv + 1, 2.8, 22.3); bande((sx * TX, YB), (-sx, 0), (0, -1), fg, kv + 1, 2.8, 22.3)       # city-side corners
me = bpy.data.meshes.new('piece01_chaine'); bm.to_mesh(me); print('BOUT chains: faces', len(bm.faces)); bm.free(); me.materials.append(MA)
c1 = bpy.data.collections.new('piece01'); ROOT.children.link(c1); c1.objects.link(bpy.data.objects.new('piece01_chaine', me))
# ---- 5 Dec (author): wooden leaves at the ground doors, two per door, open at 90 degrees against the reveals (the way in stays free). Rectangular,
# as high as the springing of the arch; vertical planks. Hinged 10 cm behind the outer face, 1.5 m long: they end before the first step.
import kit2_bois as KB
MB = MC.copy(); MB.name = 'bois'; _ti = next(n for n in MB.node_tree.nodes if n.type == 'TEX_IMAGE')
_ti.image = bpy.data.images.load('/root/w/atlas/user_v1/jerusalem_citadel_bois_atlas_diffuse.png'); _ti.image.pack()
Bv = KB.Bois()
for _a, _b, _y, _h in [(xm - 1.55, xm + 1.55, YB, 2.4) for xm in (-8.2, 8.2)]:
    for xa, xb in ((_a + 0.01, _a + 0.08), (_b - 0.08, _b - 0.01)):
        Bv.membre('vantail', [(_y + 0.10, 0.04), (_y + 1.60, 0.04), (_y + 1.60, _h - 0.05), (_y + 0.10, _h - 0.05)], xa, xb, (0, 0, 1), 0)
_ov = K.to_object(Bv.finir(), 'piece01_bois_portes', c1, [MB]); print('door leaves', K.cg.stats(_ov.data))
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); sys.stdout.flush(); os._exit(0)

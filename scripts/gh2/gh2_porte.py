# -*- coding: utf-8 -*-
"""Vantaux de la tour-porte refaits : deux battants propres (boites soudees), UV poses sur l'atlas des vantaux selon
atlas_layout_mk1212.py : V1 = porte entiere vue de l'exterieur, V2 = porte entiere vue de la ville, V3 = chants.
usage : python gh2_porte.py -- <in.blend> <out.blend>"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=SRC)
D = bpy.data.collections['D_reconstruction']; DX = -90.0
o = [x for r in D.children if 'piece02' in r.name for x in r.all_objects if x.type == 'MESH'][0]
AW, AH, PPM = 2048.0, 1024.0, 113.8
W2, H, Y_EXT, Y_INT, JEU = 4.5, 8.5, -1.5, -2.0, 0.0           # demi-largeur, hauteur, face exterieure, face ville, jeu au milieu
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); uv2 = bm.loops.layers.uv.new('UVMap_1'); dv = bm.verts.layers.deform.new()
def leaf(x0, x1, gi):
    v = {(i, j, k): bm.verts.new((x, y, z)) for i, x in enumerate((x0, x1)) for j, y in enumerate((Y_INT, Y_EXT)) for k, z in enumerate((0.0, H))}
    for q in v.values(): q[dv][gi] = 1.0
    F = {'ext': [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)], 'int': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
         'x0': [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], 'x1': [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
         'haut': [(0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1)], 'bas': [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}
    for nom, q in F.items():
        f = bm.faces.new([v[c] for c in q]); f.smooth = True
        for l in f.loops:
            p = l.vert.co
            if nom == 'ext':   upx = (W2 - p.x) / (2 * W2) * 1024.0; vpx = 968.0 - p.z / H * 968.0             # vue de l'exterieur : la droite du spectateur est -X
            elif nom == 'int': upx = 1024.0 + (p.x + W2) / (2 * W2) * 1024.0; vpx = 968.0 - p.z / H * 968.0     # vue de la ville
            else:
                along = p.z if nom in ('x0', 'x1') else (p.x - x0)
                upx = along * PPM; vpx = 968.0 + (Y_EXT - p.y) / (Y_EXT - Y_INT) * 56.0                        # chants : U = longueur, V = epaisseur
            l[uvl].uv = (upx / AW, 1.0 - vpx / AH); l[uv2].uv = l[uvl].uv
leaf(-W2, -JEU, 0); leaf(JEU, W2, 1)
# ---- echarpes (diagonales) de la face ville : de vraies planches inclinees, UV tourne avec la planche
# (une planche droite de l'atlas, zone V3, posee dans le sens de la longueur). Elles recouvrent les diagonales peintes en escalier.
# 16 dec. 2026 : ce script pose les echarpes dans le meme sens sur les deux battants ; celles du battant gauche descendent du pivot vers le joint (a l'envers).
# Elles ont ete retournees dans les trois *_sale.blend par kit2/miroir_echarpes.py : le relancer apres toute regeneration des vantaux.
def zpx(y): return (968.0 - y) / 968.0 * H
LARG, SAIL = 0.28, 0.05
def echarpe(gi, xa, xb, yt, yb):
    """xa, xb : bords du battant vus de la ville (m depuis la gauche) ; yt, yb : haut et bas du panneau en px de la zone V2"""
    zt, zb = zpx(yt), zpx(yb)
    th = math.atan2(zt - zb, (xb - xa) - 0.9); h = LARG / math.sin(th)          # h = longueur de la coupe horizontale
    x1, x2 = xa + 0.06 + h / 2, xb - 0.06 - h / 2
    d = Vector((x2 - x1, zb - zt)).normalized(); n = Vector((-d.y, d.x))
    pts = [(x1 - h / 2, zt), (x1 + h / 2, zt), (x2 + h / 2, zb), (x2 - h / 2, zb)]
    def W3(q, y): return (q[0] - W2, y, q[1])
    A = [bm.verts.new(W3(q, Y_INT)) for q in pts]; B = [bm.verts.new(W3(q, Y_INT - SAIL)) for q in pts]
    for v in A + B: v[dv][gi] = 1.0
    faces = [B] + [[A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]] for i in range(4)]
    o0 = Vector(pts[0])
    for k, vs in enumerate(faces):
        f = bm.faces.new(vs); f.smooth = True; f.normal_update()
        want = Vector((0, -1, 0)) if k == 0 else None
        c = f.calc_center_median(); cen = Vector(((x1 + x2) / 2 - W2, Y_INT - SAIL / 2, (zt + zb) / 2))
        if (want is not None and f.normal.dot(want) < 0) or (want is None and f.normal.dot(c - cen) < 0): f.normal_flip()
        for l in f.loops:
            q = Vector((l.vert.co.x + W2, l.vert.co.z)) - o0
            along = q.dot(d); perp = q.dot(n)
            if k > 0: perp += (Y_INT - l.vert.co.y) * (1 if perp > 0 else -1) * 0.5      # chants : meme planche, bord
            l[uvl].uv = ((10.0 + along * PPM) / AW, 1.0 - (996.0 - (perp + LARG / 2 - LARG / 2) * PPM) / AH); l[uv2].uv = l[uvl].uv
for gi, (xa, xb) in enumerate(((0.0, W2 - JEU), (W2 + JEU, 2 * W2))):
    for yt, yb in ((92, 335), (365, 605), (635, 878)):
        echarpe(gi, xa, xb, yt, yb)
# ---- barre de fermeture : piece a part (groupe "barre"), la plus en retrait cote ville, tenue par 4 crampons en fer
def boite(gi, x0, x1, y0, y1, z0, z1, uvf):
    v = {(i, j, k): bm.verts.new((x, y, z)) for i, x in enumerate((x0, x1)) for j, y in enumerate((y0, y1)) for k, z in enumerate((z0, z1))}
    for q in v.values(): q[dv][gi] = 1.0
    cen = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    for q in ([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
              [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]):
        f = bm.faces.new([v[c] for c in q]); f.smooth = True; f.normal_update()
        if f.normal.dot(f.calc_center_median() - cen) < 0: f.normal_flip()
        for l in f.loops: l[uvl].uv = uvf(l.vert.co, f.normal); l[uv2].uv = l[uvl].uv
ZB = zpx(472.0); HB, EB = 0.30, 0.18                                   # axe de la barre (lu sur l'atlas), hauteur, epaisseur
YB0 = Y_INT - SAIL - 0.02; YB1 = YB0 - EB                              # derriere les echarpes
def uv_barre(p, n):                                                    # planche droite de V3, fil dans la longueur
    t = (p.z - (ZB - HB / 2)) if abs(n.z) < 0.5 else (YB0 - p.y)
    return ((10.0 + (p.x + 3.95) * PPM) / AW, 1.0 - (1012.0 - t * PPM) / AH)
boite(2, -3.95, 3.95, YB1, YB0, ZB - HB / 2, ZB + HB / 2, uv_barre)
def uv_fer(p, n):                                                      # carre de fer peint dans V2 (crampon)
    return ((1024.0 + 84.0 + (p.x % 0.14) / 0.14 * 16.0) / AW, 1.0 - (448.0 + (ZB + 0.22 - p.z) / 0.44 * 44.0) / AH)
for gi, xv in ((0, 0.79), (0, 4.25), (1, 4.98), (1, 8.41)):
    xc = xv - W2
    boite(gi, xc - 0.07, xc + 0.07, YB1 - 0.03, Y_INT, ZB - 0.22, ZB + 0.22, uv_fer)
bm.normal_update()
for e in bm.edges: e.smooth = False; e.seam = True
M = o.matrix_world.copy(); M.translation.x -= DX
me = bpy.data.meshes.new('gatehouse_vantaux'); bm.to_mesh(me); bm.free(); me.transform(M.inverted())
if M.to_3x3().determinant() < 0: me.flip_normals()
mats = list(o.data.materials); o.data = me
for m in mats: me.materials.append(m)
o.name = 'gatehouse_vantaux'
for g in list(o.vertex_groups): o.vertex_groups.remove(g)
o.vertex_groups.new(name='vantail_gauche'); o.vertex_groups.new(name='vantail_droit'); o.vertex_groups.new(name='barre')
print('vantaux : sommets', len(me.vertices), 'faces', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
# ---- rendus : dehors et cote ville
sc = bpy.context.scene; keep = set(D.all_objects)
for x in bpy.data.objects: x.hide_render = x not in keep
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'; sc.render.resolution_x = 1300; sc.render.resolution_y = 1100
w = bpy.data.worlds.new('w2'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.82, 0.86, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40
for nm, pos, tgt in (('ville', (0, -21, 4.6), (0, -2.0, 4.4)), ('ville_biais', (5.5, -9.5, 6.2), (0, -2.0, 4.3))):
    cam.location = (pos[0] + DX, pos[1], pos[2]); d = Vector((tgt[0] + DX, tgt[1], tgt[2])) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/root/w/geo/gh2/r_porte_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

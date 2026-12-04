# -*- coding: utf-8 -*-
"""APERCU (rendu seulement, aucun fichier de jeu) de la tour detruite, sur le principe du vanilla (eastern_fort_tower_c_straight_with_extension,
etat 2) : seul le haut tombe, la base reste jusqu'au chemin de ronde. Sert a juger les sorties hautes et leurs escaliers a l'air libre.
La regle du 03/12 (doc 21, 7.2) dit que les tours ne se detruisent pas : rien n'est exporte tant qu'elle n'est pas changee."""
import sys, os, math
sys.path.insert(0, '/root/w/geo/kit2'); sys.argv = sys.argv[:1]
import destr2 as D2
KD = D2.KD
import bpy, bmesh
from mathutils import Vector
A = '/root/w/atlas/user_v1/jerusalem_citadel_'; OUT = '/root/w/geo/kit2/tour_detruite'; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.environ.get('SRC_D', '/root/w/geo/kit2/tower2_detruit_sale.blend')); sc = bpy.context.scene      # construit par DETRUIT=1 tower2.py
def mat(n, img):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color']); return m
MD = mat('cassure', A + 'cassure_diffuse.png'); MR = mat('gravats', A + 'gravats_diffuse.png'); KD.DMG_MAT = MD
n1 = KD.noise2(4401, 2.0); n2 = KD.noise2(4402, 0.7)
import coupe_tour as CT
from mathutils.bvhtree import BVHTree
T = CT.triangles(); bvh = BVHTree.FromPolygons([p for t in T for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))])
o = bpy.data.objects['piece01_pierre']; o.data.materials.append(MD); mi = len(o.data.materials) - 1; uv = o.data.uv_layers['UVMap']; nb = 0
for p in o.data.polygons:
    r = bvh.find_nearest(p.center)
    if r[0] is not None and r[3] < 0.004 and abs(p.normal.dot(r[1])) > 0.99:
        p.material_index = mi; nb += 1
        for li in p.loop_indices: c = o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv = (c.x / 20.48, c.y / 10.24)       # cassure : 20,48 x 10,24 m par image
print('faces de cassure', nb, 'sur', len(o.data.polygons))
ch = bpy.data.objects.get('piece01_chaine')
if ch:                                                                     # chaines d'angle : chaque bande s'arrete sous la cassure, a l'endroit ou elle est
    bm = bmesh.new(); bm.from_mesh(ch.data); ul = bm.loops.layers.uv['UVMap']; dele = []
    for f in bm.faces:
        zs = sorted(v.co.z for v in f.verts); z0, z1 = zs[0], zs[-1]; xs = [v.co.x for v in f.verts]; ys = [v.co.y for v in f.verts]
        hm = min(CT.h(-(min(xs) + (max(xs) - min(xs)) * t / 6), -(min(ys) + (max(ys) - min(ys)) * t / 6)) for t in range(7)) - 0.04
        if hm <= z0 + 0.05: dele.append(f); continue
        if hm < z1:
            for l in f.loops:
                if l.vert.co.z > z1 - 1e-4: l[ul].uv = (l[ul].uv[0] + (hm - z1) * 100 / 2048, l[ul].uv[1])
            for v in f.verts:
                if v.co.z > z1 - 1e-4: v.co.z = hm
    bmesh.ops.delete(bm, geom=dele, context='FACES'); bm.to_mesh(ch.data); bm.free()
    import chaine_sale; print('chaines : faces', len(ch.data.polygons), '| ecart max au mur', round(chaine_sale.apply(ch, o), 3))
# controle de proprete : aucune lame de pierre sous la cassure (epaisseur de pierre sous chaque face de cassure, le long de sa normale et a la verticale)
ob = bmesh.new(); ob.from_mesh(o.data); bmesh.ops.triangulate(ob, faces=ob.faces); ob.verts.ensure_lookup_table()
bv = BVHTree.FromPolygons([v.co.copy() for v in ob.verts], [[v.index for v in f.verts] for f in ob.faces]); ob.free(); mince = []
for p in o.data.polygons:
    if p.material_index != mi: continue
    for q in [p.center] + [o.data.vertices[i].co * 0.8 + p.center * 0.2 for i in p.vertices]:
        r = bv.ray_cast(q + Vector((0, 0, -0.02)), Vector((0, 0, -1)), 0.6)   # une lame = un dessous de pierre (plafond d'un vide) a moins de 0,6 m sous la cassure
        if r[0] is not None and r[1].z < -0.3: mince.append((round(r[3] + 0.02, 2), [round(c, 2) for c in q]))
print('CONTROLE lames : points de cassure avec un vide a moins de 0,6 m dessous :', len(mince), sorted(mince)[:6])
# gravats : plaques sur le sol du passage (elles ne bouchent pas les seuils), tas au pied de la facade, pans couches
def sol(x, z): return 15.0 - 0.25 + 0.75 * max(0.0, n1(x * 1.7, z * 1.7 + 9))
def pied(x, z): return 2.6 * math.cos(min(1.0, abs(z + 8.5) / 4.0) * math.pi / 2) * math.cos(min(1.0, abs(x) / 8.0) * math.pi / 2) * (0.8 + 0.2 * n2(x, z)) + 0.3 * n1(x, z) - 0.6
# REGLE (auteur, 04/12) : AUCUN decombre sur le sol du passage a 15 m, les unites doivent continuer a marcher au niveau des remparts.
# Les gravats et les pans couches ne vont qu'au pied de la facade, hors de toute plateforme.
g2 = KD.field_obj('gravats_pied', -8.0, 8.0, -12.5, -4.9, pied, step=0.7); b2 = D2.blocks_obj('blocs_pied', (-6.5, 6.5, -11.5, -5.5), 14, 78, pied)
g2.data.materials.clear(); g2.data.materials.append(MR); b2.data.materials.clear(); b2.data.materials.append(MD)
# controle : rien au-dessus des plateformes du fichier tech entre 15,0 et 15,45 m (hauteur minimale de la cassure), hors sol
import cs2rw
d = cs2rw.read(open('/root/w/geo/kit2/jeu_test_tower/jerusalem_fort_tower/jerusalem_fort_tower_tech.cs2.parsed', 'rb').read()); dg = bpy.context.evaluated_depsgraph_get(); tot = hit = 0; lib = 99.0
for pc in d['pieces']:
    for p in pc['destructs'][0]['platforms']['polys']:
        xs = [v[0] for v in p['verts']]; zs = [v[2] for v in p['verts']]; x = min(xs) + 0.25
        while x < max(xs):
            z = min(zs) + 0.25
            while z < max(zs):
                r = sc.ray_cast(dg, Vector((-x, -z, 15.06)), Vector((0, 0, 1)), distance=40.0); tot += 1
                rd = sc.ray_cast(dg, Vector((-x, -z, 15.06)), Vector((0, 0, -1)), distance=2.0); sol_ok = globals().get('sol_ok', 0) + (rd[0] and abs(rd[1].z - 15.0) < 0.01); globals()['sol_ok'] = sol_ok
                if r[0]: hit += r[1].z < 17.0; lib = min(lib, r[1].z - 15.0)
                z += 0.5
            x += 0.5
print('CONTROLE plateformes : points', tot, '| sol visible a 15,0 m sous le point :', globals().get('sol_ok', 0), '| obstacles a moins de 2 m au-dessus du sol :', hit, '| hauteur libre minimale rencontree :', round(lib, 2))
gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go)
sm = bpy.data.materials.new('sol'); sm.use_nodes = True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(sm)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.device = 'CPU'; sc.render.resolution_x = 1400; sc.render.resolution_y = 880
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2; sun.data.angle = 0.05
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35
which = os.environ.get('VUES', 'ville,sorties,cages,ext,cage_pres,cage_flanc').split(',')
for nm, pos, tgt, az in (('ville', (-15, -40, 31), (0, -5, 13), 20), ('sorties', (-10.5, 4.0, 23.5), (1.0, -8.0, 15.3), 150), ('cages', (0.0, -1.0, 24.0), (0.0, -8.6, 15.0), 150), ('cage_pres', (0.3, -2.6, 19.2), (4.6, -8.7, 14.4), 150), ('cage_flanc', (-1.5, -3.0, 20.5), (-5.0, -9.5, 14.0), 150), ('ext', (17, 36, 25), (0, -2, 12), 200)):
    if nm not in which: continue
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (math.radians(48), 0, math.radians(az))
    sc.render.filepath = f'{OUT}/apercu_tour_detruite_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

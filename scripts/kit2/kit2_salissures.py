# -*- coding: utf-8 -*-
"""Masque de salissure d'un modele reconstruit (generique, repris de gh2_salissures.py v5), cuit en 3D (plus de projection par facade) :
1. UVMap_1 = depliage sans recouvrement (smart project, rapport 2:1) ;
2. cuissons Cycles dans cet UV : occlusion ambiante, position et normale monde, couleur de l'atlas (repere les meurtrieres) ;
3. par texel : encrassement des creux (occlusion), coulures sous tout ce qui surplombe (rayon vers le haut : distance au
   surplomb), bande delavee sous les aretes hautes, pied de mur, dessous ; meurtrieres : brun-noir (noir de l'atlas + salissure).
Convention : NOIR = SALE, BLANC = PROPRE.   usage : python kit2_salissures.py -- <in.blend> <out.blend> <collection> <masque.png>"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC, OUT, COLN, MASK = sys.argv[sys.argv.index('--') + 1:][:4]
W_, H_ = 2048, 1024; DX = 0.0; D1 = '/mnt/user-data/uploads/attila modding/jerusalem_remparts/atlas/jerusalem_citadel_dirtmap_v1.png'
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
D = bpy.data.collections[COLN]
OBJS = [x for x in D.all_objects if x.type == 'MESH' and 'chaine' not in x.name]
OBJS.sort(key=lambda x: x.name)
print('objets cuits dans le meme masque :', [x.name for x in OBJS])
# 8 Dec (author: dirt at a junction is baked WITH the neighbour): env VOISINS = json file {KIT: [[blend, 4x4 matrix in the frame of this building], ...]}.
# The neighbours are linked in the scene for the bakes (they occlude: a corner against a neighbour gets dirty, a foot hidden by a neighbour stays as it is) and for the
# rays; they are removed before the file is saved.
NEIGH = []
if os.environ.get('VOISINS'):
    import json
    from mathutils import Matrix
    for fb, mat in json.load(open(os.environ['VOISINS'])).get(os.environ.get('KIT', ''), []):
        with bpy.data.libraries.load(fb) as (src_, dst_): dst_.objects = list(src_.objects)
        for o_ in dst_.objects:
            if o_ is not None and o_.type == 'MESH' and 'chaine' not in o_.name:
                sc.collection.objects.link(o_); o_.matrix_world = Matrix(mat) @ o_.matrix_world; o_.name = 'voisin_' + o_.name; NEIGH.append(o_)
    print('voisins dans la scene :', len(NEIGH), 'objets')
def img(name, f=False):
    i = bpy.data.images.new(name, W_, H_, alpha=False, float_buffer=f); i.colorspace_settings.name = 'Non-Color'; return i
# ---- un materiau de cuisson par materiau d'origine (pierre, chemin), partage par toutes les pieces
MAT = {}
for x in OBJS:
    b0 = x.data.materials[0]
    if b0.name not in MAT:
        m = b0.copy(); m.name = b0.name.split('.')[0] + '_sale_v3'; nt = m.node_tree
        atlas_node = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        tgt = nt.nodes.new('ShaderNodeTexImage'); uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap_1'; nt.links.new(uvn.outputs[0], tgt.inputs[0])
        for n in nt.nodes: n.select = False
        tgt.select = True; nt.nodes.active = tgt
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        MAT[b0.name] = dict(m=m, nt=nt, atlas=atlas_node, tgt=tgt, out=out, surf=out.inputs['Surface'].links[0].from_socket, geo=nt.nodes.new('ShaderNodeNewGeometry'))
    x.data.materials[0] = MAT[b0.name]['m']
    if 'UVMap_1' not in x.data.uv_layers: x.data.uv_layers.new(name='UVMap_1')
    x.data.uv_layers.active = x.data.uv_layers['UVMap_1']
tmp = img('tmp')
for M in MAT.values(): M['tgt'].image = tmp
# ---- 1. depliage sans recouvrement, toutes les pieces ensemble
for x in bpy.data.objects: x.select_set(False)
for x in OBJS: x.select_set(True)
bpy.context.view_layer.objects.active = OBJS[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
for x in OBJS: x.data.uv_layers['UVMap'].active_render = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96; sc.render.bake.margin = 6
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 3.0
def bake(kind, name, f=False, emit=None):
    im = img(name, f)
    for M in MAT.values():
        M['tgt'].image = im
        if emit is not None:
            em = M['nt'].nodes.new('ShaderNodeEmission'); M['nt'].links.new(M[emit[0]].outputs[emit[1]], em.inputs['Color']); M['nt'].links.new(em.outputs[0], M['out'].inputs['Surface'])
    for i, x in enumerate(OBJS):
        for y in bpy.data.objects: y.select_set(False)
        x.select_set(True); bpy.context.view_layer.objects.active = x; sc.render.bake.use_clear = (i == 0)
        bpy.ops.object.bake(type=kind)
    if emit is not None:
        for M in MAT.values(): M['nt'].links.new(M['surf'], M['out'].inputs['Surface'])
    return np.array(im.pixels[:], np.float32).reshape(H_, W_, 4)[::-1]       # origine en haut
AO = bake('AO', 'ao')[..., 0]
P = bake('EMIT', 'pos', True, ('geo', 'Position'))[..., :3]
N = bake('EMIT', 'nor', True, ('geo', 'True Normal'))[..., :3]
COL = bake('EMIT', 'col', True, ('atlas', 'Color'))[..., :3]
cover = np.linalg.norm(N, axis=2) > 0.5
P = P - np.array([DX, 0, 0], np.float32)
print('couverture du masque', round(float(cover.mean()), 3), '| px/m estime', round(math.sqrt(cover.sum() / sum(p.area for x in OBJS for p in x.data.polygons)), 1))
# ---- 2. geometrie pour les rayons
bm = bmesh.new()
for x in D.all_objects:
    if x.type != 'MESH' or 'chaine' in x.name or 'bois' in x.name: continue       # un toit abrite : il ne fait pas de coulures
    b2 = bmesh.new(); b2.from_mesh(x.data); b2.transform(x.matrix_world); bmesh.ops.translate(b2, verts=b2.verts, vec=(-DX, 0, 0)); m2 = bpy.data.meshes.new('t'); b2.to_mesh(m2); bm.from_mesh(m2)
for x in NEIGH:
    if 'bois' in x.name: continue
    b2 = bmesh.new(); b2.from_mesh(x.data); b2.transform(x.matrix_world); m2 = bpy.data.meshes.new('t'); b2.to_mesh(m2); bm.from_mesh(m2)
bvh = BVHTree.FromBMesh(bm)
ys, xs = np.where(cover); dirt = np.zeros((H_, W_), np.float32)
rng = np.random.default_rng(1212)
def noise1(h, f, seed):
    t = h * f; i = np.floor(t).astype(np.int64); fr = t - i; fr = fr * fr * (3 - 2 * fr)
    def r(k): return ((np.sin(k * 127.1 + seed * 311.7) * 43758.5453) % 1.0)
    return r(i) * (1 - fr) + r(i + 1) * fr
up = Vector((0, 0, 1))
TALUS = float(os.environ.get('SAL_TALUS', '0')); TALUS_L = float(os.environ.get('SAL_TALUS_L', '5.0'))          # height of a battered face whose run-off goes down to the foot (0: off)
for y, x in zip(ys, xs):
    p = Vector(P[y, x].tolist()); n = Vector(N[y, x].tolist()); ao = float(AO[y, x]); d = 0.9 * (1 - ao) ** 0.8
    if COL[y, x].mean() < 0.02: dirt[y, x] = 0.6; continue                    # meurtriere : noir de l'atlas + salissure = brun-noir
    if n.z > 0.5: d += 0.10
    elif n.z < -0.5: d += 0.35
    else:
        h = p.x * (-n.y) + p.y * n.x
        col = 0.35 + 0.65 * max(0.0, min(1.0, (0.6 * noise1(np.array(h), 2.6, 1.0) + 0.4 * noise1(np.array(h), 0.7, 2.0) - 0.42) * 2.6))
        r = bvh.ray_cast(p + n * 0.07 + up * 0.03, up, 14.0)                   # surplomb au-dessus ?
        if TALUS and 0.03 < n.z < 0.5 and p.z < TALUS:          # 19 Dec (author): on the battered face the streaks from under the parapet run on down, fading from the top
            d += 0.85 * max(0.0, 1.0 - (TALUS - p.z) / TALUS_L) ** 1.5 * col          # 19 Dec 18:28 (author): fades out completely TALUS_L (5 m) under the parapet          # (the face leans back: a ray straight up misses the cornice below its first metres, so the distance is taken to the top of the batter)
        elif r[0] is not None: d += 0.85 * math.exp(-r[3] / 3.2) * col
        r2 = bvh.ray_cast(p - n * 0.05, up, 6.0)                               # distance a l'arete haute du mur (delave sous les appuis)
        if r2[0] is not None: d += 0.45 * math.exp(-r2[3] / 1.6) * col
        if p.z < 1.6: d += 0.5 * (1.6 - max(p.z, 0.0)) / 1.6 * (0.4 + 0.6 * float(rng.random()))
    dirt[y, x] = d
mask = 255.0 * (1 - np.clip(dirt, 0, 0.96))
val = np.where(cover, mask, 255.0); filled = cover.copy()
for _ in range(8):
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v2 = np.roll(val, (dy, dx), (0, 1)); f2 = np.roll(filled, (dy, dx), (0, 1)); take = (~filled) & f2; val[take] = v2[take]; filled |= f2
from PIL import Image
Image.fromarray(val.astype(np.uint8)).save(MASK)
print('masque : moyenne', round(float(val[cover].mean()), 1), '| part < 200', round(float((val[cover] < 200).mean()), 3), '| part < 120', round(float((val[cover] < 120).mean()), 3))
# ---- 3. materiaux d'apercu : atlas melange a la salissure (dirtmap assombrie x 0,4) selon le masque
mi = bpy.data.images.load(MASK); mi.colorspace_settings.name = 'Non-Color'; mi.pack()
dimg = bpy.data.images.load(D1); dimg.pack()
for M in MAT.values():
    nt = M['nt']; tgt = M['tgt']; atlas_node = M['atlas']; tgt.image = mi
    td = nt.nodes.new('ShaderNodeTexImage'); td.image = dimg; u1 = nt.nodes.new('ShaderNodeUVMap'); u1.uv_map = 'UVMap'; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4, 4, 4)
    nt.links.new(u1.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], td.inputs[0])
    mu = nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs['Fac'].default_value = 1.0; mu.inputs['Color2'].default_value = (0.42, 0.38, 0.33, 1); nt.links.new(td.outputs['Color'], mu.inputs['Color1'])
    inv = nt.nodes.new('ShaderNodeInvert'); nt.links.new(tgt.outputs['Color'], inv.inputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.name = 'melange_salissure'; nt.links.new(inv.outputs['Color'], mix.inputs['Fac'])
    dst = [l.to_socket for l in nt.links if l.from_socket == atlas_node.outputs['Color'] and l.to_node.type == 'BSDF_PRINCIPLED']
    nt.links.new(atlas_node.outputs['Color'], mix.inputs['Color1']); nt.links.new(mu.outputs['Color'], mix.inputs['Color2'])
    for sck in dst: nt.links.new(mix.outputs['Color'], sck)
for i in list(bpy.data.images):
    if i.name in ('tmp', 'ao', 'pos', 'nor', 'col'): bpy.data.images.remove(i)
for x in NEIGH: bpy.data.objects.remove(x)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

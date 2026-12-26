# -*- coding: utf-8 -*-
"""Terre-plein walls: the ground takes the terrain painted in TEd.
18 Dec 2026 (v1, author: 'le sol de ces murs doit mettre la texture du sol TEd et pas une texture definie, comme les low walls'): every floor-atlas mesh got
the material of the ground of the vanilla low wall eastern_fort_small_wall_straight (WeightedMaterial id 86, terrain_blend, int_params [(0,0)], its four
textures temp_barbarian_fort_grass_*). In TEd it showed the grass texture, not the painted terrain.
19 Dec (v2, measured on the vanilla files): the vanilla ground meshes have the vertex colour (1, 1, 1) with ALPHA 0 on every vertex (the damaged soil meshes
alpha 1, or 0..1 at their edges); ours had (0, 0, 0, 1). Read here: the vertex alpha is the weight of the mesh's own texture against the terrain paint.
v2 also keeps the STONE platform behind the parapet: only the triangles behind the platform (game z >= ZSOL, 4.6 m = parapet 0.6 + platform 4.0)
become ground; a floor-atlas mesh that has both is split in two meshes (same material settings, vertices compacted).
20 Dec: SOL_COIN_X=<x> for the terre-plein corner (second face line x = XC, court side x > XC).
Not tested in TEd/game. usage: python sol_terrain.py <file.rigid_model_v2> ...   (in place)"""
import sys, os, copy
import numpy as np
exec(open('/root/w/geo/kit2/fmt_stub.py').read()); import io_scene_rmv2.rmv2_format as F
ZSOL = float(os.environ.get('ZSOL', '4.6')) - 0.02
XC = float(os.environ['SOL_COIN_X']) if os.environ.get('SOL_COIN_X') else None          # 20 Dec: terre-plein corner, x of its second outer face line (external corner: -20)
VAN = '/root/w/vanilla_bas/rigidmodels/buildings/eastern_fort_small_wall_straight/eastern_fort_small_wall_straight_piece01_destruct01.rigid_model_v2'
vm = next(m.material for m in F.load(open(VAN, 'rb').read()).lods[0].models if m.material.material_id == 86 and 'grass' in m.material.get_texture(0))
FIELDS = ('positions', 'normals', 'tangents', 'binormals', 'uv0', 'uv1', 'colours', 'bone_indices', 'bone_weights')
def subset(m, tris):
    me = m.mesh; nv = me.vertex_count; used = np.unique(tris); remap = -np.ones(nv, np.int64); remap[used] = np.arange(len(used))
    n = copy.deepcopy(m); nm = n.mesh
    for f in FIELDS:
        a = getattr(me, f)
        if a is not None and len(a) == nv: setattr(nm, f, np.asarray(a)[used].copy())
    nm.extras = {k: np.asarray(v)[used].copy() for k, v in (me.extras or {}).items()}
    nm.indices = remap[tris].reshape(-1).astype(np.uint16); nm.raw_block = None
    n.declared_vertex_count = None; n.declared_section_size = None
    return n
def to_ground(m):
    mt = m.material; mt.material_id = 86; mt.textures = list(vm.textures); mt.float_params = []; mt.int_params = list(vm.int_params); mt.string_params = []; mt.vec4_params = []
    c = np.asarray(m.mesh.colours, np.float32).copy(); c[:, 0:3] = 1.0; c[:, 3] = 0.0; m.mesh.colours = c; m.mesh.raw_block = None
for p in sys.argv[1:]:
    r = F.load(open(p, 'rb').read()); n_sol = n_split = 0
    SG = -1.0 if ('bridgingcolumn' in os.path.basename(p) and '_left_' in os.path.basename(p)) else 1.0          # a left column is turned half round: its court side is at -z
    for lod in r.lods:
        out = []
        for m in lod.models:
            if 'jerusalem_fort_floor_atlas' not in m.material.get_texture(0): out.append(m); continue
            tris = np.asarray(m.mesh.indices, np.int64).reshape(-1, 3); P = np.asarray(m.mesh.positions)
            g = SG * P[tris][:, :, 2].mean(1) >= ZSOL
            if XC is not None: g &= (P[tris][:, :, 0].mean(1) - XC) >= ZSOL          # corner: also ZSOL inside the second face line x = XC
            if not g.any(): out.append(m); continue
            if g.all(): to_ground(m); out.append(m); n_sol += 1; continue
            a = subset(m, tris[~g]); b = subset(m, tris[g]); to_ground(b); out += [a, b]; n_sol += 1; n_split += 1
        lod.models = out
    open(p, 'wb').write(F.save(r)); print('SOL', p.split('/')[-1], 'sol', n_sol, 'coupes', n_split)

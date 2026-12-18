# -*- coding: utf-8 -*-
"""18 Dec 2026 (terre-plein walls, author: 'le sol de ces murs doit mettre la texture du sol TEd et pas une texture definie, comme les low walls').
Every mesh of the floor atlas (the ground at rampart level, its broken pieces and the ground of the columns) gets the material of the ground of the
vanilla low wall eastern_fort_small_wall_straight: WeightedMaterial id 86 (terrain_blend), int_params [(0,0)], no float params, its four textures
(temp_barbarian_fort_grass_*). Positions, UVs and pivot are ours (vanilla positions are relative to its pivot; ours are in game space with pivot 0).
usage: python sol_terrain.py <file.rigid_model_v2> ...   (in place)"""
import sys, copy
exec(open('/root/w/geo/kit2/fmt_stub.py').read()); import io_scene_rmv2.rmv2_format as F
VAN = '/root/w/vanilla_bas/rigidmodels/buildings/eastern_fort_small_wall_straight/eastern_fort_small_wall_straight_piece01_destruct01.rigid_model_v2'
vm = next(m.material for m in F.load(open(VAN, 'rb').read()).lods[0].models if m.material.material_id == 86 and 'grass' in m.material.get_texture(0))
for p in sys.argv[1:]:
    r = F.load(open(p, 'rb').read()); n = 0
    for lod in r.lods:
        for m in lod.models:
            if 'jerusalem_fort_floor_atlas' not in m.material.get_texture(0): continue
            mt = m.material; mt.material_id = 86; mt.textures = list(vm.textures); mt.float_params = []; mt.int_params = list(vm.int_params); mt.string_params = []; mt.vec4_params = []; n += 1
    open(p, 'wb').write(F.save(r)); print('SOL', p.split('/')[-1], n)

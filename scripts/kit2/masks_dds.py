# -*- coding: utf-8 -*-
"""Per-building dirt masks -> .dds for the pack. Reads the mask packed in each <kit>2_sale.blend (image whose name contains 'dirtmask'),
writes <out>/<key>_dirtmask.png, and prints the ImageMagick command lines that make <key>_dirtmask.dds in the format of the author's own
mask (jerusalem_citadel_bastion_dirtmask.dds: DXT5, full mip chain, grey in RGB and the same grey in alpha).
usage (Blender python): python masks_dds.py -- <out folder> <kit> [<kit> ...]"""
import bpy, sys, os
sys.path.insert(0, '/root/w/geo/kit2')
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; os.makedirs(OUT, exist_ok=True)
import importlib, kit2_cfg as CF
for kit in A[1:]:
    os.environ['KIT'] = kit; importlib.reload(CF); bpy.ops.wm.open_mainfile(filepath=CF.SALE)
    use = {}                                                              # 15 Dec: a blend can hold several mask images (old bake, neighbours'): take the one the visible faces really use, never the first found
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        for sl in o.data.materials:
            if sl and sl.use_nodes:
                for nd in sl.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and 'dirtmask' in nd.image.name.lower(): use[nd.image.name] = use.get(nd.image.name, 0) + len(o.data.polygons)
    im = bpy.data.images[max(use, key=use.get)] if use else None; print('MASK images', kit, use)
    if im is None: print('MASK', kit, 'NO MASK IMAGE'); continue
    p = f'{OUT}/{CF.KEY}_dirtmask.png'; w, h = im.size; n = bpy.data.images.new('tmp', w, h, alpha=True); px = list(im.pixels[:])
    for y in range(4):                                                    # texel at UV (0, 0) white: break faces have no second UV (all at 0, 0) and must stay clean
        for x in range(4):
            i = (y * w + x) * 4; px[i] = px[i + 1] = px[i + 2] = 1.0
    for i in range(0, len(px), 4): px[i + 3] = px[i]                      # alpha = grey, as in the author's mask
    n.pixels[:] = px; n.filepath_raw = p; n.file_format = 'PNG'; n.save(); print('MASK', kit, CF.KEY, (w, h), p)
os._exit(0)

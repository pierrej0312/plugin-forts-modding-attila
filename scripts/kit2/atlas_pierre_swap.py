# replaces the stone atlas packed in blend files by another version of it (same layout): usage python atlas_pierre_swap.py -- <atlas.png> <blend> [<blend> ...]
# 14 Dec 2026: the author repainted jerusalem_fort_stones_atlas_diffuse.tga (file of 10 Dec 23:01 in the Assembly Kit Textures folder, read only) -> /root/w/atlas/user_v2
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; NEW = A[0]
for fb in A[1:]:
    try: bpy.ops.wm.open_mainfile(filepath=fb)
    except Exception as e: print('SWAP ERR', fb); continue
    n = 0
    for im in bpy.data.images:
        if 'pierre_atlas_diffuse' in im.name:
            if im.packed_file: im.unpack(method='REMOVE')
            im.filepath = NEW; im.reload(); im.pack(); n += 1
    if n: bpy.ops.wm.save_as_mainfile(filepath=fb, compress=True)
    print('SWAP', os.path.basename(fb), n, flush=True)
os._exit(0)

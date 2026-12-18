# puts the level-matched dirt masks back into the *_sale.blend files (the lot reads the mask packed there): usage python repack.py -- <mask folder> <k> ...
import bpy, sys, os
sys.path.insert(0, '/root/w/geo/kit2'); W = '/root/w/geo/kit2'
A = sys.argv[sys.argv.index('--') + 1:]; MD = A[0]
ST = {'t4_minaret': 'citadel_t4m2', 'coin_m7_sud': 'citadel_coin7s2', 'coin_m7_nord': 'citadel_coin7n2'}
for k in A[1:]:
    fb = f"{W}/{ST.get(k, 'citadel_%s2' % k)}_sale.blend"; bpy.ops.wm.open_mainfile(filepath=fb)
    im = next((i for i in bpy.data.images if 'dirtmask' in i.name.lower() or 'dirtmask' in (i.filepath or '').lower()), None)
    if im is None: print('REPACK', k, 'NO MASK IMAGE'); continue
    if im.packed_file: im.unpack(method='REMOVE')
    im.filepath = f'{MD}/jerusalem_citadel_fort_{k}_dirtmask.png'; im.reload(); im.colorspace_settings.name = 'Non-Color'; im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=fb, compress=True); print('REPACK', k, tuple(im.size), flush=True)
os._exit(0)

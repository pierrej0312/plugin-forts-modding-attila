# -*- coding: utf-8 -*-
"""Final pass on exported .rigid_model_v2 files: texture paths of the vanilla templates -> the author's atlases.
Names follow the textures the author made in the Assembly Kit (raw_data/art/battle/land/models/architecture/crusader/Textures):
jerusalem_fort_stones_atlas, jerusalem_fort_floor_atlas, jerusalem_fort_wood_atlas (his, same sizes as ours). By the same pattern, for the
textures he has not made yet: jerusalem_fort_breaks_atlas (broken masonry), jerusalem_fort_rubble_atlas, jerusalem_fort_doors_atlas (gate
leaves), jerusalem_fort_corners_atlas (alpha overlay of the corner chains), jerusalem_fort_dirtmap, and one dirt mask per building
<key>_dirtmask (a bridging column takes the mask of its wall). The chain keeps the vanilla names while it works (its tests read 'stonewall' /
'walkway' in the paths), so this runs last, on the delivery folder. Each path sits in a zero-padded field: the new name is written in place,
the file keeps its size. Not tested in game. usage: python retarget_textures.py <folder> [<folder> ...]"""
import sys, os, re, json, collections
MAP = [(b'fort_eastern_walkway_BOIS', b'jerusalem_fort_wood_atlas'), (b'eastern_fort_stonewall_atlas', b'jerusalem_fort_stones_atlas'), (b'fort_eastern_walkway', b'jerusalem_fort_floor_atlas'),
       (b'eastern_damage_bricks_all', b'jerusalem_fort_breaks_atlas'), (b'eastern_wall_rubble', b'jerusalem_fort_rubble_atlas'),
       (b'jerusalem_citadel_vantaux_atlas', b'jerusalem_fort_doors_atlas'), (b'jerusalem_citadel_calques', b'jerusalem_fort_stones_atlas'), (b'jerusalem_fort_corners_atlas', b'jerusalem_fort_stones_atlas'),          # 16 Dec (author): the corner chains read band P9 of the stone atlas (their UVs are there), not a separate corners atlas
       (b'greek_fort_test_dirtmap', b'jerusalem_fort_dirtmap'),
       (b'jerusalem_citadel_pierre_atlas', b'jerusalem_fort_stones_atlas'), (b'jerusalem_citadel_chemin_atlas', b'jerusalem_fort_floor_atlas'), (b'jerusalem_citadel_bois_atlas', b'jerusalem_fort_wood_atlas'),
       (b'jerusalem_citadel_cassure', b'jerusalem_fort_breaks_atlas'), (b'jerusalem_citadel_gravats', b'jerusalem_fort_rubble_atlas')]
def mask_key(folder):
    k = os.path.basename(folder)
    if 'bridgingcolumn' in k:
        k = re.sub(r'_(left|right)$', '', k)
        k = k.replace('_bridgingcolumn', '') if k.startswith('jerusalem_citadel_fort_bridgingcolumn_') and not k.endswith('bridgingcolumn') else k.replace('bridgingcolumn', 'straight')      # citadel walls are not named *_straight_*
    return k.encode()
PRE = b'rigidmodels/buildings/textures/'; tot = collections.Counter(); files = 0
for root in sys.argv[1:]:
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.rigid_model_v2'): continue
            p = os.path.join(dp, f); b = bytearray(open(p, 'rb').read()); n0 = len(b); ch = 0
            MAPF = MAP + [(b'greek_forts_together_large_dirtmask', mask_key(dp) + b'_dirtmask')]
            for m in list(re.finditer(re.escape(PRE) + rb'[A-Za-z0-9_]+\.dds', bytes(b))):
                old = m.group(0); new = old
                for a, c in MAPF:
                    if a in new: new = new.replace(a, c); break
                if new == old: continue
                d = len(new) - len(old); s, e = m.span()
                if d > 0: assert bytes(b[e:e + d]) == b'\0' * d, ('no padding after', old, p)
                b[s:s + max(len(old), len(new))] = new + b'\0' * max(0, -d); ch += 1; tot[next((c for a, c in MAP if c in new), b'<key>_dirtmask').decode()] += 1
            assert len(b) == n0
            if ch: open(p, 'wb').write(bytes(b)); files += 1
print('RETARGET files changed', files, dict(tot))

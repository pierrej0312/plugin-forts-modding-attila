# -*- coding: utf-8 -*-
"""Final pass on exported .rigid_model_v2 files: texture paths of the vanilla templates -> MK1212 atlases (jerusalem_citadel_*).
The chain keeps the vanilla names while it works (its tests read 'stonewall' / 'walkway' in the paths), so this runs last, on the delivery
folder. Each path sits in a zero-padded field: the new name is written in place and the padding adjusted, the file keeps its size.
Not retargeted here: dirt mask and dirt map slots (per-building masks must first be saved as .dds). Not tested in game.
usage: python retarget_textures.py <folder> [<folder> ...]"""
import sys, os, re, json, collections
MAP = [(b'fort_eastern_walkway_BOIS', b'jerusalem_citadel_bois_atlas'), (b'eastern_fort_stonewall_atlas', b'jerusalem_citadel_pierre_atlas'), (b'fort_eastern_walkway', b'jerusalem_citadel_chemin_atlas'),
       (b'eastern_damage_bricks_all', b'jerusalem_citadel_cassure'), (b'eastern_wall_rubble', b'jerusalem_citadel_gravats')]
PRE = b'rigidmodels/buildings/textures/'; tot = collections.Counter(); files = 0
for root in sys.argv[1:]:
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.rigid_model_v2'): continue
            p = os.path.join(dp, f); b = bytearray(open(p, 'rb').read()); n0 = len(b); ch = 0
            for m in list(re.finditer(re.escape(PRE) + rb'[A-Za-z0-9_]+\.dds', bytes(b))):
                old = m.group(0); new = old
                for a, c in MAP:
                    if a in new: new = new.replace(a, c); break
                if new == old: continue
                d = len(new) - len(old); s, e = m.span()
                if d > 0: assert bytes(b[e:e + d]) == b'\0' * d, ('no padding after', old, p)
                b[s:s + max(len(old), len(new))] = new + b'\0' * max(0, -d); ch += 1; tot[next(c for a, c in MAP if c in new).decode()] += 1
            assert len(b) == n0
            if ch: open(p, 'wb').write(bytes(b)); files += 1
print('RETARGET files changed', files, dict(tot))

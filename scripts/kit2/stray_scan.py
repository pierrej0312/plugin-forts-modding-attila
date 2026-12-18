# -*- coding: utf-8 -*-
"""Lists every mesh object of the given .blend files that has a vertex further than 100 m from the origin (in plan) or below the foundations (-18.5 m).
Found on 13 Dec 2026: a dummy boolean operand parked at 600 m had stayed in a delivered joint tile.
usage: blender-python stray_scan.py -- <file.blend> [<file.blend> ...]     (no file: every *_sale.blend and *2.blend of the current folder)"""
import bpy, sys, glob
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
n = 0
for f in A or sorted(glob.glob('*_sale.blend') + glob.glob('*2.blend')):
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.vertices:
            m = max(max(abs(v.co.x), abs(v.co.y)) for v in o.data.vertices); z = min(v.co.z for v in o.data.vertices)
            if m > 100 or z < -18.5: n += 1; print('STRAY', f, o.name, 'faces', len(o.data.polygons), 'max |x| or |y|', round(m, 1), 'min z', round(z, 1))
print('STRAY objects:', n)

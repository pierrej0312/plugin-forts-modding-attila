# -*- coding: utf-8 -*-
"""Puts the rebuilt gatehouse (older chain geo/gh2: gh2_main -> gh2_salissures -> gh2_porte) into the layout the kit2 tools expect:
collection jerusalem_fort_gatehouse_reconstruction with child collections piece01..piece04, objects pieceNN_pierre / _chemin / _chaine,
piece02_vantaux, world transforms applied (model centred on x = 0). usage: python gatehouse_kit.py -- <gh_porte.blend> <out.blend> [<bouts.blend>]"""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = A[:2]; BOUTS = A[2] if len(A) > 2 else None      # BOUTS: blend written by gatehouse_bouts2.py (new ends and chains)
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
D = bpy.data.collections['D_reconstruction']; KEY = 'jerusalem_fort_gatehouse'
ROOT = bpy.data.collections.new(KEY + '_reconstruction'); sc.collection.children.link(ROOT); keep = []
for top in D.children:
    pn = next(p for p in ('piece01', 'piece02', 'piece03', 'piece04') if p in top.name); col = bpy.data.collections.new(pn); ROOT.children.link(col)
    for o in [o for o in top.all_objects if o.type == 'MESH']:
        if BOUTS and (pn in ('piece03', 'piece04') or 'chaine' in o.name): continue
        M = o.matrix_world.copy(); me = o.data.copy(); me.transform(M)
        if M.to_3x3().determinant() < 0: me.flip_normals()
        cx = sum(v.co.x for v in me.vertices) / len(me.vertices); dx = 90.0 if cx < -67.5 else 45.0      # the old chain leaves the rebuilt meshes at x -90 and the reused ones at x -45
        for v in me.vertices: v.co.x += dx
        mat = o.data.materials[0].name if o.data.materials else ''
        kind = 'vantaux' if 'vantaux' in o.name or mat == 'vantaux' else 'chaine' if 'chaine' in o.name else 'chemin' if 'chemin' in mat else 'pierre'
        n = bpy.data.objects.new(f'{pn}_{kind}', me); col.objects.link(n); keep.append(n)
        for g in o.vertex_groups:
            ng = n.vertex_groups.new(name=g.name.split('.')[0])
        for v in o.data.vertices:
            for ge in v.groups: n.vertex_groups[ge.group].add([v.index], ge.weight, 'REPLACE')
        for m in o.modifiers:
            if m.type == 'TRIANGULATE': t = n.modifiers.new('export_triangles', 'TRIANGULATE'); t.min_vertices = 5
for o in [o for o in bpy.data.objects if o not in keep]: bpy.data.objects.remove(o)
if BOUTS:
    with bpy.data.libraries.load(BOUTS) as (src, dst): dst.objects = [n for n in src.objects if n in ('piece03_pierre', 'piece03_chemin', 'piece04_pierre', 'piece04_chemin', 'piece01_chaine', 'piece01_bois_portes')]
    for n in dst.objects:
        pn = n.name[:7]; bpy.data.collections[pn].objects.link(n); keep.append(n)
        for i, m in enumerate(n.data.materials):          # same material datablocks as the rest of the model
            base = bpy.data.materials.get(m.name.split('.')[0])
            if base and base is not m: n.data.materials[i] = base
for c in [c for c in bpy.data.collections if c != ROOT and c.name not in ('piece01', 'piece02', 'piece03', 'piece04')]: bpy.data.collections.remove(c)
xs = [v.co.x for o in keep for v in o.data.vertices]; ys = [v.co.y for o in keep for v in o.data.vertices]; zs = [v.co.z for o in keep for v in o.data.vertices]
print('GATEHOUSE_KIT', [(o.name, len(o.data.polygons), [g.name for g in o.vertex_groups]) for o in keep], 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
for o in keep: print('GK', o.name, 'x %.2f..%.2f' % (min(v.co.x for v in o.data.vertices), max(v.co.x for v in o.data.vertices)))
assert abs(min(xs) + max(xs)) < 0.05, 'model not centred'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); sys.stdout.flush(); os._exit(0)

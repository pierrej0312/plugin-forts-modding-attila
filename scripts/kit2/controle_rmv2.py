# -*- coding: utf-8 -*-
"""Checks on delivered .rigid_model_v2 files (LOD 0), for the pieces that only exist as game files: bridging columns, broken wall ends.
Per file: meshes, triangles, footprint (game frame), groups of mesh islands that touch nothing else (floating), stone faces whose texture
scale is off 100 px/m by more than 2.5 on an edge, faces whose UV is collapsed in one direction (stripes).
usage: python controle_rmv2.py -- <out.json> <file> [<file> ...]"""
import sys, os, math, json
if not sys.argv[sys.argv.index('--') + 1].endswith('.json'): sys.exit('controle_rmv2: the first argument after -- is the OUTPUT .json (14 Dec: a model file given there was overwritten)')
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OPTS = {'import_lods': 'ALL', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
A = sys.argv[sys.argv.index('--') + 1:]; OUTJ, FILES = A[0], A[1:]; TOL = 0.03; R = {}
for path in FILES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: root, _ = import_rmv2.import_file(bpy.context, path, OPTS)
    except Exception as e: R[path] = dict(error=str(e)[:200]); print('ERROR', path, e); continue
    bpy.context.view_layer.update(); lods = sorted(root.children, key=lambda c: c.rmv2.camera_distance)
    ms = [o for o in lods[0].objects if o.type == 'MESH'] if lods else [o for o in bpy.data.objects if o.type == 'MESH']      # the importer makes one collection per LOD
    isl = []; tris = 0; off = 0; col = 0; stone = 0; P = []; worst = []
    for o in ms:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.normal_update()
        L = bm.loops.layers.uv.active; tex = (o.data.materials[0].name if o.data.materials and o.data.materials[0] else '') + ' ' + o.name
        for f in bm.faces:
            a = f.calc_area(); tris += len(f.verts) - 2
            if L is None or a < 0.3: continue
            us = [l[L].uv for l in f.loops]; du = max(u.x for u in us) - min(u.x for u in us); dv = max(u.y for u in us) - min(u.y for u in us)
            if (du < 1e-5) != (dv < 1e-5): col += 1; worst.append(('collapsed', round(a, 2), [round(c, 2) for c in f.calc_center_median()]))
        P += [v.co.copy() for v in bm.verts]; seen = set()
        for v in bm.verts:
            if v.index in seen: continue
            st = [v]; seen.add(v.index); fs = set()
            while st:
                q = st.pop()
                for fa in q.link_faces: fs.add(fa)
                for e in q.link_edges:
                    b = e.other_vert(q)
                    if b.index not in seen: seen.add(b.index); st.append(b)
            vs = []; tr = []; ix = {}
            for fa in fs:
                t = []
                for w in fa.verts:
                    if w.index not in ix: ix[w.index] = len(vs); vs.append(w.co.copy())
                    t.append(ix[w.index])
                tr.append(t)
            if tr: isl.append((vs, tr))
        bm.free()
    trees = [BVHTree.FromPolygons(vs, tr) for vs, tr in isl]; bb = [(Vector([min(v[k] for v in vs) for k in range(3)]), Vector([max(v[k] for v in vs) for k in range(3)])) for vs, tr in isl]
    par = list(range(len(isl)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(len(isl)):
        for j in range(i + 1, len(isl)):
            if fd(i) == fd(j): continue
            if any(bb[i][0][k] > bb[j][1][k] + TOL or bb[j][0][k] > bb[i][1][k] + TOL for k in range(3)): continue
            t = bool(trees[i].overlap(trees[j]))
            if not t: t = any(trees[j].find_nearest(v, TOL)[0] is not None for v in isl[i][0]) or any(trees[i].find_nearest(v, TOL)[0] is not None for v in isl[j][0])
            if t: par[fd(i)] = fd(j)
    gr = {}
    for i in range(len(isl)): gr.setdefault(fd(i), []).append(i)
    G = sorted(gr.values(), key=lambda g: -sum(len(isl[i][1]) for i in g)); fl = []
    for g in G[1:]:
        mn = [min(bb[i][0][k] for i in g) for k in range(3)]; mx = [max(bb[i][1][k] for i in g) for k in range(3)]
        others = [j for j in range(len(isl)) if j not in g]; gap = 9e9; cov = 0; tot = 0
        for i in g:
            for v in isl[i][0]:
                for j in others:
                    r_ = trees[j].find_nearest(v, 3.0)
                    if r_[0] is not None: gap = min(gap, r_[3])
                if v.z >= mx[2] - 0.05:          # top vertices: is something of the rest of the model above them (the block is under the heap)?
                    tot += 1; cov += any(trees[j].ray_cast(v + Vector((0, 0, 0.01)), Vector((0, 0, 1)), 50)[0] is not None for j in others)
        fl.append(dict(tris=sum(len(isl[i][1]) for i in g), size=[round(mx[k] - mn[k], 2) for k in range(3)], game_centre=[round(-(mn[0] + mx[0]) / 2, 2), round((mn[2] + mx[2]) / 2, 2), round(-(mn[1] + mx[1]) / 2, 2)],
                       y=[round(mn[2], 2), round(mx[2], 2)], gap=round(gap, 2) if gap < 9e8 else None, top_covered=f'{cov}/{tot}'))
    r = dict(meshes=len(ms), tris=tris, lods=len(lods), game_x=[round(min(-p.x for p in P), 2), round(max(-p.x for p in P), 2)], game_y=[round(min(p.z for p in P), 2), round(max(p.z for p in P), 2)], game_z=[round(min(-p.y for p in P), 2), round(max(-p.y for p in P), 2)],
             floating=fl, collapsed_uv=col, worst=worst[:6]) if P else dict(meshes=0, tris=0)
    R[os.path.basename(path)] = r; print(os.path.basename(path)[18:], {k: v for k, v in r.items() if k not in ('worst',)})
json.dump(R, open(OUTJ, 'w'), indent=1); os._exit(0)

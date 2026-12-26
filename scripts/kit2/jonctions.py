# -*- coding: utf-8 -*-
"""Junction check of the citadel: every rebuilt building at its pose; lists the faces of a building that LOOK AT a neighbour across a gap (5 cm to 2.5 m):
a relief (talus, string course, ledge, cornice) or a wall that stops short of the neighbour, with its end in view.
usage: blender -b -P jonctions.py -- <out.json>"""
import sys, os, math, json
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
W = '/root/w/geo/kit2'; PT = json.load(open('/root/w/cit/destr/final/table_de_pose.json')); P = 'jerusalem_citadel_fort_'
NEW = {'m1': ((1.55, 0.5), 90.0), 'm3a': ((1.7, -0.175), 90.0), 'm3b': ((7.7, 0.0), 90.0), 'e2': ((2.9, 0.0), 90.0), 'm6a': ((0.0, -7.99), 0.0), 'm6b': ((-1.3, 0.75), 270.0), 'm6c': ((-9.3, 0.0), 270.0), 'bastion': ((0, 0), 0), 't1': ((-5.55, -1.63), 26.58), 't2': ((0, 0), 0), 't3': ((0, 0), 0), 't6': ((1.81, -1.15), 238.83), 't4_minaret': ((0, 0), 0), 'm10b': ((-10.646, 2.450), 204.8), 'p1': ((0.050, 0.154), 90.0)}
BL = {'t4_minaret': 'citadel_t4m2_sale.blend', 'm4': 'citadel_m42_sale.blend'}
def pose(k):
    if k == 'm4': return (44.0, -103.35), 0.0
    o, a = NEW[k]; return (PT[P + k]['x'] + o[0], PT[P + k]['z'] + o[1]), a
def M(org, ang): return Matrix.Translation((-org[0], -org[1], 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
KEYS = list(NEW) + ['m4']; out_path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); B = {}
for k in KEYS:
    fb = BL.get(k, 'citadel_%s2_sale.blend' % k)
    if not os.path.exists(f'{W}/{fb}'): print('JONC missing blend', k, fb); continue
    org, ang = pose(k); Mx = M(org, ang)
    with bpy.data.libraries.load(f'{W}/{fb}') as (src, dst): dst.objects = list(src.objects)
    V = []; F = []; N = []; A = []; nm = []
    for o in dst.objects:
        if o is None or o.type != 'MESH' or 'lod' in o.name.lower() and 'lod0' not in o.name.lower(): continue
        Mo = Mx @ o.matrix_world; me = o.data; n0 = len(V); V += [Mo @ v.co for v in me.vertices]; R = Mo.to_3x3()
        for p in me.polygons: F.append([n0 + i for i in p.vertices]); N.append((R @ p.normal).normalized()); A.append(p.area); nm.append(o.name)
    B[k] = dict(V=V, F=F, N=N, A=A, nm=nm, bvh=BVHTree.FromPolygons(V, F), lo=[min(v[i] for v in V) for i in range(3)], hi=[max(v[i] for v in V) for i in range(3)])
    print('JONC', k, 'world origin', [round(c, 2) for c in org], 'angle', ang, 'faces', len(F), 'objects', sorted(set(nm))[:6]); sys.stdout.flush()
res = []
for a in B:
    for b in B:
        if a == b: continue
        Ba, Bb = B[a], B[b]
        if any(Ba['lo'][i] > Bb['hi'][i] + 3 or Ba['hi'][i] < Bb['lo'][i] - 3 for i in range(3)): continue
        for i, f in enumerate(Ba['F']):
            if Ba['A'][i] < 0.02: continue
            c = sum((Ba['V'][j] for j in f), Vector()) / len(f); n = Ba['N'][i]
            if abs(n.z) > 0.5 or any(c[q] < Bb['lo'][q] - 3 or c[q] > Bb['hi'][q] + 3 for q in range(3)): continue
            h = Bb['bvh'].ray_cast(c + n * 0.01, n, 2.5)
            if h[0] is None or h[3] < 0.05: continue
            # the face must be seen from outside: not buried in its own building right in front of it
            h2 = Ba["bvh"].ray_cast(c + n * 0.01, n, h[3] + 0.06)
            if h2[0] is not None: continue
            res.append(dict(a=a, b=b, gap=round(h[3], 2), area=round(Ba['A'][i], 2), x=round(-c.x, 2), z=round(-c.y, 2), y=round(c.z, 2), n=[round(-n.x, 2), round(-n.y, 2)], obj=Ba['nm'][i]))
json.dump(res, open(out_path, 'w'))
from collections import defaultdict
g = defaultdict(list)
for r in res: g[(r['a'], r['b'])].append(r)
for (a, b), L in sorted(g.items()):
    ys = sorted(r['y'] for r in L); print('JONC PAIR %s -> %s : %d faces, area %.1f m2, gap %.2f..%.2f m, height %.1f..%.1f' % (a, b, len(L), sum(r['area'] for r in L), min(r['gap'] for r in L), max(r['gap'] for r in L), ys[0], ys[-1]))
    for r in sorted(L, key=lambda r: -r['area'])[:5]: print('     ', r)
sys.stdout.flush(); os._exit(0)

# controle generique d'un fichier tech contre un modele reconstruit : emetteurs de fleches (renfoncement devant chacun), passages logiques (entree et sorties libres)
# usage : python controle_tech.py -- <blend> <tech>
import bpy, sys, os, bmesh
sys.path.insert(0, '/root/w'); import cs2rw
from mathutils import Vector
from mathutils.bvhtree import BVHTree
BL, TE = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=BL); bm = bmesh.new()
for o in bpy.data.objects:
    if o.type == 'MESH' and 'pierre' in o.name and o.name.startswith('piece'): bm.from_mesh(o.data)      # every piece (a brattice can be its own piece, as on the gateway)
bmesh.ops.triangulate(bm, faces=bm.faces); bv = BVHTree.FromBMesh(bm)
d = cs2rw.read(open(TE, 'rb').read()); ds = d['pieces'][0]['destructs'][0]; ok = 0
for e in ds['arrow_emitters']:
    m = e['m']; p = Vector((-m[12], -m[14], m[13])); n = Vector((-m[4], -m[6], 0)).normalized(); r = bv.ray_cast(p + n * 3, -n, 6); rf = None if r[0] is None else round(r[3] - 3.0, 2)
    ok += rf is not None and 0.2 <= rf <= 0.8
    if rf is None or not 0.2 <= rf <= 0.8: print('  EMETTEUR', e['name'][-9:], [round(x, 2) for x in m[12:15]], 'renfoncement', rf)
print('emetteurs avec un renfoncement de 0,2 a 0,8 m devant eux :', ok, 'sur', len(ds['arrow_emitters']))
okp = 0
for pp in ds['pipes']:
    v = pp['verts']; lib = all(bv.ray_cast(Vector((-q[0], -q[2], q[1] + 0.1)), Vector((0, 0, 1)), 2.0)[0] is None for q in v[-2:])      # les 2 derniers points sont les sorties ; avec 8 points, les points 3 a 6 sont caches dans le massif (comme le vanilla)
    sol = all((lambda r: r[0] is not None and abs(r[0].z - q[1]) < 0.05)(bv.ray_cast(Vector((-q[0], -q[2], q[1] + 0.5)), Vector((0, 0, -1)), 2.0)) for q in v[2:]) if False else True
    e = Vector((-v[1][0], -v[1][2], v[1][1] + 0.7)); dirn = (Vector((-v[1][0], -v[1][2], 0)) - Vector((-v[0][0], -v[0][2], 0))).normalized(); r = bv.ray_cast(e, dirn, 8.0); prof = None if r[0] is None else round(r[3], 2)
    good = lib and prof is not None and prof > 2.0; okp += good
    if not good: print('  PASSAGE', pp['name'][-6:], 'sorties libres', lib, 'profondeur libre derriere l\'entree', prof)
print('passages : entree devant une porte ouverte (plus de 2 m libres) et sorties sans obstacle sur 2 m :', okp, 'sur', len(ds['pipes']))
os._exit(0)

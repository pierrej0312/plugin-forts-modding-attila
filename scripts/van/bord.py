import sys, os, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
F={'vanilla':'/root/w/eastern_fort_straight/game_files/eastern_fort_straight_piece01_destruct02','nouveau':'/root/w/geo/kit2/jeu_test/jerusalem_fort_straight/jerusalem_fort_straight_piece01_destruct02'}
XS=(-9.5,-8.5,-7.5,-6,-4,-2,0,2,4,6,7.5,8.5,9.5); R={}
for nm,f in F.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root,_=import_rmv2.import_file(bpy.context,f+'.rigid_model_v2',OPTS); lod0=sorted(root.children,key=lambda c:c.rmv2.camera_distance)[0]; bm=bmesh.new()
    for o in lod0.objects:
        b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); me=bpy.data.meshes.new('t'); b2.to_mesh(me); bm.from_mesh(me)
    bvh=BVHTree.FromBMesh(bm); low={}; deep={}
    for x in XS:
        lo=None; dm=0
        for y in np.arange(3.0,15.01,0.25):
            r=bvh.ray_cast(Vector((-x,6.0,y)),Vector((0,-1,0)),30)          # depuis l'exterieur (z jeu -6) vers la ville
            d=None if r[0] is None else -r[0].y                               # z jeu du premier impact
            if d is None or d>0.6:
                if lo is None: lo=float(y)
                dm=max(dm, 99 if d is None else d)
        low[x]=lo; deep[x]=round(dm,1)
    R[nm]=dict(bas_de_la_breche_m=low,recul_max_m=deep); print(nm,'bas de la breche par x :',low); print('   recul max (m) :',deep)
json.dump(R,open('/root/w/geo/van/bord_breche.json','w'),indent=1)
sys.stdout.flush(); os._exit(0)

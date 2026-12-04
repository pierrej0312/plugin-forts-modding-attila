import sys, os, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np, cs2rw
V='/root/w/eastern_fort_straight/game_files/eastern_fort_straight_'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('piece01_destruct01','piece01_destruct02','piece01_destruct03','piece02_destruct01','piece02_destruct02','piece03_destruct01','piece03_destruct02','piece02_destruct01_anim'):
    root,_=import_rmv2.import_file(bpy.context,V+f+'.rigid_model_v2',OPTS); lod0=sorted(root.children,key=lambda c:c.rmv2.camera_distance)[0]
    print(f)
    for o in lod0.objects:
        co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=np.stack([-co[:,0],co[:,2],-co[:,1]],1)   # -> repere jeu (x, y haut, z)
        t=[s.path.split('/')[-1] for s in o.rmv2.textures if s.path][:1]
        print('   %-40s tris %4d  x %6.2f..%6.2f  y %6.2f..%6.2f  z %6.2f..%6.2f'%(t[0] if t else '?',sum(len(p.vertices)-2 for p in o.data.polygons),g[:,0].min(),g[:,0].max(),g[:,1].min(),g[:,1].max(),g[:,2].min(),g[:,2].max()))
d=cs2rw.read(open(V+'tech.cs2.parsed','rb').read())
print('cles racine',[k for k in d.keys()])
for pc in d['pieces']:
    print(pc['name'],{k:(v if not hasattr(v,'__len__') or isinstance(v,str) else len(v)) for k,v in pc.items() if k!='destructs'})
    for i,ds in enumerate(pc['destructs']):
        print('   etat',i+1,ds.get('name'),'bbox',np.round(ds.get('bbox'),2).tolist() if ds.get('bbox') is not None else None,'plateformes',len(ds['platforms']['polys']),'ef',len(ds['eflines']),'refs',ds.get('file_refs'))
for m in ('piece01_destruct01.meta','piece01_destruct01_anim.meta','piece02_destruct01.meta','piece02_destruct01_anim.meta','piece01_destruct02.meta'):
    print('---',m); print(open(V+m,errors='replace').read()[:900])
sys.stdout.flush(); os._exit(0)

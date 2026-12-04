import sys, os, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np, cs2rw
B='/root/w/vanilla_bc/eastern_fort_bridgingcolumn_'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('left_piece01_destruct01','left_piece01_destruct01_anim','left_piece01_destruct02','right_piece01_destruct01','right_piece01_destruct01_anim','right_piece01_destruct02'):
    root,_=import_rmv2.import_file(bpy.context,B+f+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    print(f,'lods',len(lods))
    for o in lods[0].objects:
        if not len(o.data.vertices): print('   vide'); continue
        co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=np.stack([-co[:,0],co[:,2],-co[:,1]],1)
        t=[s.path.split('/')[-1] for s in o.rmv2.textures if s.path][:1]
        print('   %-44s tris %4d  x %6.2f..%6.2f  y %6.2f..%6.2f  z %6.2f..%6.2f'%(t[0] if t else '?',sum(len(p.vertices)-2 for p in o.data.polygons),g[:,0].min(),g[:,0].max(),g[:,1].min(),g[:,1].max(),g[:,2].min(),g[:,2].max()))
def dump(path):
    d=cs2rw.read(open(path,'rb').read())
    print('=====',os.path.basename(path),{k:(v if isinstance(v,(int,float,str)) else '..') for k,v in d.items() if k!='pieces'})
    for pc in d['pieces']:
        print(pc['name'],{k:(v if not hasattr(v,'__len__') or isinstance(v,str) else len(v)) for k,v in pc.items() if k!='destructs'})
        for i,ds in enumerate(pc['destructs']):
            print('   etat',i+1,{k:(v if isinstance(v,(int,float,str)) else (len(v) if hasattr(v,'__len__') else v)) for k,v in ds.items() if k not in('file_refs',)})
            for fr in ds.get('file_refs',[]): print('      ref',fr['key'],fr['file'],'pos',np.round(fr['m'][12:15],2).tolist(),'m',np.round(fr['m'][:12],2).tolist(),fr['u'])
dump(B+'left_tech.cs2.parsed'); dump(B+'right_tech.cs2.parsed')
dump('/root/w/eastern_fort_straight/game_files/eastern_fort_straight_tech.cs2.parsed')
for m in ('right_piece01_destruct01.meta','right_piece01_destruct01_anim.meta'):
    print('---',m); print(repr(open(B+m,'rb').read()[:700]))
sys.stdout.flush(); os._exit(0)

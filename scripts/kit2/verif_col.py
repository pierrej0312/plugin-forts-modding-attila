import sys, os, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np, cs2rw
C='/root/w/geo/kit2/colonnes/'; OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True); R={}
def mes(f):
    root,_=import_rmv2.import_file(bpy.context,f,OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance); d={}
    for o in lods[0].objects:
        if not len(o.data.vertices): continue
        co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=np.stack([-co[:,0],co[:,2],-co[:,1]],1)
        t=[s.path.split('/')[-1] for s in o.rmv2.textures if s.path][0].replace('_diffuse.dds','')
        e=d.setdefault(t,dict(tris=0,lo=g.min(0),hi=g.max(0))); e['tris']+=sum(len(p.vertices)-2 for p in o.data.polygons); e['lo']=np.minimum(e['lo'],g.min(0)); e['hi']=np.maximum(e['hi'],g.max(0))
    return len(lods),{t:dict(tris=e['tris'],x=[round(float(e['lo'][0]),2),round(float(e['hi'][0]),2)],y=[round(float(e['lo'][1]),2),round(float(e['hi'][1]),2)],z=[round(float(e['lo'][2]),2),round(float(e['hi'][2]),2)]) for t,e in d.items()}
for side in ('right','left'):
    n=f'jerusalem_fort_bridgingcolumn_{side}'
    for st in ('piece01_destruct01','piece01_destruct02','piece01_destruct01_anim'):
        R[f'{side}_{st}']=mes(f'{C}{n}/{n}_{st}.rigid_model_v2')
    R[side+'_fichiers']=sorted(os.listdir(C+n))
R['mur_destruct03']=mes(C+'jerusalem_fort_straight/jerusalem_fort_straight_piece01_destruct03.rigid_model_v2')
d=cs2rw.read(open(C+'jerusalem_fort_straight/jerusalem_fort_straight_tech.cs2.parsed','rb').read())
R['tech_test']=[(ds['name'],fr['key'],fr['file'],[round(float(v),2) for v in fr['m'][12:15]]) for pc in d['pieces'] for ds in pc['destructs'] for fr in ds.get('file_refs',[])]
o=open('/root/w/kit_final/jerusalem_fort_straight/jerusalem_fort_straight_tech.cs2.parsed','rb').read(); n=open(C+'jerusalem_fort_straight/jerusalem_fort_straight_tech.cs2.parsed','rb').read()
R['tech_octets']=dict(kit=len(o),test=len(n),ecart_attendu=2*2*(len('jerusalem')-len('eastern')))
json.dump(R,open(C+'verif_colonnes.json','w'),indent=1); print(json.dumps(R,indent=0)); sys.stdout.flush(); os._exit(0)

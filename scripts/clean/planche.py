import bpy, sys, os, math
import numpy as np
from mathutils import Vector as V
sys.path.insert(0,'/root/w/geo/clean'); import clean_geo as cg
blend=sys.argv[-1]
D={}
for col,dx in (('A_livre_uv_v1',0.0),('C_geometrie_nettoyee',-45.0)):
    bpy.ops.wm.open_mainfile(filepath=blend)
    objs=[o for r in bpy.data.collections[col].children if 'piece02' not in r.name for o in r.all_objects if o.type=='MESH' and 'chaine' not in o.name]
    T,_=cg.tri_arrays(objs); T=T-np.array([dx,0,0]); HF,HB=cg.ext_hits(T,T)
    D[col]=(T,HF,HB); print(col,'tris',len(T),'vus seulement de dos',int(((HB>0)&(HF==0)).sum()),'vus des deux cotes',int(((HB>0)&(HF>0)).sum()),'impacts envers',int(HB.sum()))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.render.resolution_x=1300; sc.render.resolution_y=950
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
mats=[]
for nm,c in (('ok',(0.75,0.75,0.72,1)),('dos',(1,0.03,0.03,1)),('deux',(1,0.55,0.0,1))):
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=c
    if nm!='ok': b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=0.7
    mats.append(m)
for col,(T,HF,HB) in D.items():
    me=bpy.data.meshes.new(col); me.from_pydata([tuple(p) for t in T for p in t],[],[(3*k,3*k+1,3*k+2) for k in range(len(T))])
    for m in mats: me.materials.append(m)
    for k in range(len(T)): me.polygons[k].material_index=1 if (HB[k]>0 and HF[k]==0) else 2 if HB[k]>0 else 0
    ob=bpy.data.objects.new(col,me); sc.collection.objects.link(ob)
    for o in sc.collection.objects:
        if o.type=='MESH': o.hide_render=(o is not ob)
    for nm,pos,tgt in (('ext',(22,48,8),(0,0,10)),('dessus',(-40,-62,50),(0,-4,10))):
        cam.location=pos; d=V(tgt)-V(pos); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        sc.render.filepath='/root/w/geo/clean/pl_%s_%s.png'%(col[:1],nm); bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

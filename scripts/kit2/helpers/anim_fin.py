import sys, os, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
a=sys.argv[sys.argv.index('--')+1:]; model=a[0]; anim=a[1]; out=a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
root,_=import_rmv2.import_file(bpy.context,model,OPTS); ms=[o for o in root.all_objects if o.type=='MESH']
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active=ms[0]; bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[root.name]
arm,info,_=import_anim.import_file(bpy.context,anim,{"global_scale":1.0})
sc=bpy.context.scene; sc.frame_set(int(sc.frame_end)); dg=bpy.context.evaluated_depsgraph_get(); res=[]
for o in ms:
    e=o.evaluated_get(dg); M=e.matrix_world
    P=[M@v.co for v in e.data.vertices]
    tex=[t.path for t in o.rmv2.textures if t.path and 'diffuse' in t.path]
    res.append(dict(name=o.name, tex=tex[0] if tex else '', pos=[(-p.x, p.z, -p.y) for p in P]))
json.dump(res,open(out,'w')); print('FIN',len(res)); os._exit(0)

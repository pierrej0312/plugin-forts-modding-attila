import sys, os, math, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
G='/mnt/user-data/uploads/attila modding/reference/eastern_fort_gateway_e/game_files/eastern_fort_gateway_e_piece02_'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
out={}
for nm in ('destruct01_gate_opening_anim','destruct01_gate_closing_anim','destruct01_gate_open_destruct_anim'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root,_=import_rmv2.import_file(bpy.context,G+nm+'.rigid_model_v2',OPTS); ms=[o for o in root.all_objects if o.type=='MESH']
    lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for o in list(bpy.context.selected_objects): o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]; bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[root.name]
    arm,info,_=import_anim.import_file(bpy.context,G+nm+'.anim',{"global_scale":1.0}); sc=bpy.context.scene; n=sc.frame_end+1
    L=[]
    for o in ms:
        o.data.calc_loop_triangles(); R=[]
        for f in range(n):
            sc.frame_set(f); R.append(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy())
        pts=[v.co.copy() for v in o.data.vertices]; c=sum((R[0]@p for p in pts),R[0].translation*0)/len(pts)
        # absolute opening angle of the leaf: direction hinge -> far edge, from the leaf's widest horizontal extent
        fx=min(pts,key=lambda p: max(((R[f]@p)-(R[0]@p)).length for f in range(n))); far=max(pts,key=lambda p: ((R[0]@p)-(R[0]@fx)).to_2d().length)
        ang=[]
        for f in range(n):
            d=(R[f]@far)-(R[f]@fx); ang.append(math.degrees(math.atan2(d.y,d.x)))
        h=R[0]@fx; L.append(dict(hinge_x=h.x,hinge_y=h.y,dir_deg=ang,tris=len(o.data.loop_triangles)))
        print('OC',nm,o.name[-4:],'frames',n,'bones',info['bones'],'lods',len(lods),'tris',len(o.data.loop_triangles),'hinge',[round(h.x,2),round(h.y,2)],'dir',[round(a) for a in ang[::max(1,n//14)]],'last',round(ang[-1],1))
    out[nm]=dict(frames=n,leaves=L)
json.dump(out,open('/tmp/van/vanilla_gate_open_close.json','w'))
for nm in ('destruct01_gate_closed','destruct01_gate_open'):
    bpy.ops.wm.read_factory_settings(use_empty=True); root,_=import_rmv2.import_file(bpy.context,G+nm+'.rigid_model_v2',OPTS)
    lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for o in root.all_objects:
        if o.type=='MESH': o.data.calc_loop_triangles()
    print('ST',nm,[(round(c.rmv2.camera_distance),len(c.objects),sum(len(o.data.loop_triangles) for o in c.objects)) for c in lods])
os._exit(0)

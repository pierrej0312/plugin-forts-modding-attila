import sys, os
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); sys.path.insert(0, REPO + '/io_scene_rmv2')
import bpy, io_scene_rmv2
io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
bpy.ops.wm.read_factory_settings(use_empty=True)
for p in sys.argv[sys.argv.index('--')+1:]:
    root,_=import_rmv2.import_file(bpy.context,p,{'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0})
    print(os.path.basename(p),'lods',[(c.name,round(c.rmv2.camera_distance)) for c in root.children])
    for c in list(root.children)[:1]:
        for o in c.objects:
            print('  ',o.name,'tris',sum(len(q.vertices)-2 for q in o.data.polygons),'verts',len(o.data.vertices),'uv',[u.name for u in o.data.uv_layers],[t.path for t in o.rmv2.textures if t.path][:3], {k:getattr(o.rmv2,k) for k in ('model_name','material_type','vertex_format','shader_name') if hasattr(o.rmv2,k)})
sys.stdout.flush(); os._exit(0)

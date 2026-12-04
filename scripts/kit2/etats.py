import sys, os, math, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import rmv2_format as rf, numpy as np
from mathutils import Vector
sys.path.insert(0,'/root/w/geo/kit2'); import kit2_cfg as CF
T=f'{CF.TEST}/{CF.KEY}/{CF.KEY}_'; W='/root/w/geo/kit2'
R={}
for f in sorted(os.listdir(os.path.dirname(T))):
    if not f.endswith('.rigid_model_v2'): continue
    m=rf.load(open(os.path.dirname(T)+'/'+f,'rb').read())
    R[f]=[dict(lod=i,maillages=len(l.models),sommets=int(sum(len(md.mesh.positions) for md in l.models)),triangles=int(sum((len(md.mesh.indices)//3 if md.mesh.indices.ndim==1 else len(md.mesh.indices)) for md in l.models))) for i,l in enumerate(m.lods)]
    print(f.replace(CF.KEY+'_',''),[(x['maillages'],x['sommets'],x['triangles']) for x in R[f]])
json.dump(R,open(CF.TEST+'/relecture_fichiers.json','w'),indent=1)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
for etat in ('destruct02','destruct03'):
    bpy.ops.wm.open_mainfile(filepath=CF.SALE); sc=bpy.context.scene
    MP=next(m for m in bpy.data.materials if m.name.startswith('pierre') and m.name.endswith('_sale_v3')); MC=next(m for m in bpy.data.materials if m.name.startswith('chemin') and m.name.endswith('_sale_v3'))
    def flat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=1; return m
    MB=next((m for m in bpy.data.materials if m.name.startswith('bois') and m.name.endswith('_sale_v3')),None)
    MD=flat('cassure',(0.42,0.36,0.28,1)); MR=flat('gravats',(0.5,0.45,0.37,1))
    p1=bpy.data.collections['piece01']
    for o in list(p1.objects): bpy.data.objects.remove(o)
    root,_=import_rmv2.import_file(bpy.context,T+'piece01_%s.rigid_model_v2'%etat,OPTS)
    lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render=True
    if etat=='destruct02':
        z=[v.co.z for o in lods[0].objects for v in o.data.vertices]; print('etat',etat,'z min/max',round(min(z),2),round(max(z),2))
    for o in lods[0].objects:
        t=[s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear()
        o.data.materials.append(MP if 'stonewall' in t else MC if 'walkway' in t else MD if 'damage' in t else MR if 'rubble' in t else (MB or MR))
        print('  ',etat,o.name,t.split('/')[-1],len(o.data.polygons),[u.name for u in o.data.uv_layers])
    if etat=='destruct03':
        for nm in ('piece02','piece03'):
            for o in bpy.data.collections[nm].objects: o.hide_render=True     # etat detruit de piece02/03 : non recalcule, non montre
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(flat('sol',(0.33,0.29,0.22,1)))
    sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(52),0,math.radians(200))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.location=(27,46,17) if CF.KIT.startswith('tower') else (18,33,11); cam.rotation_euler=(Vector((0,-2,11.5) if CF.KIT=='tower' else (0,0,9.3))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{W}/r_{CF.R}{etat}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

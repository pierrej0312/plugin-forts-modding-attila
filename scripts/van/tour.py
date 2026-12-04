# tour vanilla eastern_fort_tower_c_straight_with_extension : mesures des maillages et rendus (portes au sol, sorties sur le chemin de ronde, etat detruit)
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
import numpy as np
T='/root/w/vanilla_tour/eastern_fort_tower_c_straight_with_extension_piece01_'; OUT='/root/w/geo/van/tour'; os.makedirs(OUT,exist_ok=True)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
COL={'stonewall':(0.62,0.58,0.5,1),'walkway':(0.45,0.42,0.38,1),'damage':(0.5,0.35,0.25,1),'rubble':(0.4,0.38,0.34,1)}
def mat(n,col):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Base Color'].default_value=col; return m
for st in ('destruct01','destruct02'):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    root,_=import_rmv2.import_file(bpy.context,T+st+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render=True
    print('=====',st)
    for i,o in enumerate(lods[0].objects):
        t=[s.path.split('/')[-1] for s in o.rmv2.textures if s.path][0]; co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=np.stack([-co[:,0],co[:,2],-co[:,1]],1)
        print('  %-46s tris %5d x %6.1f..%5.1f y %5.1f..%5.1f z %6.1f..%5.1f'%(t,sum(len(p.vertices)-2 for p in o.data.polygons),g[:,0].min(),g[:,0].max(),g[:,1].min(),g[:,1].max(),g[:,2].min(),g[:,2].max()))
        k=next((x for x in COL if x in t),None); col=COL[k] if k else ((0.35,0.22,0.12,1) if 'wood' in t or 'door' in t else (0.7,0.2,0.2,1))
        o.data.materials.clear(); o.data.materials.append(mat(t[:20]+str(i),col))
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',(0.33,0.29,0.22,1)))
    sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=1300; sc.render.resolution_y=850
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
    V=(('ville',(-14,-42,12),(0,-6,9),20),('flanc',(-26,-14,22),(-4,-3,15),-60)) if st=='destruct01' else (('ville',(-16,-42,20),(0,-4,9),20),('ext',(18,40,20),(0,-2,8),200))
    for vn,pos,tgt,az in V:
        cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler(); sun.rotation_euler=(math.radians(50),0,math.radians(az)); sc.render.filepath=f'{OUT}/vanilla_{st}_{vn}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

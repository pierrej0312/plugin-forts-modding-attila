import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
A='/root/w/atlas/user_v1/jerusalem_citadel_'; D='/root/w/geo/kit2/destr2'; K='jerusalem_fort_straight'; T=f'/root/w/geo/kit2/jeu_test/{K}/{K}_'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,img=None,col=(0.5,0.5,0.5,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=col
    return m
MS=mat('p',A+'pierre_atlas_diffuse.png'); MW=mat('c',A+'chemin_atlas_diffuse.png'); MD=mat('d',A+'cassure_diffuse.png'); MR=mat('r',A+'gravats_diffuse.png')
def load(f,dx=0.0):
    root,_=import_rmv2.import_file(bpy.context,f+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render=True
    for o in lods[0].objects:
        t=[s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear(); o.data.materials.append(MS if 'stonewall' in t else MW if 'walkway' in t else MD if 'damage' in t else MR); o.location.x+=dx
load(f'{D}/{K}/{K}_piece01_destruct03'); load(f'{D}/{K}/{K}_piece02_destruct02'); load(f'{D}/{K}/{K}_piece03_destruct02')
for dx in (-20.0,20.0):
    for p in ('piece01','piece02','piece03'): load(T+p+'_destruct01',dx)
gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',None,(0.33,0.29,0.22,1)))
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
for vn,pos,tgt,az in (('ext',(16,48,14),(0,0,6),200),('face',(0,44,7),(0,0,6),200),('ville',(-18,-50,18),(0,-2,5),20)):
    cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler(); sun.rotation_euler=(math.radians(52),0,math.radians(az)); sc.render.filepath=f'{D}/ctx_{vn}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

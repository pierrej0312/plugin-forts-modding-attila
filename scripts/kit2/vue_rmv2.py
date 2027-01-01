# clay views of compiled models, LOD 0, coloured by texture family. usage: python vue_rmv2.py -- <out prefix> "<views [(az,el,dist,zt)]>" file...
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; V=eval(A[1]); F=A[2:]
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
COL={'damage':(0.45,0.30,0.22,1),'breaks':(0.45,0.30,0.22,1),'rubble':(0.35,0.3,0.25,1),'floor':(0.62,0.6,0.55,1),'walkway':(0.62,0.6,0.55,1)}
M={}
def mat(n,c):
    if n not in M:
        m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=c; M[n]=m
    return M[n]
for f in F:
    root,_=import_rmv2.import_file(bpy.context,f,OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for l in lods[1:]:
        for o in l.objects: o.hide_render=True
    for o in lods[0].objects:
        t=' '.join((s.path or '') for s in o.rmv2.textures).lower(); k=next((k for k in COL if k in t),None)
        o.data.materials.clear(); o.data.materials.append(mat(k or 'pierre', COL.get(k,(0.74,0.69,0.58,1))))
gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('sol',(0.33,0.29,0.22,1)))
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.render.resolution_x=900; sc.render.resolution_y=640
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.data.clip_end=1000
for i,(az,el,d,zt,*c0) in enumerate(V):
    a=math.radians(az); e=math.radians(el); c=Vector((c0[0] if c0 else 0,c0[1] if len(c0)>1 else 0,zt))
    cam.location=(c.x+d*math.cos(e)*math.cos(a),c.y+d*math.cos(e)*math.sin(a),c.z+d*math.sin(e)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(math.radians(50),0,math.radians(az+130)); sc.render.filepath=f'{OUT}_{i}.png'; bpy.ops.render.render(write_still=True)
os._exit(0)

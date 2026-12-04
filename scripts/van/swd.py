import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np, cs2rw
from mathutils import Vector
V='/root/w/vanilla_swd/eastern_fort_straight_with_doors_a_'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
root,_=import_rmv2.import_file(bpy.context,V+'piece01_destruct01.rigid_model_v2',{'import_lods':'ALL','build_materials':True,'texture_root':'','create_attach_empties':False,'global_scale':1.0})
lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
for c in lods[1:]:
    for o in c.objects: o.hide_render=True
for o in lods[0].objects:
    co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=np.stack([-co[:,0],co[:,2],-co[:,1]],1); t=[s.path.split('/')[-1] for s in o.rmv2.textures if s.path][:1]
    print('%-46s tris %5d x %6.2f..%6.2f y %6.2f..%6.2f z %6.2f..%6.2f'%(t[0] if t else '?',sum(len(p.vertices)-2 for p in o.data.polygons),*[v for k in range(3) for v in (g[:,k].min(),g[:,k].max())]))
    # morceaux a part pres du chemin de ronde (y 14,8..15,6) et de petite taille : trappes ?
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3); seen=set()
    for f in bm.faces:
        if f in seen: continue
        st=[f]; seen.add(f); comp=[]
        while st:
            q=st.pop(); comp.append(q)
            for e in q.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        c2=np.array([v.co[:] for q in comp for v in q.verts]); gg=np.stack([-c2[:,0],c2[:,2],-c2[:,1]],1); lo,hi=gg.min(0),gg.max(0)
        if (hi[0]-lo[0])<4 and (hi[2]-lo[2])<4 and 2.5<lo[2] and hi[2]<9.5 and lo[1]>13.5 and (hi-lo).max()>0.5: print('    morceau pres du chemin de ronde : faces %d  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f'%(len(comp),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
d=cs2rw.read(open(V+'tech.cs2.parsed','rb').read()); ds=d['pieces'][0]['destructs'][0]
for p in ds['pipes']: print('tuyau',p['name'][-10:],np.round(p['verts'],2).tolist(),p['type'])
for p in ds['platforms']['polys']: v=np.array(p['verts']); print('plateforme',v.min(0).round(2).tolist(),v.max(0).round(2).tolist())
# rendus avec les materiaux vanilla importes
def mat(n,img=None,col=(0.5,0.5,0.5,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=col
    return m
MS=mat('p','/root/w/eastern_fort_stonewall_atlas_diffuse.png'); MW=mat('c',None,(0.45,0.42,0.38,1)); MB=mat('b',None,(0.30,0.20,0.12,1)); MD=mat('d','/root/w/atlas2/vanilla_png/eastern_damage_bricks_all_diffuse.png'); MR=mat('r','/root/w/atlas2/vanilla_png/eastern_wall_rubble_diffuse.png')
for o in lods[0].objects:
    t=[s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear(); o.data.materials.append(MS if 'stonewall' in t else MW if 'walkway' in t else MB if 'wood' in t else MD if 'damage' in t else MR)
gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',None,(0.33,0.29,0.22,1)))
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(52),0,math.radians(20))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.data.clip_start=0.05
for nm,pos,tgt in (('ville',(-15,-40,13),(0,-9,7)),('trappes',(1.0,-16.5,22.5),(0,-7,15)),('trappe_pres',(-0.5,-11.5,18.2),(-3.0,-7.2,15.0))):
    cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/root/w/geo/van/swd_%s.png'%nm; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

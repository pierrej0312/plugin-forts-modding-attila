# vue cote ville de l'etat endommage (piece01_destruct02 + bouts casses) d'un mur reconstruit, atlas MK1212
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
A='/root/w/atlas/user_v1/jerusalem_citadel_'; D='/root/w/geo/kit2/destr2'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
def mat(n,img=None,col=(0.5,0.5,0.5,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=col
    return m
for K in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    M={'stonewall':mat('p',A+'pierre_atlas_diffuse.png'),'walkway':mat('c',A+'chemin_atlas_diffuse.png'),'damage':mat('d',A+'cassure_diffuse.png'),'rubble':mat('r',A+'gravats_diffuse.png'),'bois':mat('b',A+'bois_atlas_diffuse.png')}
    for pc in ('piece01','piece02','piece03'):
        root,_=import_rmv2.import_file(bpy.context,f'{D}/{K}/{K}_{pc}_destruct02.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
        for c in lods[1:]:
            for o in c.objects: o.hide_render=True
        nw=0
        for o in lods[0].objects:
            t=[s.path for s in o.rmv2.textures if s.path][0]; k=next(x for x in ('stonewall','walkway','damage','rubble') if x in t)
            if k=='walkway':
                nw+=1
                if nw>1 and 'wood' in K: k='bois'       # dans les fichiers de test le bois reprend les reglages du chemin de ronde : 2e maillage "walkway" = bois
            o.data.materials.clear(); o.data.materials.append(M[k])
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',None,(0.33,0.29,0.22,1)))
    sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=1400; sc.render.resolution_y=850
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(50),0,math.radians(-40))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
    cam.location=(-12,-37,34); cam.rotation_euler=(Vector((0,-9,9))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{D}/v_{K}_endommage_ville.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

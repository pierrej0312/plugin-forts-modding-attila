# -*- coding: utf-8 -*-
"""Generic version of the m6b film script (env CLE, COL, HL, INTACT, OUT, LIV): a wall seen (m6a, m6c, t4, bastion), TEXTURED (atlas of the citadel: stone, walkway, break, RUBBLE), in the frame of m6b:
MODE=etats  : three stills (intact / damaged / destroyed), Cycles;
MODE=anim1  : fall intact -> damaged   (piece01/02/03 destruct01_anim), workbench with textures, one image every STEP frames;
MODE=anim2  : fall damaged -> destroyed (piece01_destruct02_anim + the two bridging columns), same.
env VUE=face|profil"""
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector, Matrix
W='/root/w/geo/kit2'; A='/root/w/atlas/user_v1/jerusalem_citadel_'; K=os.environ['CLE']; COL=os.environ['COL']; L=os.environ.get('LIV',f'{W}/livraison_murs'); HL=float(os.environ['HL']); NEIGH=os.environ.get('VOISINS_M6B')=='1'
MODE=os.environ.get('MODE','etats'); VUE=os.environ.get('VUE','face'); STEP=int(os.environ.get('STEP',2)); OUT=os.environ.get('OUT','/tmp/rampe/img'); os.makedirs(OUT,exist_ok=True)
POSE={'m6a':('citadel_m6a2_sale.blend',(-4.5,-124.49),0.0),'m6b':('citadel_m6b2_sale.blend',(-9.3,-96.75),270.0),'m6c':('citadel_m6c2_sale.blend',(-9.3,-75.5),270.0),
      't4_minaret':('citadel_t4m2_sale.blend',(21.0,-126.0),0.0),'bastion':('citadel_bastion2_sale.blend',(20.5,-100.5),0.0)}
def M(org,ang): return Matrix.Translation((-org[0],-org[1],0))@Matrix.Rotation(math.radians(ang),4,'Z')
INV=M(*POSE['m6b'][1:]).inverted()
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
_d=HL/15.0
VIEWS={'pres':((-12,26,13),(2,0,8)),'mur':((-30*_d,40*_d,24*_d**0.5),(0,-1,7)),'ville':((26*_d,-40*_d,26*_d**0.5),(0,3,7)),'pied':((-9,16,5),(-1,5,1.2)),'breche':((-12,14,19),(0,-2,11)),'face':((-30,40,24),(0,-1,7)),'profil':((-44,8,14),(0,2,7))}
def mat(n,img=None,col=(0.5,0.5,0.5,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color']); m.node_tree.nodes.active=t
    else: b.inputs['Base Color'].default_value=col
    return m
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    MT={'wood':mat('b',A+'bois_atlas_diffuse.png'),'stonewall':mat('p',A+'pierre_atlas_diffuse.png'),'walkway':mat('c',A+'chemin_atlas_diffuse.png'),'damage':mat('d',A+'cassure_diffuse.png'),'rubble':mat('r',A+'gravats_diffuse.png')}
    return sc,MT
used={}
def dress(root,MT,Mx=None,first=True):
    lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render=True
    for o in lods[0].objects:
        if o.type!='MESH': continue
        t=[s.path for s in o.rmv2.textures if s.path][0]; k=next((x for x in ('stonewall','walkway','damage','rubble') if x in t),'wood' if ('wood' in t or 'bois' in t) else None); assert k, t
        used[k]=used.get(k,0)+len(o.data.polygons); o.data.materials.clear(); o.data.materials.append(MT[k])
        if Mx is not None: o.data.transform(Mx)
def static(path,MT,Mx=None):
    root,_=import_rmv2.import_file(bpy.context,path,OPTS); dress(root,MT,Mx); return root
PARK=[]
def animated(stem,MT,Mxa=None):
    root,_=import_rmv2.import_file(bpy.context,stem+'.rigid_model_v2',OPTS); dress(root,MT)
    for o in list(bpy.context.selected_objects): o.select_set(False)      # import_anim takes the SELECTED meshes first: nothing selected -> the active rmv2 collection
    for o in root.all_objects:           # a second model imported in the same scene is hooked by the importer to the armature already there: unhook it
        if o.type=='MESH':
            for c in list(o.constraints): o.constraints.remove(c)
            for m in list(o.modifiers):
                if m.type=='ARMATURE': o.modifiers.remove(m)
            if o.parent is not None and o.parent.type=='ARMATURE': o.parent=None; o.matrix_world=Matrix.Identity(4)
    ms=[o for o in root.all_objects if o.type=='MESH']
    for o in ms: o.select_set(True)      # several models in one scene: import_anim attaches the SELECTED model
    bpy.context.view_layer.objects.active=ms[0]
    lc=bpy.context.view_layer.layer_collection.children[root.name]; bpy.context.view_layer.active_layer_collection=lc
    arm,info,_=import_anim.import_file(bpy.context,stem+'.anim',{"global_scale":1.0}); bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection
    if Mxa is not None: arm.matrix_world=Mxa
    PARK.append(root); bpy.context.scene.collection.children.unlink(root)      # out of the scene while the next model is imported (the importer refuses a scene that already holds an armature)
    print('ANIM',os.path.basename(stem),'attached',info.get('attached')); assert info.get('attached')==len([o for o in root.all_objects if o.type=='MESH']), 'not every mesh rides its bone'
def neighbours(sc,with_m6b=False):
    if not NEIGH:
        if with_m6b:
            with bpy.data.libraries.load(os.environ['INTACT']) as (src,dst): dst.objects=list(src.objects)
            for o in dst.objects:
                if o is not None and o.type=='MESH':
                    sc.collection.objects.link(o)
                    if len(o.data.uv_layers)>1: o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True
            for m in bpy.data.materials:
                if m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type=='TEX_IMAGE' and n.image and 'atlas_diffuse' in n.image.filepath: m.node_tree.nodes.active=n
        return
    for k in ['m6a','m6c','t4_minaret','bastion']+(['m6b'] if with_m6b else []):
        fb,org,ang=POSE[k]; Mx=INV@M(org,ang)
        with bpy.data.libraries.load(f'{W}/{fb}') as (src,dst): dst.objects=list(src.objects)
        for o in dst.objects:
            if o is not None and o.type=='MESH':
                sc.collection.objects.link(o); o.matrix_world=Mx@o.matrix_world
                if len(o.data.uv_layers)>1: o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True      # workbench maps with the ACTIVE uv layer: the atlas one, not the dirt-mask one
    for m in bpy.data.materials:          # workbench shows the ACTIVE image node: the atlas, not the dirt mask
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and 'atlas_diffuse' in n.image.filepath: m.node_tree.nodes.active=n
def columns(MT):
    r=COL+'_right'; l=COL+'_left'
    static(f'{L}/colonnes/{r}/{r}_piece01_destruct01.rigid_model_v2',MT,Matrix.Translation((HL,0,0)))
    static(f'{L}/colonnes/{l}/{l}_piece01_destruct01.rigid_model_v2',MT,Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((HL,0,0)))
def finish(sc,cycles):
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',None,(0.33,0.29,0.22,1)))
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.data.clip_end=1000
    pos,tgt=VIEWS[VUE]; cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
    if cycles:
        sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('ECH',24)); sc.cycles.device='CPU'; sc.render.resolution_x=1400; sc.render.resolution_y=880; sc.render.resolution_percentage=int(os.environ.get('PCT',75))
        sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(52),0,math.radians(150 if VUE=='face' else 120))
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
    else:
        sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=True; sh.show_shadows=True; sc.render.resolution_x=960; sc.render.resolution_y=600
def shot(sc,name): sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
if MODE=='etats':
    if not os.environ.get('SEUL'): sc,MT=scene(); neighbours(sc,True); finish(sc,True); shot(sc,f'etat1_intact_{VUE}')
    sc,MT=scene(); neighbours(sc)
    for pc in ('piece01','piece02','piece03'):
        if os.path.exists(f'{L}/{K}/{K}_{pc}_destruct02.rigid_model_v2'): static(f'{L}/{K}/{K}_{pc}_destruct02.rigid_model_v2',MT)
    finish(sc,True); shot(sc,f'etat2_endommage_{VUE}')
    if not os.environ.get('SEUL'): sc,MT=scene(); neighbours(sc); static(f'{L}/{K}/{K}_piece01_destruct03.rigid_model_v2',MT); columns(MT); finish(sc,True); shot(sc,f'etat3_detruit_{VUE}')
else:
    sc,MT=scene(); neighbours(sc)
    if MODE=='col':          # fall of the right bridging column (state 1 -> 2), m6b destroyed, left column standing
        r=COL+'_right'; l=COL+'_left'
        static(f'{L}/{K}/{K}_piece01_destruct03.rigid_model_v2',MT); static(f'{L}/colonnes/{l}/{l}_piece01_destruct01.rigid_model_v2',MT,Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((HL,0,0)))
        animated(f'{L}/colonnes/{r}/{r}_piece01_destruct01_anim',MT,Matrix.Translation((HL,0,0)))
    elif MODE=='anim1':
        for pc in ('piece01','piece02','piece03'):
            if os.path.exists(f'{L}/{K}/{K}_{pc}_destruct01_anim.anim'): animated(f'{L}/{K}/{K}_{pc}_destruct01_anim',MT)
            elif os.path.exists(f'{L}/{K}/{K}_{pc}_destruct01.rigid_model_v2'): static(f'{L}/{K}/{K}_{pc}_destruct01.rigid_model_v2',MT)
    else:
        animated(f'{L}/{K}/{K}_piece01_destruct02_anim',MT); columns(MT)
    for r in PARK: sc.collection.children.link(r)
    print('ARMATURES',[(o.name,o.users_collection[0].name if o.users_collection else None) for o in bpy.data.objects if o.type=='ARMATURE'])
    finish(sc,False)
    for f in ([int(x) for x in os.environ['IMAGES'].split(',')] if os.environ.get('IMAGES') else range(0,201,STEP)): sc.frame_set(f); shot(sc,f'{MODE}_{VUE}_{f:03d}')
print('MATERIAUX (faces LOD0 par texture)',used); sys.stdout.flush(); os._exit(0)

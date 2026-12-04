import sys, os, math, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V='/root/w/eastern_fort_straight/game_files/eastern_fort_straight_'
T='/root/w/geo/kit2/jeu_test/jerusalem_fort_straight/jerusalem_fort_straight_'
PC='/mnt/user-data/uploads/attila modding/jerusalem_remparts/kit_fort/jerusalem_fort_straight/jerusalem_fort_straight_'
A='/root/w/atlas/user_v1/jerusalem_citadel_'; VP='/root/w/atlas2/vanilla_png/'
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
SETS={'vanilla_bouts_intacts':(True,[V+'piece01_destruct02',V+'piece02_destruct01',V+'piece03_destruct01']),
      'vanilla_bouts_casses':(True,[V+'piece01_destruct02',V+'piece02_destruct02',V+'piece03_destruct02']),
      'nouveau_bouts_intacts':(False,[T+'piece01_destruct02',T+'piece02_destruct01',T+'piece03_destruct01']),
      'nouveau_bouts_casses_pc':(False,[T+'piece01_destruct02',PC+'piece02_destruct02',PC+'piece03_destruct02'])}
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(SETS)
R={}
for nm in only:
    van,files=SETS[nm]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    def mat(n,img=None,col=(0.5,0.5,0.5,1)):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
        if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value=col
        return m
    M=dict(stone=mat('pierre','/root/w/eastern_fort_stonewall_atlas_diffuse.png' if van else A+'pierre_atlas_diffuse.png'),walk=mat('chemin',A+'chemin_atlas_diffuse.png'),
           dmg=mat('cassure',VP+'eastern_damage_bricks_all_diffuse.png' if van else A+'cassure_diffuse.png'),rub=mat('gravats',VP+'eastern_wall_rubble_diffuse.png' if van else A+'gravats_diffuse.png'))
    P={}
    for f in files:
        root,_=import_rmv2.import_file(bpy.context,f+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
        for c in lods[1:]:
            for o in c.objects: o.hide_render=True
        key=os.path.basename(f).split('_piece')[1][:2]; P[key]=list(lods[0].objects)
        for o in lods[0].objects:
            t=[s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear(); o.data.materials.append(M['stone'] if 'stonewall' in t else M['walk'] if 'walkway' in t else M['dmg'] if 'damage' in t else M['rub'])
    def bvh_of(objs):
        bm=bmesh.new()
        for o in objs:
            b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); me=bpy.data.meshes.new('t'); b2.to_mesh(me); bm.from_mesh(me)
        return BVHTree.FromBMesh(bm), bm
    b1,_=bvh_of(P['01'])
    # hauteur du haut de piece01 endommagee, bande avant (z jeu 0,3..2,7) et bande arriere (z jeu 5..8,5), par tranche de x
    def top(x,z):
        r=b1.ray_cast(Vector((-x,-z,40)),Vector((0,0,-1)),80); return None if r[0] is None else round(r[0].z,1)
    prof={}
    for lab,zs in (('avant',(0.5,1.5,2.5)),('arriere',(5.5,7.0,8.5))):
        prof[lab]={x:max([t for t in (top(x,z) for z in zs) if t is not None] or [None]) for x in (-9.5,-8.5,-7.5,-6,-4,-2,0,2,4,6,7.5,8.5,9.5)}
    # vide sous les bouts : du dessous de chaque bout (son point le plus bas), distance jusqu'a piece01 en dessous
    gaps={}
    for k in ('02','03'):
        co=np.array([(o.matrix_world@v.co)[:] for o in P[k] for v in o.data.vertices]); lo=co.min(0); hi=co.max(0); g=[]
        for x in np.linspace(lo[0]+0.2,hi[0]-0.2,5):
            for y in np.linspace(lo[1]+0.2,hi[1]-0.2,4):
                r=b1.ray_cast(Vector((x,y,lo[2]+0.05)),Vector((0,0,-1)),30); g.append(None if r[0] is None else round(lo[2]+0.05-r[0].z,2))
        gg=[v for v in g if v is not None]; gaps[k]=dict(bas_du_bout_m=round(float(lo[2]),2),haut=round(float(hi[2]),2),vide_dessous_min=min(gg) if gg else None,vide_dessous_max=max(gg) if gg else None,sans_rien_dessous=g.count(None),points=len(g))
    R[nm]=dict(profil_haut_piece01=prof,bouts=gaps,triangles={k:int(sum(len(p.vertices)-2 for o in v for p in o.data.polygons)) for k,v in P.items()})
    print(nm,json.dumps(R[nm]))
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('sol',None,(0.33,0.29,0.22,1)))
    sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(52),0,math.radians(200))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.location=(17,30,9); cam.rotation_euler=(Vector((0,0,7.5))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'/root/w/geo/van/c_{nm}.png'; bpy.ops.render.render(write_still=True)
json.dump(R,open('/root/w/geo/van/comparaison_vanilla.json','w'),indent=1)
sys.stdout.flush(); os._exit(0)

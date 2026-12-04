import sys, os, math, json
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
_a=sys.argv; sys.argv=sys.argv[:1]
import kit_destruction as KD
sys.argv=_a
import bpy, bmesh
from io_scene_rmv2 import import_rmv2
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A='/root/w/atlas/user_v1/jerusalem_citadel_'; D='/root/w/geo/kit2/destr2'
PC='/mnt/user-data/uploads/attila modding/jerusalem_remparts/kit_fort/'
sys.path.insert(0,'/root/w/geo/kit2'); import kit2_cfg as CF
NEWB=dict(CF.NEW)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
keys=sys.argv[sys.argv.index('--')+1:]; R={}
XS=(-9.5,-8.5,-7.5,-6,-4,-2,0,2,4,6,7.5,8.5,9.5)
for key in keys:
    new=key in NEWB; old=os.path.basename(os.path.dirname(KD.BUILD[key]['src'])) if not new else None
    bouts=NEWB[key] if new else f'/root/w/out/{old}/{old}_'
    combos=[('bouts_intacts',[bouts+'piece02_destruct01',bouts+'piece03_destruct01'])]
    if os.path.exists(f'{D}/{key}/{key}_piece02_destruct02.rigid_model_v2'): combos.append(('bouts_casses',[f'{D}/{key}/{key}_piece02_destruct02',f'{D}/{key}/{key}_piece03_destruct02']))
    elif os.path.exists(f'{PC}{key}/{key}_piece02_destruct02.rigid_model_v2'): combos.append(('bouts_casses',[f'{PC}{key}/{key}_piece02_destruct02',f'{PC}{key}/{key}_piece03_destruct02']))
    for cn,bf in combos:
        bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
        def mat(n,img=None,col=(0.5,0.5,0.5,1)):
            m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
            if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
            else: b.inputs['Base Color'].default_value=col
            return m
        MS=mat('pierre',A+'pierre_atlas_diffuse.png' if new else '/root/w/eastern_fort_stonewall_atlas_diffuse.png'); MW=mat('chemin',A+'chemin_atlas_diffuse.png'); MD=mat('cassure',A+'cassure_diffuse.png'); MR=mat('gravats',A+'gravats_diffuse.png'); MB=mat('bois',A+'bois_atlas_diffuse.png')
        P={}
        for k,f in [('01',f'{D}/{key}/{key}_piece01_destruct02')]+[(os.path.basename(x).split('_piece')[1][:2],x) for x in bf]:
            root,_=import_rmv2.import_file(bpy.context,f+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
            for c in lods[1:]:
                for o in c.objects: o.hide_render=True
            P[k]=list(lods[0].objects)
            for i,o in enumerate(lods[0].objects):
                t=[s.path for s in o.rmv2.textures if s.path][0]; o.data.materials.clear()
                # dans les fichiers de jeu le bois porte la texture du chemin : on le reconnait a sa hauteur (au-dessus de 15,5 m)
                zmax=max((o.matrix_world@v.co).z for v in o.data.vertices) if o.data.vertices else 0; zmin=min((o.matrix_world@v.co).z for v in o.data.vertices) if o.data.vertices else 0
                o.data.materials.append(MS if 'stonewall' in t else (MB if (new and 'walkway' in t and zmax>15.6) else MW) if 'walkway' in t else MD if 'damage' in t else MR)
        if cn=='bouts_intacts':
            bm=bmesh.new()
            for o in P['01']:
                b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); me=bpy.data.meshes.new('t'); b2.to_mesh(me); bm.from_mesh(me)
            b1=BVHTree.FromBMesh(bm); low={}
            for x in XS:
                lo=None
                for y in np.arange(3.0,15.01,0.25):
                    r=b1.ray_cast(Vector((-x,6.0,y)),Vector((0,-1,0)),30); d=None if r[0] is None else -r[0].y
                    if (d is None or d>0.6) and lo is None: lo=float(y)
                low[x]=lo
            gaps={}
            for k in ('02','03'):
                co=np.array([(o.matrix_world@v.co)[:] for o in P[k] for v in o.data.vertices]); lo=co.min(0); hi=co.max(0); g=[]
                for x in np.linspace(lo[0]+0.15,hi[0]-0.15,6):
                    for y in np.linspace(max(lo[1],-2.9)+0.15,min(hi[1],0.05)-0.1,6):
                        r=b1.ray_cast(Vector((x,y,lo[2]+0.02)),Vector((0,0,-1)),30); g.append(30.0 if r[0] is None else round(lo[2]+0.02-r[0].z,2))
                gaps[k]=dict(base=round(float(lo[2]),2),vide_max_m=max(g),vide_moyen_m=round(float(np.mean(g)),2))
            R[key]=dict(geometrie='reconstruite' if new else 'ancienne',bas_breche=low,vide_sous_bouts=gaps,triangles_piece01=int(sum(len(p.vertices)-2 for o in P['01'] for p in o.data.polygons)))
            print(key,json.dumps(R[key]))
        gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('sol',None,(0.33,0.29,0.22,1)))
        sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950
        sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05; sun.rotation_euler=(math.radians(52),0,math.radians(200))
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
        cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.location=(18,33,11); cam.rotation_euler=(Vector((0,0,8.5))-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{D}/m_{key}_{cn}.png'; bpy.ops.render.render(write_still=True)
    json.dump(R[key],open(f'{D}/mesure_{key}.json','w'),indent=1)
sys.stdout.flush(); os._exit(0)

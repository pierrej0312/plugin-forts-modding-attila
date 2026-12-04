# Etat detruit avec les colonnes de raccord vanilla (eastern_fort_bridgingcolumn_left/right) -- retro-ingenierie du 04/12
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector, Matrix
A='/root/w/atlas/user_v1/jerusalem_citadel_'; D='/root/w/geo/kit2/destr2'; K='jerusalem_fort_straight'; T=f'/root/w/geo/kit2/jeu_test/{K}/{K}_'
V='/root/w/eastern_fort_straight/game_files/eastern_fort_straight_'; B='/root/w/vanilla_bc/eastern_fort_bridgingcolumn_'; X='/root/w/vanilla_bc/'
OUT='/root/w/geo/kit2/bc'; os.makedirs(OUT,exist_ok=True)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
def mat(n,img=None,col=(0.5,0.5,0.5,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if img: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=col
    return m
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global MK,MV
    MK={'stonewall':mat('p',A+'pierre_atlas_diffuse.png'),'walkway':mat('c',A+'chemin_atlas_diffuse.png'),'damage':mat('d',A+'cassure_diffuse.png'),'rubble':mat('r',A+'gravats_diffuse.png')}
    MV={'stonewall':mat('vp','/root/w/eastern_fort_stonewall_atlas_diffuse.png'),'walkway':mat('vc',X+'fort_eastern_walkway_diffuse.dds'),'damage':mat('vd',X+'eastern_damage_bricks_all_diffuse.dds'),'rubble':mat('vr',X+'eastern_wall_rubble_diffuse.dds')}
def load(f,dx=0.0,rot=False,mk=False):
    root,_=import_rmv2.import_file(bpy.context,f+'.rigid_model_v2',OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    for c in lods[1:]:
        for o in c.objects: o.hide_render=True
    M=Matrix.Translation((dx,0,0))@(Matrix.Rotation(math.pi,4,'Z') if rot else Matrix.Identity(4))
    for o in lods[0].objects:
        t=[s.path for s in o.rmv2.textures if s.path][0]; S=MK if mk else MV
        o.data.materials.clear(); o.data.materials.append(S['stonewall'] if 'stonewall' in t else S['walkway'] if 'walkway' in t else S['damage'] if 'damage' in t else S['rubble'])
        bpy.context.view_layer.update(); o.matrix_world=M@o.matrix_world
def colonnes(c,etat='destruct01'):      # c = centre Blender du mur ; jeu x=-10 -> Blender +10 (droite, identite) ; jeu x=+10 -> Blender -10 (gauche, demi-tour)
    load(B+'right_piece01_'+etat,c+10.0); load(B+'left_piece01_'+etat,c-10.0,rot=True)
def intact_v(c):
    for p in ('piece01','piece02','piece03'): load(V+p+'_destruct01',c)
def intact_j(c):
    for p in ('piece01','piece02','piece03'): load(T+p+'_destruct01',c,mk=True)
def rendu(nom,cx,large=False):
    sc=bpy.context.scene
    gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go); gm.materials.append(mat('s',None,(0.33,0.29,0.22,1)))
    sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=1400; sc.render.resolution_y=800
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
    k=1.45 if large else 1.0
    for vn,pos,tgt,az in (('ext',(cx+16*k,48*k,14*k),(cx,0,6),200),('ville',(cx-18*k,-50*k,18*k),(cx,-2,5),20)):
        cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler(); sun.rotation_euler=(math.radians(52),0,math.radians(az)); sc.render.filepath=f'{OUT}/{nom}_{vn}.png'; bpy.ops.render.render(write_still=True)
which=sys.argv[sys.argv.index('--')+1:]
if 'v1' in which:      # vanilla : un mur detruit entre deux murs intacts
    reset(); load(V+'piece01_destruct03'); colonnes(0); intact_v(-20); intact_v(20); rendu('v1_vanilla_un_mur',0)
if 'v2' in which:      # vanilla : deux murs voisins detruits, colonnes a l'etat 1
    reset(); load(V+'piece01_destruct03',-10); colonnes(-10); load(V+'piece01_destruct03',10); colonnes(10); intact_v(-30); intact_v(30); rendu('v2_vanilla_deux_murs',0,True)
if 'v3' in which:      # idem, colonnes du milieu a l'etat 2 (declencheur inconnu)
    reset(); load(V+'piece01_destruct03',-10); load(V+'piece01_destruct03',10)
    load(B+'right_piece01_destruct01',20); load(B+'left_piece01_destruct01',-20,rot=True); load(B+'left_piece01_destruct02',0,rot=True); load(B+'right_piece01_destruct02',0)
    intact_v(-30); intact_v(30); rendu('v3_vanilla_deux_murs_colonnes_etat2',0,True)
if 'j1' in which:      # notre mur detruit + colonnes vanilla, comme l'appelle notre tech aujourd'hui
    reset(); load(f'{D}/{K}/{K}_piece01_destruct03',mk=True); colonnes(0); intact_j(-20); intact_j(20); rendu('j1_jerusalem_colonnes_vanilla',0)
C='/root/w/geo/kit2/colonnes'; JC=C+'/jerusalem_fort_bridgingcolumn_%s/jerusalem_fort_bridgingcolumn_%s_piece01_%s'
def col_j(c,cote,etat='destruct01'):
    if cote=='right': load(JC%(cote,cote,etat),c+10.0,mk=True)
    else: load(JC%(cote,cote,etat),c-10.0,rot=True,mk=True)
def mur_j(c): load(f'{C}/{K}/{K}_piece01_destruct03',c,mk=True)
if 'j2' in which:      # notre mur detruit + NOS colonnes, entre deux murs intacts
    reset(); mur_j(0); col_j(0,'right'); col_j(0,'left'); intact_j(-20); intact_j(20); rendu('j2_jerusalem_un_mur',0)
if 'j3' in which:      # deux murs voisins detruits, colonnes a l'etat 1
    reset(); mur_j(-10); mur_j(10)
    for c in (-10,10): col_j(c,'right'); col_j(c,'left')
    intact_j(-30); intact_j(30); rendu('j3_jerusalem_deux_murs',0,True)
if 'j4' in which:      # idem, colonnes du milieu a l'etat 2
    reset(); mur_j(-10); mur_j(10); col_j(10,'right'); col_j(-10,'left'); col_j(-10,'right','destruct02'); col_j(10,'left','destruct02')
    intact_j(-30); intact_j(30); rendu('j4_jerusalem_deux_murs_colonnes_etat2',0,True)
sys.stdout.flush(); os._exit(0)

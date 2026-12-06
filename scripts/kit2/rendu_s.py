import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0,'/root/w/geo/kit2'); import kit2_cfg as CF
W='/root/w/geo/kit2'; MODE=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=CF.SALE if MODE in('sale','masque') else CF.BLEND); sc=bpy.context.scene
keep=[o for o in bpy.data.collections[CF.COLL].all_objects if o.type=='MESH']
if MODE in ('fil','masque'):
    for o in list(keep):
        if 'chaine' in o.name: o.hide_render=True; keep.remove(o)
if MODE=='masque':
    for m in bpy.data.materials:
        if not m.name.endswith('_sale_v3'): continue
        nt=m.node_tree; tm=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and x.image and 'dirtmask' in x.image.name); mx=nt.nodes['melange_salissure']
        for l in list(nt.links):
            if l.from_node==mx: d=l.to_socket; nt.links.remove(l); nt.links.new(tm.outputs['Color'],d)
if MODE=='fil':
    k=bpy.data.materials.new('k'); k.use_nodes=True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
    g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.8,0.8,0.78,1)
    for o in keep:
        m=o.modifiers.get('export_triangles')
        if m: o.modifiers.remove(m)
        w=o.modifiers.new('w','WIREFRAME'); w.thickness=0.035 if 'bois' not in o.name else 0.02; w.use_replace=False; w.material_offset=1
        o.data.materials.append(k); o.data.materials[0]=g
# sol de rendu seulement (pas dans le fichier livre)
gm=bpy.data.meshes.new('sol'); gm.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('sol',gm); sc.collection.objects.link(go)
sm=bpy.data.materials.new('sol'); sm.use_nodes=True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.33,0.29,0.22,1); sm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; gm.materials.append(sm)
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('ECH',48)); sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=950; sc.render.resolution_percentage=int(os.environ.get('PCT',100))
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.data.clip_end=1000; cam.data.clip_start=0.05
VIEWS=(('ext',(17,30,9),(0,0,7.5),200),('ville',(-19,-36,13),(0,-5,7.5),20),('parapet',(9,7,20.5),(2,-3,15.3),200),('dessus',(-14,-26,30),(0,-4,12),200)) if not (CF.CFG['toit'] or CF.CFG['hourds']) else (('ext',(18,33,11),(0,0,9.3),200),('ville',(-20,-38,15),(0,-5,9.3),20),('sous_toit',(-9.2,-7.6,16.7),(4,-3.6,17.2),200),('charpente',(12,-17,21.5),(4,-5,17.6),20))
if CF.CFG.get('arches'): VIEWS=(('ext',(17,30,9),(0,0,7.5),200),('ville',(-19,-36,13),(0,-5,7.5),20),('arcade',(-3,-24,5),(-5,-6,7),20),('dessus',(-14,-26,30),(0,-4,12),200))
if CF.CFG.get('porte'): VIEWS=(('ext',(17,30,9),(0,0,7.5),200),('ville',(-21,-44,14),(0,-9,7.0),20),('escalier',(3,-27,13),(-7.5,-10,8.5),20),('trappe',(1.5,-15.5,21.5),(-4.8,-7.6,15),20),('tremie',(0.2,-5.2,17.6),(-4.3,-7.9,14.2),200),('tremie2',(-4.75,-2.5,19.5),(-4.75,-7.85,14.6),200))
if CF.CFG.get('esc'): VIEWS=(('ext',(17,30,9),(0,0,7.5),200),('ville',(-22,-50,16),(0,-11,7.5),20),('escalier',(-22,-33,13),(-2,-13,7.5),20),('palier_haut',(-1,-20,21),(7.5,-11,15),20),('dessus',(-10,-33,36),(0,-10,9),200))
if CF.KIT.startswith('tower'): VIEWS=(('ext',(27,46,17),(0,-2,11.5),200),('ville',(-30,-54,22),(0,-6,11.5),20),('passage',(13,10,21),(4,-4,17.2),200),('couronne',(15,22,37),(0,-4.6,24),200),('portes',(-9,-31,6),(0,-13.8,3.0),20),('porte_face',(-2.6,-24,2.2),(-2.6,-13.8,2.4),20),('porte_haut',(-8,-27,16),(-2.0,-13.5,1.5),20),('sorties',(-5.5,-2.5,17.0),(3.0,-7.5,15.8),20),('cage',(0.4,-3.6,17.2),(4.0,-8.5,14.7),20),('cage_haut',(2.2,-6.2,18.9),(4.3,-8.7,14.0),20))
if CF.KIT.startswith('tower'): VIEWS=VIEWS+(('chaine',(14,13,10),(6,4.5,9),200),)
if CF.KIT=='tower_end_left': VIEWS=VIEWS+(('impasse',(44,-24,27),(1,-4,12),290),('tunnel',(-17,-4.5,17.6),(0,-4.5,16.6),110))
if CF.KIT=='tower_end_right': VIEWS=VIEWS+(('impasse',(-44,-24,27),(-1,-4,12),110),('tunnel',(17,-4.5,17.6),(0,-4.5,16.6),290))
if CF.KIT=='tower_corner': VIEWS=(('solin',(-2,-27,17),(8,-12,12),20),('ext',(58,38,27),(13,-6,11),235),('ville',(-27,-52,27),(8,-10,9),20),('pan',(-10,-31,7),(4.3,-15.6,3),40),('dessus',(-9,-38,52),(12,-8,12),200),('tunnel',(-9,-4.5,17.6),(10,-4.5,16.6),110),('sorties',(17.3,-2.9,17.3),(11.3,-8.6,15.6),20),('chaine',(34,15,11),(24.5,4.5,9.5),235),('charpente',(-12,-30,15.5),(4.5,-14.5,12.3),40),('plancher',(-3,-22,22.5),(5,-13.5,15),40))
if CF.KIT=='gateway': VIEWS=(('ext',(17,34,11),(0,0,7.5),200),('face',(0,40,9),(0,0,8),180),('ville',(-17,-40,13),(0,-8,7.5),20),('porche',(6,15,5),(-1,0,5.5),200),('dessus',(-12,26,34),(0,-3,10),200),('portail',(7,-27,6),(0,-12,6),20),('chaine',(17,11,9),(9.35,2.5,8),200))
if CF.KIT=='gate_damascus': VIEWS=(('face',(3,112,26),(0,2,11),200),('ext',(48,80,34),(0,0,10),200),('ville',(-48,-82,36),(0,-4,10),20),('porte',(11,34,9),(0,2,8),200),('tour_ville',(-4,-44,21),(19,-12,9),20),('tunnel',(1.5,-4.5,17.6),(15,-4.5,16.6),290),('dessus',(-30,-55,80),(0,-2,10),200),('chaine',(42,28,13),(28,15,10),200),('flanc',(-6,30,19),(13,9,14),160))
if CF.KIT=='gate_damascus': VIEWS=VIEWS+(('terrasse',(3,-10,26.5),(-9,0,20.3),200),('escalier',(-20.8,0.1,16.8),(-11,0.1,20.6),110),('cour',(0,-32,25),(0,-2,16.5),20),('baie',(-24.5,-5.2,16.8),(-19.6,-1.5,16.3),110),('dessus',(-6,-30,60),(0,0,15),200))
if CF.KIT=='gatehouse': VIEWS=(('ext',(30,48,20),(0,-2,11),200),('ville',(-30,-62,22),(0,-8,10),20),('portes',(-18,-38,7),(-8.2,-15,3),20),('tunnel',(-24,-4.5,17.6),(0,-4.5,16.6),110),('sortie',(1.5,-4.0,17.3),(8.2,-8.5,16.2),200),('dessus',(-22,-45,52),(0,-5,12),200))
if os.environ.get('AMBIANT'):      # aide de rendu pour les interieurs : ciel plus fort, pas de soleil (rien n'est ajoute au modele)
    w.node_tree.nodes['Background'].inputs[1].default_value=float(os.environ['AMBIANT']); sun.data.energy=0.3
for nm,pos,tgt,saz in VIEWS if True else (('ext',(17,30,9),(0,0,7.5),200),('ville',(-19,-36,13),(0,-5,7.5),20),('parapet',(9,7,20.5),(2,-3,15.3),200),('dessus',(-14,-26,30),(0,-4,12),200)):
    if os.environ.get('VUES') and nm not in os.environ['VUES'].split(','): continue
    cam.location=pos; d=Vector(tgt)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(math.radians(52),0,math.radians(saz))
    sc.render.filepath=f'{W}/r_{CF.R}{MODE}_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

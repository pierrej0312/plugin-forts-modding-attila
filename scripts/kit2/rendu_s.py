import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0,'/root/w/geo/kit2'); import kit2_cfg as CF
W='/root/w/geo/kit2'; MODE=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=CF.SALE if MODE in('sale','masque') else CF.BLEND); sc=bpy.context.scene
keep=[o for o in bpy.data.collections[CF.COLL].all_objects if o.type=='MESH']
if os.environ.get('VOISINS'):      # render help only (nothing is saved): neighbours appended from their own files and moved, VOISINS="file.blend:dx:dy,..." (Blender metres)
    for spec in os.environ['VOISINS'].split(','):
        fb,dx,dy=spec.split(':')
        with bpy.data.libraries.load(f'{W}/{fb}') as (src,dst): dst.objects=list(src.objects)
        for o in dst.objects:
            if o is not None and o.type=='MESH': sc.collection.objects.link(o); o.location.x+=float(dx); o.location.y+=float(dy)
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
if CF.KIT=='coude': VIEWS=(('ext',(8,46,20),(-3,2,8),200),('ville',(8,-50,22),(0,-5,7.5),20),('escalier',(26,-30,15),(0,-11,8),20),('dessus',(-4,-12,62),(-3,-2,10),200),('parapet',(-2,22,21),(-4,1,15),200),('palier',(-30,-34,22),(-9,-10,11),20))
if CF.KIT.startswith('tower'): VIEWS=(('ext',(27,46,17),(0,-2,11.5),200),('ville',(-30,-54,22),(0,-6,11.5),20),('passage',(13,10,21),(4,-4,17.2),200),('couronne',(15,22,37),(0,-4.6,24),200),('portes',(-9,-31,6),(0,-13.8,3.0),20),('porte_face',(-2.6,-24,2.2),(-2.6,-13.8,2.4),20),('porte_haut',(-8,-27,16),(-2.0,-13.5,1.5),20),('sorties',(-5.5,-2.5,17.0),(3.0,-7.5,15.8),20),('cage',(0.4,-3.6,17.2),(4.0,-8.5,14.7),20),('cage_haut',(2.2,-6.2,18.9),(4.3,-8.7,14.0),20))
if CF.KIT.startswith('tower'): VIEWS=VIEWS+(('chaine',(14,13,10),(6,4.5,9),200),)
if CF.KIT=='tower_end_left': VIEWS=VIEWS+(('impasse',(44,-24,27),(1,-4,12),290),('tunnel',(-17,-4.5,17.6),(0,-4.5,16.6),110))
if CF.KIT=='tower_end_right': VIEWS=VIEWS+(('impasse',(-44,-24,27),(-1,-4,12),110),('tunnel',(17,-4.5,17.6),(0,-4.5,16.6),290))
if CF.KIT=='tower_corner': VIEWS=(('solin',(-2,-27,17),(8,-12,12),20),('ext',(58,38,27),(13,-6,11),235),('ville',(-27,-52,27),(8,-10,9),20),('pan',(-10,-31,7),(4.3,-15.6,3),40),('dessus',(-9,-38,52),(12,-8,12),200),('tunnel',(-9,-4.5,17.6),(10,-4.5,16.6),110),('sorties',(17.3,-2.9,17.3),(11.3,-8.6,15.6),20),('chaine',(34,15,11),(24.5,4.5,9.5),235),('charpente',(-12,-30,15.5),(4.5,-14.5,12.3),40),('plancher',(-3,-22,22.5),(5,-13.5,15),40))
if CF.KIT=='gateway': VIEWS=(('ext',(17,34,11),(0,0,7.5),200),('face',(0,40,9),(0,0,8),180),('ville',(-17,-40,13),(0,-8,7.5),20),('porche',(6,15,5),(-1,0,5.5),200),('dessus',(-12,26,34),(0,-3,10),200),('portail',(7,-27,6),(0,-12,6),20),('chaine',(17,11,9),(9.35,2.5,8),200))
if CF.KIT=='gate_damascus': VIEWS=(('face',(3,112,26),(0,2,11),200),('ext',(48,80,34),(0,0,10),200),('ville',(-48,-82,36),(0,-4,10),20),('porte',(11,34,9),(0,2,8),200),('tour_ville',(-4,-44,21),(19,-12,9),20),('tunnel',(1.5,-4.5,17.6),(15,-4.5,16.6),290),('dessus',(-30,-55,80),(0,-2,10),200),('chaine',(42,28,13),(28,15,10),200),('flanc',(-6,30,19),(13,9,14),160))
if CF.KIT=='gate_damascus': VIEWS=VIEWS+(('terrasse',(3,-10,26.5),(-9,0,20.3),200),('escalier',(-20.8,0.1,16.8),(-11,0.1,20.6),110),('cour',(0,-32,25),(0,-2,16.5),20),('baie',(-24.5,-5.2,16.8),(-19.6,-1.5,16.3),110),('dessus',(-6,-30,60),(0,0,15),200))
if CF.KIT=='gatehouse': VIEWS=(('ext',(30,48,20),(0,-2,11),200),('ville',(-30,-62,22),(0,-8,10),20),('portes',(-18,-38,7),(-8.2,-15,3),20),('tunnel',(-24,-4.5,17.6),(0,-4.5,16.6),110),('sortie',(1.5,-4.0,17.3),(8.2,-8.5,16.2),200),('dessus',(-22,-45,52),(0,-5,12),200))
if CF.KIT=='citadel_t3': VIEWS=(('ext_se',(-38,42,22),(0,0,12),160),('ext_so',(40,42,20),(1,0,12),235),('cour',(24,-32,36),(0,1,17),20),('cour_bas',(7.5,-12,17.6),(0,3,18.5),20),('dessus',(6,-14,64),(1,-1,15),200),('bloc',(16,-26,22),(-3,-8,21),20))
if CF.KIT=='citadel_m4': VIEWS=(('ext',(26,44,14),(0,3,7.5),200),('cour',(-30,-44,16),(0,-2,7.5),20),('arcade',(-9,-24,5),(-3,-3,7),20),('dessus',(-20,-30,34),(0,0,12),200))
if CF.KIT=='citadel_m10b': VIEWS=(('ext',(52,44,20),(6,-4,7.5),235),('ext2',(-10,52,18),(8,-4,7.5),160),('cour',(-28,-52,20),(4,-8,7.5),20),('angle',(2,-30,7),(14,-11,7),20),('dessus',(-10,-40,60),(5,-8,10),200),('coin',(38,14,22),(22,-3,14),235))
if CF.KIT=='citadel_t2': VIEWS=(('ext_ne',(-46,-40,24),(0,0,14),20),('ext_se',(-44,44,22),(0,0,14),160),('cour_so',(46,40,20),(2,0,14),235),('passage',(11.6,7.6,17.0),(5.0,-1.0,16.2),200),('bouche',(12,34,19),(10,0,17),200),('bouche_n',(4,-34,19),(6,0,17),20),('dessus_tunnel',(8,0,60),(8,0,15),200),('portes',(36,9,5),(15,0,5),235),('dessus',(30,-22,62),(2,0,22),20),('cour_haut',(34,6,36),(0,0,26),235))
if CF.KIT=='citadel_t6': VIEWS=(('ext_so',(-36,40,22),(0,0,10),160),('ext_se',(38,40,20),(0,0,10),235),('arriere',(16,-44,34),(0,-2,15),20),('escalier',(0,-26,24),(0,-4,17.5),20),('terrasse',(-9,-9,27),(3,6,20.5),60),('dessus',(8,-16,60),(0,0,14),20))
if CF.KIT=='citadel_t4m': VIEWS=(('mach_pres',(25,27,13.5),(11.5,14.5,20.2),235),('ext_so',(64,74,36),(2,2,22),235),('ext_se',(-62,72,34),(2,2,22),160),('cour_no',(52,-66,44),(2,-4,22),290),('cour_ne',(-56,-70,44),(0,-6,22),20),('galerie',(14,-48,34),(0,-12,19),20),('dessus',(18,-34,86),(2,-3,22),20),('mach',(40,44,12),(10,14,20),235))
if CF.KIT=='citadel_m1': VIEWS=(('ext',(10,30,13),(0,2,8),200),('ext2',(-22,26,16),(0,-2,8),160),('cour',(16,-30,18),(0,-4,9),20),('dessus',(6,-18,34),(0,-4,12),20))
if CF.KIT=='citadel_m3a': VIEWS=(('ext',(12,34,13),(0,2,8),200),('ext2',(-26,28,16),(0,-2,8),160),('cour',(18,-34,18),(0,-4,9),20),('dessus',(6,-20,36),(0,-4,12),20))
if CF.KIT=='citadel_m3b': VIEWS=(('ext_se',(46,44,22),(0,-8,8),215),('ext_e',(-6,52,18),(-2,-8,8),180),('cour',(30,-62,24),(2,-12,8),20),('cour_n',(-44,-52,26),(-4,-10,8),330),('dessus',(-2,-40,70),(-1,-10,10),200),('coin',(20,10,24),(2,-6,15),215))
if CF.KIT=='citadel_e2': VIEWS=(('ensemble',(-30,-46,30),(4,0,8),20),('ensemble_s',(44,-44,34),(6,0,9),330),('arrivee',(4,-16,24),(11,-1,15),20),('cour',(-6,-40,16),(1,-3,6),20),('cour_s',(30,-34,18),(2,-3,7),330),('pied',(-26,-14,7),(-4,-3,3),290),('dessus',(-2,-22,40),(1,-3,8),20),('palier',(2,-12,20),(9,-3,15.5),20))
if CF.KIT=='citadel_m6a': VIEWS=(('ext_so',(40,40,22),(0,-6,8),215),('ext_s',(-10,48,18),(-2,-6,8),170),('ext_o',(50,-14,18),(0,-8,8),260),('cour',(-36,-44,26),(-2,-8,10),20),('dessus',(0,-30,60),(-1,-8,10),200),('coin',(22,16,24),(2,-3,15),215))
if CF.KIT=='citadel_m6b': VIEWS=(('ext',(20,40,14),(0,3,7.5),200),('cour',(-22,-40,16),(0,-2,7.5),20),('dessus',(-14,-26,34),(0,-3,12),200))
if CF.KIT=='citadel_m6c': VIEWS=(('ext_no',(44,44,24),(0,-8,8),215),('ext_n',(52,-10,20),(0,-10,8),260),('ext_o',(-6,50,18),(-2,-6,8),180),('cour',(-30,-58,28),(0,-14,10),20),('dessus',(-2,-30,66),(-1,-12,10),200),('m7',(26,-44,24),(6,-20,15),290))
if CF.KIT=='citadel_bastion': VIEWS=(('dessus',(4,-10,80),(4,-2,10),200),('est',(-50,-30,40),(6,0,10),20))
if CF.KIT=='citadel_p1': VIEWS=(('ext',(17,34,11),(0,0,7.5),200),('ville',(-17,-40,13),(0,-8,7.5),20),('baie',(-9,-22,10),(-6.5,-9.3,9.8),20))
if CF.KIT=='citadel_t1': VIEWS=(('ext_ne',(-62,-56,30),(0,0,14),20),('ext_se',(-60,58,28),(0,0,14),160),('cour_so',(60,52,26),(2,0,14),235),('cour_no',(58,-54,26),(2,0,14),290),('bouche_s',(15,44,20),(11,0,17),200),('passage',(11.5,9,17.0),(6.5,-9,16.6),200),('dessus',(34,-30,74),(2,0,24),20),('escalier',(15,-7,36),(6,0,28.5),290),('porte_puits',(5.2,5.5,33.5),(7.3,-2.6,28.0),200),('porte_sol',(40,-26,6),(18.9,-12.9,4),290),('sortie',(7.6,-2.5,17.0),(9.5,-9.0,16.2),200))
if CF.CFG.get('pont'): go.location.z=-36.0
if CF.CFG.get('pont'): VIEWS=(('cote',(78,44,12),(0,0,-6),235),('tablier',(1.5,40,19.5),(0,-6,16+CF.CFG['pont']['deg']*0.22),200),('dessous',(22,5,3.5),(0,-1,10),235),('dessus',(-40,-50,60),(0,0,0),20))
if os.environ.get('AMBIANT'):      # aide de rendu pour les interieurs : ciel plus fort, pas de soleil (rien n'est ajoute au modele)
    w.node_tree.nodes['Background'].inputs[1].default_value=float(os.environ['AMBIANT']); sun.data.energy=0.3
for nm,pos,tgt,saz in VIEWS if True else (('ext',(17,30,9),(0,0,7.5),200),('ville',(-19,-36,13),(0,-5,7.5),20),('parapet',(9,7,20.5),(2,-3,15.3),200),('dessus',(-14,-26,30),(0,-4,12),200)):
    if os.environ.get('VUES') and nm not in os.environ['VUES'].split(','): continue
    cam.location=pos; d=Vector(tgt)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(math.radians(52),0,math.radians(saz))
    sc.render.filepath=f'{W}/r_{CF.R}{MODE}_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

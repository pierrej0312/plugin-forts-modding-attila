import bpy, sys, os, math
from mathutils import Vector
W='/root/w/geo/gh2'; DX=-90.0
MODE=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f'{W}/gh2_sale.blend' if MODE in('sale','masque') else f'{W}/gh2.blend'); sc=bpy.context.scene
keep=set(bpy.data.collections['D_reconstruction'].all_objects)
for o in bpy.data.objects: o.hide_render = o not in keep
if MODE=='masque':
    for m in bpy.data.materials:
        if not m.name.endswith('_sale_v3'): continue
        nt=m.node_tree; tm=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and x.image and 'dirtmask' in x.image.name); mx=nt.nodes['melange_salissure']
        for l in list(nt.links):
            if l.from_node==mx: d=l.to_socket; nt.links.remove(l); nt.links.new(tm.outputs['Color'],d)
if MODE=='fil':
    for o in keep:
        if o.type=='MESH':
            m=o.modifiers.get('export_triangles')
            if m: o.modifiers.remove(m)
            w=o.modifiers.new('w','WIREFRAME'); w.thickness=0.03; w.use_replace=False; w.material_offset=1
            k=bpy.data.materials.new('k'); k.use_nodes=True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); o.data.materials.append(k)
            g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.8,0.8,0.78,1)
            n=len(o.data.materials); o.data.materials[0]=g
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'; sc.render.resolution_x=1500; sc.render.resolution_y=1000
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.5; sun.data.angle=0.05
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.7,0.75,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35; cam.data.clip_end=1000
for nm,pos,tgt,saz in (('ext',(30,52,14),(0,0,11),200),('parapet',(16,26,24),(4,5,21),200),('ville',(-34,-62,20),(0,-6,11),20),('arcade',(-3,22,7),(-7.5,6,6.0),160),('bout',(26,30,13),(16.5,0,10),200)):
    if os.environ.get('VUES') and nm not in os.environ['VUES'].split(','): continue
    cam.location=(pos[0]+DX,pos[1],pos[2]); d=Vector((tgt[0]+DX,tgt[1],tgt[2]))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(math.radians(52),0,math.radians(saz))
    sc.render.filepath=f'{W}/r_{MODE}_{nm}.png'; bpy.ops.render.render(write_still=True)
sys.stdout.flush(); os._exit(0)

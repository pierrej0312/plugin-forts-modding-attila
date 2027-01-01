import bpy, sys, math, os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; f,out=a[0],a[1]; views=[tuple(map(float,v.split(','))) for v in a[2:]]
bpy.ops.wm.open_mainfile(filepath=f)
obs=[o for o in bpy.data.objects if o.type=='MESH' and o.visible_get()]
for o in obs:
    m=bpy.data.materials.new('c'); m.diffuse_color=(0.45,0.6,0.3,1) if ('chemin' in o.name or 'sol' in o.name) else (0.8,0.72,0.6,1); o.data.materials.clear(); o.data.materials.append(m)
pts=[o.matrix_world@Vector(b) for o in obs for b in o.bound_box]
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),max(min(p.z for p in pts),-2))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts))); cen=(mn+mx)/2; R=(mx-mn).length/2
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.render.resolution_x=700; sc.render.resolution_y=500
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=40
imgs=[]
for i,d in enumerate(views):
    d=Vector(d).normalized(); cam.location=cen+d*R*2.2; cam.rotation_euler=(cen-cam.location).to_track_quat('-Z','Y').to_euler()
    p=f'{out}_{i}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); imgs.append(p)
print('IMGS',' '.join(imgs)); os._exit(0)

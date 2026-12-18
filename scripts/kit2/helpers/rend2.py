exec(open('/tmp/uvlod2.py').read().split("for f in sys.argv")[0])
import os, math
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; jobs=a[1:]   # fichier:lod ...
from mathutils import Vector
imgs=[]
for j,job in enumerate(jobs):
    f,li=job.rsplit(':',1); li=int(li)
    bpy.ops.wm.read_factory_settings(use_empty=True); root,_=import_rmv2.import_file(bpy.context,f,O)
    ls=sorted([c for c in root.children], key=lambda c:c.rmv2.camera_distance)
    for k,c in enumerate(ls):
        if k!=li:
            for o in list(c.objects): bpy.data.objects.remove(o)
    obs=[o for o in bpy.data.objects if o.type=='MESH']
    for o in obs:
        if getattr(o.rmv2,'alpha_mode','OPAQUE')!='OPAQUE': bpy.data.objects.remove(o)
    obs=[o for o in bpy.data.objects if o.type=='MESH']
    pts=[o.matrix_world@Vector(b) for o in obs for b in o.bound_box]
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),max(min(p.z for p in pts),-1))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    cen=(mn+mx)/2; R=(mx-mn).length/2
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
    d=Vector(tuple(float(v) for v in os.environ.get("CAMD","1,-1.3,0.55").split(","))).normalized(); cam.location=cen+d*R*2.6; cam.rotation_euler=(cen-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=50
    sc=bpy.context.scene; sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='SINGLE'
    sc.render.resolution_x=520; sc.render.resolution_y=420; p=f'/tmp/la/r_{j}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); imgs.append(p)
open(out,'w').write('\n'.join(imgs)); os._exit(0)

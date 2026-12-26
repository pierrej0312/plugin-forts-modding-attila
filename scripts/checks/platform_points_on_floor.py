# every platform point on a floor: grid of 0.25 m inside each platform polygon of one state, ray down from 0.6 m above onto the LOD 0 of the given models.
# usage: python plat_sol.py -- <tech> <state index 0|1> <mirror x: 1|-1> file...   (pieces are tested together: all platforms of that state against all models)
import sys, os, math
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2'); sys.path.insert(0,'/root/w')
import bpy, io_scene_rmv2, cs2rw; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; T=cs2rw.read(open(A[0],'rb').read()); ST=int(A[1]); MX=float(A[2]); F=A[3:]
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
bpy.ops.wm.read_factory_settings(use_empty=True); V=[]; P=[]
for f in F:
    root,_=import_rmv2.import_file(bpy.context,f,OPTS); lod0=sorted(root.children,key=lambda c:c.rmv2.camera_distance)[0]
    for o in lod0.objects:
        me=o.data; n=len(V); V+= [o.matrix_world@v.co for v in me.vertices]; P+=[tuple(n+i for i in p.vertices) for p in me.polygons]
bv=BVHTree.FromPolygons(V,P)
def inside(x,z,q):
    c=False
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]
        if (a[2]>z)!=(b[2]>z) and x<(b[0]-a[0])*(z-a[2])/(b[2]-a[2])+a[0]: c=not c
    return c
tot=bad=0; worst=[]
for pc in T['pieces']:
    if ST>=len(pc['destructs']): continue
    for qi,q in enumerate(pc['destructs'][ST]['platforms']['polys']):
        v=[[MX*p[0],p[1],p[2]] for p in q['verts']]; xs=[p[0] for p in v]; zs=[p[2] for p in v]; n=q['normal']; nb=0; nt=0
        x=min(xs)+0.05
        while x<max(xs):
            z=min(zs)+0.05
            while z<max(zs):
                if inside(x,z,v):
                    # height on the polygon plane through vertex 0
                    a=v[0]; nx=MX*n[0]; y=a[1]-((x-a[0])*nx+(z-a[2])*n[2])/n[1]
                    h=bv.ray_cast(Vector((-x,-z,y+0.6)),Vector((0,0,-1)),3.0); nt+=1
                    g=None if h[0] is None else (y-h[0].z)
                    if g is None or abs(g)>0.06: nb+=1; worst.append((round(x,2),round(y,2),round(z,2),None if g is None else round(g,2),pc['name'],qi))
                z+=0.25
            x+=0.25
        tot+=nt; bad+=nb
        if nb: print('   %s poly %d: %d of %d points off the floor'%(pc['name'],qi,nb,nt))
print('PLAT state %d: points %d, off the floor (more than 6 cm or nothing under) %d'%(ST+1,tot,bad)); print("   off, without the stair (gap 0.08 to 0.13) and without the 10 cm under the parapet (z 0.55):",[w for w in worst if not (w[3] is not None and abs(w[3])<=0.13) and abs(w[2]-0.55)>0.01][:40])
os._exit(0)

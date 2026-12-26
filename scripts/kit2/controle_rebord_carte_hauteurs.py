import bpy,os,numpy as np,collections,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/root/w/wm/working_models/citadelle/citadelle.blend')
V=[];T=[];B=[];names=[]
for c in bpy.context.scene.collection.children:
    nm=c.name.replace('crusader_jerusalem_fort_citadelle_',''); bi=len(names); names.append(nm)
    for o in c.all_objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); mw=o.matrix_world; base=len(V); V+=[mw@v.co for v in me.vertices]
        for lt in me.loop_triangles: T.append(tuple(base+x for x in lt.vertices)); B.append(bi)
bvh=BVHTree.FromPolygons(V,T)
S=0.15; x0,x1,y0,y1=-120,35,-55,150; nx=int((x1-x0)/S); ny=int((y1-y0)/S)
H=np.full((ny,nx),-99.0,np.float32); O=np.full((ny,nx),-1,np.int16); d=Vector((0,0,-1))
for j in range(ny):
    y=y0+(j+.5)*S
    for i in range(nx):
        loc,nor,idx,dist=bvh.ray_cast(Vector((x0+(i+.5)*S,y,60)),d)
        if loc is not None: H[j,i]=loc.z; O[j,i]=B[idx]
np.save('/tmp/wm_r/H.npy',H); np.save('/tmp/wm_r/O.npy',O); json.dump(dict(names=names,S=S,x0=x0,y0=y0),open('/tmp/wm_r/H.json','w'))
print('FAIT',H.shape)
os._exit(0)

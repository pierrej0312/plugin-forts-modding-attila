import bpy, bmesh, sys, math, json, os, pickle
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
W='/root/w/geo/kit2'
src=open(W+'/cit_ensemble.py').read().split('\n'); i0=next(i for i,l in enumerate(src) if l.startswith('PT = ')); i1=next(i for i,l in enumerate(src) if l.startswith("POSE['p2']"))
ns=dict(json=json,os=os,P='jerusalem_citadel_fort_'); exec('\n'.join(src[i0:i1+1]),ns); POSE=ns['POSE']
STEP=0.15; X0,X1,Z0,Z1=-32.0,118.0,-148.0,52.0; NX=int((X1-X0)/STEP); NZ=int((Z1-Z0)/STEP)
H=np.full((NZ,NX),-99.0,np.float32); OWN=np.full((NZ,NX),-1,np.int16); H2={}; SEC={}; names=sorted(POSE)
for bi,k in enumerate(names):
    fb,org,ang=POSE[k]
    if not os.path.exists(f'{W}/{fb}'): print('MISSING',k,fb); continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f'{W}/{fb}') as (s_,d_): d_.objects=list(s_.objects)
    Mx=Matrix.Translation((-org[0],-org[1],0))@Matrix.Rotation(math.radians(ang),4,'Z')
    bm=bmesh.new()
    for o in d_.objects:
        if o is None or o.type!='MESH' or 'chaine' in o.name or 'bois' in o.name: continue
        me=o.data.copy(); me.transform(Mx@o.matrix_world); bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces)
    V=[(-v.co.x,-v.co.y,v.co.z) for v in bm.verts]   # world x, z, height
    tree=BVHTree.FromPolygons([Vector(v) for v in V],[[v.index for v in f.verts] for f in bm.faces])
    xs=[v[0] for v in V]; zs=[v[1] for v in V]
    ia,ib=max(0,int((min(xs)-X0)/STEP)),min(NX,int((max(xs)-X0)/STEP)+1); ja,jb=max(0,int((min(zs)-Z0)/STEP)),min(NZ,int((max(zs)-Z0)/STEP)+1)
    hk=np.full((jb-ja,ib-ia),-99.0,np.float32); dn=Vector((0,0,-1))
    for j in range(ja,jb):
        z=Z0+(j+0.5)*STEP
        for i in range(ia,ib):
            h=tree.ray_cast(Vector((X0+(i+0.5)*STEP,z,60.0)),dn)
            if h[0] is not None:
                hh=h[0].z; hk[j-ja,i-ia]=hh
                if hh>H[j,i]: H[j,i]=hh; OWN[j,i]=bi
    H2[k]=(ia,ja,hk)
    for y in (1.0,8.0,15.6):
        b2=bm.copy(); r=bmesh.ops.bisect_plane(b2,geom=b2.verts[:]+b2.edges[:]+b2.faces[:],plane_co=(0,0,y),plane_no=(0,0,1))
        SEC[(k,y)]=[((-e.verts[0].co.x,-e.verts[0].co.y),(-e.verts[1].co.x,-e.verts[1].co.y)) for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]; b2.free()
    bm.free(); print('done',k,len(V)); sys.stdout.flush()
pickle.dump(dict(H=H,OWN=OWN,H2=H2,SEC=SEC,names=names,geo=(X0,Z0,STEP)),open('/tmp/audit_j.pkl','wb'))
os._exit(0)

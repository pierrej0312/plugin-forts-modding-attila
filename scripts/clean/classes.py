import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
sys.path.insert(0,'/root/w/geo/clean'); import clean_geo as cg
path,col=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.open_mainfile(filepath=path)
objs=[o for r in bpy.data.collections[col].children if 'piece02' not in r.name for o in r.all_objects if o.type=='MESH' and 'chaine' not in o.name]
T,owner=cg.tri_arrays(objs)
bvh=BVHTree.FromPolygons([tuple(p) for t in T for p in t],[(3*i,3*i+1,3*i+2) for i in range(len(T))])
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1)/2; N=N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
lo=T.reshape(-1,3).min(0); hi=T.reshape(-1,3).max(0)
ND=600; k=np.arange(ND)+.5; phi=np.arccos(1-2*k/ND); th=math.pi*(1+5**.5)*k
SPH=np.stack([np.cos(th)*np.sin(phi),np.sin(th)*np.sin(phi),np.cos(phi)],1)
def esc(p,n):
    c=0
    for d in SPH[SPH@n>0.03]:
        if bvh.ray_cast(Vector(p),Vector(d))[0] is None:
            if d[2]<-1e-3:
                t=(lo[2]-p[2])/d[2]; q=p+d*t
                if lo[0]<q[0]<hi[0] and lo[1]<q[1]<hi[1]: continue
            c+=1
            if c>=3: return True
    return False
cls={}
for i in range(len(T)):
    if A[i]<1e-8: continue
    F=B=False
    for s in cg.samples(T[i]):
        if not F and esc(s+N[i]*cg.OFF,N[i]): F=True
        if not B and esc(s-N[i]*cg.OFF,-N[i]): B=True
    cls[i]=('F' if F else '')+('B' if B else '') or 'cache'
S=defaultdict(lambda:[0,0.0])
for i,c in cls.items(): S[c][0]+=1; S[c][1]+=A[i]
print({k:(v[0],round(v[1],1)) for k,v in S.items()})
for c in ('B','FB'):
    G=defaultdict(lambda:[0,0.0,[]])
    for i,cc in cls.items():
        if cc!=c: continue
        ctr=T[i].mean(0); k=(objs[owner[i][0]].name[-8:],tuple(int(round(x)) for x in N[i]),round(float(ctr[2])/4)*4,round(float(ctr[1])/4)*4, round(float(abs(ctr[0]))/6)*6)
        G[k][0]+=1; G[k][1]+=A[i]; G[k][2].append(np.round(ctr,2).tolist())
    print('classe',c)
    for k,v in sorted(G.items(),key=lambda x:-x[1][1])[:45]: print('  ',k,'tris',v[0],'aire',round(v[1],1),v[2][:2])

bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('cls'); idx=[i for i in cls if cls[i]!='cache']
me.from_pydata([tuple(p) for i in idx for p in T[i]],[],[(3*k,3*k+1,3*k+2) for k in range(len(idx))])
cols={'F':(0.75,0.75,0.72,1),'B':(1,0.05,0.05,1),'FB':(1,0.6,0.0,1)}
for nm,c in cols.items():
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=c
    if nm!='F': b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=0.6
    me.materials.append(m)
for k,i in enumerate(idx): me.polygons[k].material_index=list(cols).index(cls[i])
ob=bpy.data.objects.new('cls',me); bpy.context.scene.collection.objects.link(ob)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.render.resolution_x=1300; sc.render.resolution_y=900
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=35
from mathutils import Vector as V
for nm,pos,tgt in (('ext_haut',(48,60,45),(0,-4,10)),('ville_haut',(-48,-70,45),(0,-4,10)),('ext_bas',(20,45,6),(0,0,9)),('ville_bas',(-20,-55,6),(0,-9,9)),('dessus',(0.1,-4.5,95),(0,-4.6,0)),('flanc',(60,-4,14),(0,-4,10))):
    cam.location=pos; d=V(tgt)-V(pos); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath='/root/w/geo/clean/cls_%s_%s.png'%(col[:1],nm); bpy.ops.render.render(write_still=True)
json.dump({str(i):c for i,c in cls.items()},open('/root/w/geo/clean/classes_%s.json'%col,'w'))
sys.stdout.flush(); os._exit(0)

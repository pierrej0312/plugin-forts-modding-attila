# preuve "rien de visible n'a change" : memes rayons sur la collection d'origine et la collection nettoyee, on compare la profondeur du 1er impact
# + envers visibles (trous de culling) dans chacune.  usage : python cmpvis.py -- <blend> <colA> <colC> [dxC]
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
sys.path.insert(0,'/root/w/geo/clean'); import clean_geo as cg
a=sys.argv[sys.argv.index('--')+1:]; path,colA,colC=a[:3]; dxC=float(a[3]) if len(a)>3 else 0.0
bpy.ops.wm.open_mainfile(filepath=path)
def build(col,dx):
    bm=bmesh.new(); names=[]
    for o in bpy.data.collections[col].all_objects:
        if o.type!='MESH' or 'chaine' in o.name: continue
        b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); bmesh.ops.translate(b2,verts=b2.verts,vec=(-dx,0,0)); me=bpy.data.meshes.new('t'); b2.to_mesh(me); n0=len(bm.faces); bm.from_mesh(me); names+=[o.name]*(len(bm.faces)-n0); b2.free()
    bm.faces.ensure_lookup_table(); bm.normal_update(); return bm,BVHTree.FromBMesh(bm),names
A,bA,nA=build(colA,0.0); C,bC,nC=build(colC,dxC)
co=np.array([v.co[:] for v in A.verts]); lo=co.min(0); hi=co.max(0); c=(lo+hi)/2; R=float(np.linalg.norm(hi-lo))
rays=[]
for el in (2,10,25,45,70,88):
    for az in range(0,360,10):
        e=math.radians(el); z=math.radians(az+3.3); d=-Vector((math.cos(e)*math.cos(z),math.cos(e)*math.sin(z),math.sin(e)))
        r=d.cross(Vector((0,0,1))).normalized(); u=r.cross(d).normalized()
        for i in range(60):
            for j in range(60):
                rays.append((Vector(c)-d*R*1.5+r*(((i+.37)/60-.5)*R)+u*(((j+.53)/60-.5)*R),d))
n_ortho=len(rays)
# points de vue a hauteur d'homme (sol, passage, chemin de ronde), hors de la matiere
TA,_=cg.tri_arrays([o for o in bpy.data.collections[colA].all_objects if o.type=='MESH' and 'chaine' not in o.name])
eyes=np.array([(x,y,z) for z in (1.7,16.7,24.7) for x in np.arange(lo[0]-6.37,hi[0]+6.1,2.0) for y in np.arange(lo[1]-6.37,hi[1]+6.1,2.0)])
_bm=A; 
def _free(e):
    n=0
    for d in dirs0:
        if d[2]>-0.05 and bA.ray_cast(Vector(e),Vector(d))[0] is None: n+=1
    return n>=3
rng0=np.random.default_rng(5); dirs0=rng0.normal(size=(300,3)); dirs0/=np.linalg.norm(dirs0,axis=1)[:,None]
eyes=np.array([e for e in eyes if _free(e)])
rng=np.random.default_rng(3); dirs=rng.normal(size=(150,3)); dirs/=np.linalg.norm(dirs,axis=1)[:,None]
for e in eyes:
    for d in dirs: rays.append((Vector(e),Vector(d)))
print('rayons',len(rays),'dont',n_ortho,'orthographiques ;',len(eyes),'points de vue a hauteur d homme')
KA=defaultdict(int); diff=0; diff_sol=0; hitsA=0; backA=defaultdict(int); backC=defaultdict(int); ex=[]
for k,(o,d) in enumerate(rays):
    hA=bA.ray_cast(o,d); hC=bC.ray_cast(o,d)
    if hA[0] is None and hC[0] is None: continue
    hitsA+=1
    if (hA[0] is None)!=(hC[0] is None) or abs(hA[3]-hC[3])>0.003:
        diff+=1; diff_sol+= ((hA[0] or hC[0]).z>0.0)
        if hA[0] is not None and hA[0].z>0: KA[hA[2]]+=1
        if len(ex)<0: ex.append((k<n_ortho,[round(x,2) for x in (hA[0] or hC[0])],None if hA[0] is None else round(hA[3],3),None if hC[0] is None else round(hC[3],3)))
    if hA[0] is not None and A.faces[hA[2]].normal.dot(d)>1e-4 and (hA[0].z>-0.05): backA[hA[2]]+=1
    if hC[0] is not None and C.faces[hC[2]].normal.dot(d)>1e-4 and (hC[0].z>-0.05): backC[hC[2]]+=1
print('rayons touchant le modele',hitsA,'| premier impact different entre les deux',diff,'dont au-dessus du sol',diff_sol); 
for i,n in sorted(KA.items(),key=lambda x:-x[1])[:14]:
    f=A.faces[i]; print('   face A perdue: rayons',n,'n',[round(x,2) for x in f.normal],'aire',round(f.calc_area(),2),'sommets',[[round(x,2) for x in v.co] for v in f.verts])
for nm,B,bk,nn in (('origine',A,backA,nA),('nettoyee',C,backC,nC)):
    print(nm,': impacts sur un envers',sum(bk.values()),'| faces concernees',len(bk),'| aire',round(sum(B.faces[i].calc_area() for i in bk),1))
G=defaultdict(lambda:[0,0.0,[]])
for i,n in backC.items():
    f=C.faces[i]; cc=f.calc_center_median(); k=(nC[i][-8:],tuple(round(x) for x in f.normal),round(cc.z/4)*4,round(cc.y/4)*4)
    G[k][0]+=n; G[k][1]+=f.calc_area(); G[k][2].append([round(x,2) for x in cc])
for k,v in sorted(G.items(),key=lambda x:-x[1][0])[:30]: print('  envers visible',k,'impacts',v[0],'aire',round(v[1],1),v[2][:3])
json.dump({'backC':[[list(C.faces[i].calc_center_median()),list(C.faces[i].normal),n] for i,n in backC.items()]},open('/root/w/geo/clean/back.json','w'))
sys.stdout.flush(); os._exit(0)

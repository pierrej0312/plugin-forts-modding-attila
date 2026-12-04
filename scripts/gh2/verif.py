import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
sys.path.insert(0,'/root/w/geo/clean'); sys.path.insert(0,'/root/w'); import clean_geo as cg, cs2rw
bpy.ops.wm.open_mainfile(filepath='/root/w/geo/gh2/gh2.blend')
D=bpy.data.collections['D_reconstruction']; DX=-90.0
p1=[c for c in D.children if 'piece01' in c.name][0]
objs=[o for o in p1.all_objects if o.type=='MESH' and 'chaine' not in o.name]
T,owner=cg.tri_arrays(objs); T=T-np.array([DX,0,0])
occ_objs=[o for r in D.children if 'piece02' not in r.name for o in r.all_objects if o.type=='MESH' and 'chaine' not in o.name]
OCC,_=cg.tri_arrays(occ_objs); OCC=OCC-np.array([DX,0,0])
HF,HB=cg.ext_hits(T,OCC)
print('rayons exterieurs : impacts de face',int(HF.sum()),'| impacts sur un envers',int(HB.sum()),'| triangles vus de dos',int((HB>0).sum()))
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
for i in np.argsort(-HB)[:8]:
    if HB[i]>0: print('   envers',int(HB[i]),np.round(T[i].mean(0),2).tolist(),np.round(N[i]/np.linalg.norm(N[i]),1).tolist(),objs[owner[i][0]].name)
# pieces selectionnables au L
st=[o for o in objs if 'pierre' in o.name][0]; bm=bmesh.new(); bm.from_mesh(st.data); seen=set(); comps=[]
for f in bm.faces:
    if f in seen: continue
    s=[f]; seen.add(f); c=[]
    while s:
        g=s.pop(); c.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in seen: seen.add(h); s.append(h)
    comps.append(c)
comps.sort(key=lambda c:-len(c)); print('pieces (L) :',len(comps),'| corps :',len(comps[0]),'faces, quads',sum(len(f.verts)==4 for f in comps[0]),'ngones',sum(len(f.verts)>4 for f in comps[0]),'tris',sum(len(f.verts)==3 for f in comps[0]))
print('decors :',Counter((len(c),sum(len(f.verts)==4 for f in c)) for c in comps[1:]).most_common(12))
print('aretes a 3 faces ou plus',sum(len(e.link_faces)>2 for e in bm.edges),'| sommets',len(bm.verts),'| coutures',sum(e.seam for e in bm.edges),'| aretes vives',sum(not e.smooth for e in bm.edges))
uv=bm.loops.layers.uv['UVMap']; a=np.array([l[uv].uv[:] for f in bm.faces for l in f.loops]); print('UV : v min',a[:,1].min().round(4),'max',a[:,1].max().round(4))
# plateformes du fichier tech vs sol visible
d=cs2rw.read(open('/root/w/kit_final/jerusalem_fort_gatehouse/jerusalem_fort_gatehouse_tech.cs2.parsed','rb').read())
allbm=bmesh.new(); mats=[]
for o in occ_objs:
    b2=bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); bmesh.ops.translate(b2,verts=b2.verts,vec=(-DX,0,0)); me=bpy.data.meshes.new('t'); b2.to_mesh(me); n0=len(allbm.faces); allbm.from_mesh(me); mats+=[o.data.materials[0].name]*(len(allbm.faces)-n0)
allbm.faces.ensure_lookup_table(); bvh=BVHTree.FromBMesh(allbm); gaps=[]; mm=Counter()
for pc in d['pieces']:
    for p in pc['destructs'][0]['platforms']['polys']:
        v=np.array(p['verts']); c=v.mean(0)
        for q in [c]+[c+(x-c)*0.7 for x in v]:
            b=Vector((-q[0],-q[2],q[1])); r=bvh.ray_cast(b+Vector((0,0,3)),Vector((0,0,-1)),8)
            gaps.append(None if r[0] is None else round(r[0].z-b.z,3)); mm[None if r[0] is None else mats[r[2]]]+=1
print('plateformes : points',len(gaps),'sans sol',gaps.count(None),'ecart min/max',min(g for g in gaps if g is not None),max(g for g in gaps if g is not None),dict(mm))
# collision du fichier tech : sommets hors du nouveau modele ?
sys.stdout.flush(); os._exit(0)

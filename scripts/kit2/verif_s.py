import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
sys.path.insert(0,'/root/w/geo/clean'); sys.path.insert(0,'/root/w'); import clean_geo as cg, cs2rw
sys.path.insert(0,'/root/w/geo/kit2'); import kit2_cfg as CF
bpy.ops.wm.open_mainfile(filepath=CF.BLEND)
D=bpy.data.collections[CF.COLL]; objs=[o for o in D.all_objects if o.type=='MESH' and 'chaine' not in o.name]
R={}
T,owner=cg.tri_arrays(objs); HF,HB=cg.ext_hits(T,T)
R['rayons_ext']=dict(face=int(HF.sum()),envers=int(HB.sum()),tri_vus_de_dos=int((HB>0).sum()))
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
for i in np.argsort(-HB)[:6]:
    if HB[i]>0: print('   envers',int(HB[i]),np.round(T[i].mean(0),2).tolist(),np.round(N[i]/np.linalg.norm(N[i]),1).tolist(),objs[owner[i][0]].name)
for o in objs:
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); comps=[]
    for f in bm.faces:
        if f in seen: continue
        s=[f]; seen.add(f); c=[]
        while s:
            g=s.pop(); c.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); s.append(h)
        comps.append(len(c))
    pos=len({tuple(round(x,4) for x in v.co) for v in bm.verts})
    uv=bm.loops.layers.uv['UVMap']; a=np.array([l[uv].uv[:] for f in bm.faces for l in f.loops])
    R[o.name]=dict(sommets=len(bm.verts),positions=pos,ratio=round(len(bm.verts)/pos,2),faces=len(bm.faces),quads=sum(len(f.verts)==4 for f in bm.faces),ngones=sum(len(f.verts)>4 for f in bm.faces),tris=sum(len(f.verts)==3 for f in bm.faces),pieces_L=sorted(comps,reverse=True),aretes_3faces=sum(len(e.link_faces)>2 for e in bm.edges),coutures=sum(e.seam for e in bm.edges),vives=sum(not e.smooth for e in bm.edges),v_px=[round((1-a[:,1].max())*(4096 if 'pierre' in o.name else 1024)),round((1-a[:,1].min())*(4096 if 'pierre' in o.name else 1024))])
d=cs2rw.read(open(CF.TECH,'rb').read())
allbm=bmesh.new(); mats=[]
for o in objs:
    n0=len(allbm.faces); allbm.from_mesh(o.data); mats+=[o.name]*(len(allbm.faces)-n0)
allbm.faces.ensure_lookup_table(); bvh=BVHTree.FromBMesh(allbm)
L={}
for pc in d['pieces']:
    ds=pc['destructs'][0]; gaps=[]; mm=Counter()
    for p in ds['platforms']['polys']:
        v=np.array(p['verts']); c=v.mean(0)
        for q in [c]+[c+(x-c)*0.7 for x in v]:
            b=Vector((-q[0],-q[2],q[1])); r=bvh.ray_cast(b+Vector((0,0,3)),Vector((0,0,-1)),8)
            gaps.append(None if r[0] is None else round(r[0].z-b.z,3)); mm[None if r[0] is None else mats[r[2]]]+=1
    g=[x for x in gaps if x is not None]
    L[pc.get('name','?')]=dict(etats=len(pc['destructs']),plateformes=len(ds['platforms']['polys']),points=len(gaps),sans_sol=gaps.count(None),ecart_min=min(g) if g else None,ecart_max=max(g) if g else None,sol=dict((str(k),v) for k,v in mm.items()),
        ef_lines=[len(x.get('eflines',[])) if isinstance(x.get('eflines'),list) else str(type(x.get('eflines'))) for x in pc['destructs']],cles=sorted(ds.keys()))
R['tech']=L
em=[]
for e in d['pieces'][0]['destructs'][0].get('arrow_emitters',[]):
    m=e['m']; p=Vector((-m[12],-m[14],m[13])); c=Vector((0,-4.65,p.z)); n=(p-c); n=Vector((n.x,0,0)).normalized() if abs(abs(p.x)-6.0)<0.01 else Vector((0,n.y,0)).normalized()
    r=bvh.ray_cast(p+n*3.0,-n,6.0); em.append(dict(nom=e['name'][-9:],pos_jeu=[round(x,2) for x in m[12:15]],renfoncement_m=None if r[0] is None else round(3.0-r[3],2)*-1))
if em: R['emetteurs']=em
wood=[o for o in objs if 'bois' in o.name]
if wood:
    bw=bmesh.new(); bw.from_mesh(wood[0].data); bvw=BVHTree.FromBMesh(bw); res=[]
    for pc in d['pieces']:
        for e in pc['destructs'][0]['eflines']:
            for t in (0.0,0.5,1.0):
                q=np.array(e['start'])*(1-t)+np.array(e['end'])*t
                for h in (0.3,1.0,1.7):
                    b=Vector((-q[0],-q[2],q[1]+h)); r=bvw.find_nearest(b); res.append((round((r[0]-b).length,3),e['name']))
    res.sort(); R['ef_lines_vs_bois']=dict(distance_min_m=res[0][0],ligne=res[0][1],a_moins_de_30cm=len({n for dd,n in res if dd<0.3}))
    hits=0; tot=0
    for pc in d['pieces']:
        for p in pc['destructs'][0]['platforms']['polys']:
            v=np.array(p['verts']); a0,a1=v.min(0),v.max(0)
            for x in np.arange(a0[0]+0.05,a1[0],0.1):
                for z in np.arange(a0[2]+0.05,a1[2],0.1):
                    tot+=1; r=bvw.ray_cast(Vector((-x,-z,15.02)),Vector((0,0,1)),2.0); hits+= r[0] is not None
    R['plateformes_sous_bois_a_moins_de_2m']=dict(points=tot,touches=hits)
print(json.dumps(R,indent=1,ensure_ascii=False)); json.dump(R,open(f'/root/w/geo/kit2/verif_{CF.KIT}.json','w'),indent=1,ensure_ascii=False)
sys.stdout.flush(); os._exit(0)

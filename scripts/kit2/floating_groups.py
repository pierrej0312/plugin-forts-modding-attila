# floating islands: connected mesh parts that neither touch nor cross any other part of the model (all objects together)
import bpy,sys,os,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
f=sys.argv[sys.argv.index('--')+1]; TOL=float(os.environ.get('TOL','0.03'))
bpy.ops.wm.open_mainfile(filepath=f)
isl=[]
for o in bpy.data.objects:
    if o.type!='MESH' or 'vantaux' in o.name or 'bois' in o.name: continue
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bm.verts.ensure_lookup_table(); seen=set()
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); fs=set()
        while st:
            a=st.pop()
            for fa in a.link_faces: fs.add(fa)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        vs=[]; tr=[]; ix={}
        for fa in fs:
            t=[]
            for w in fa.verts:
                if w.index not in ix: ix[w.index]=len(vs); vs.append(w.co.copy())
                t.append(ix[w.index])
            tr.append(t)
        isl.append((o.name,vs,tr))
    bm.free()
print(os.path.basename(f),'islands',len(isl))
trees=[BVHTree.FromPolygons(vs,tr) for _,vs,tr in isl]
par=list(range(len(isl)))
def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
bb=[]
for n,vs,tr in isl:
    bb.append((Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))),Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))))
for i in range(len(isl)):
    for j in range(i+1,len(isl)):
        if fd(i)==fd(j): continue
        a0,a1=bb[i]; b0,b1=bb[j]
        if any(a0[k]>b1[k]+TOL or b0[k]>a1[k]+TOL for k in range(3)): continue
        t=bool(trees[i].overlap(trees[j]))
        if not t:
            for v in isl[i][1]:
                r=trees[j].find_nearest(v,TOL)
                if r[0] is not None: t=True; break
        if not t:
            for v in isl[j][1]:
                r=trees[i].find_nearest(v,TOL)
                if r[0] is not None: t=True; break
        if t: par[fd(i)]=fd(j)
gr={}
for i in range(len(isl)): gr.setdefault(fd(i),[]).append(i)
G=sorted(gr.values(),key=lambda g:-sum(len(isl[i][2]) for i in g))
print('groups',len(G),'main group tris',sum(len(isl[i][2]) for i in G[0]))
for g in G[1:]:
    mn=Vector([min(bb[i][0][k] for i in g) for k in range(3)]); mx=Vector([max(bb[i][1][k] for i in g) for k in range(3)]); d=mx-mn
    print('  FLOATING group: %d islands (%s) tris %d size %.2f x %.2f x %.2f min(%.2f %.2f %.2f) max(%.2f %.2f %.2f)'%(len(g),','.join(sorted(set(isl[i][0] for i in g))),sum(len(isl[i][2]) for i in g),d.x,d.y,d.z,*mn,*mx))
print('floating groups',len(G)-1)
os._exit(0)

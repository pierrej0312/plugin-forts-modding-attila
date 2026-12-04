import bpy, bmesh, sys, os, math
import numpy as np
sys.argv_keep=sys.argv; 
sys.path.insert(0,'/root/w/geo/clean'); import clean_geo as cg
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
o=bpy.data.objects['piece01_destruct01_lod01_lod0']; me=o.data
bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area()<1e-8], context='FACES')
print('T',cg.fix_T(bm)); print(cg.weld_manifold(bm))
bm.faces.ensure_lookup_table(); bm.faces.index_update()
seen=set(); pieces=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); comp=[]
    while st:
        g=st.pop(); comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    pieces.append(comp)
closed=[c for c in pieces if all(len(e.link_faces)==2 for f in c for e in f.edges)]
opn=[c for c in pieces if c not in closed]
print('pieces',len(pieces),'fermees',len(closed),'ouvertes',len(opn))
def vol(c):
    return sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in c)/3
print('volumes negatifs (retournees) parmi fermees',sum(1 for c in closed if vol(c)<0))
for c in sorted(opn,key=lambda c:-sum(f.calc_area() for f in c))[:40]:
    co=np.array([v.co[:] for f in c for v in f.verts]); oe=[e for f in c for e in f.edges if len(e.link_faces)!=2]
    oe=set(oe)
    print(' ouverte: faces',len(c),'aire',round(sum(f.calc_area() for f in c),1),'bbox',np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist(),'aretes libres',len(oe),'long',round(sum(e.calc_length() for e in oe),1),'nb3+',sum(len(e.link_faces)>2 for e in oe))
sys.stdout.flush(); os._exit(0)

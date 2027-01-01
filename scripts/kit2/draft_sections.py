import bpy, sys, os, math, glob, bmesh
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; k=A[0]; HS=[float(t) for t in A[1].split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True)
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
key='jerusalem_citadel_fort_'+k
for f in sorted(glob.glob(f'/root/w/cit/destr/final/{key}/{key}_piece0?_destruct01.rigid_model_v2')):
    root,_=import_rmv2.import_file(bpy.context,f,OPTS); lods=sorted(root.children,key=lambda c:c.rmv2.camera_distance)
    pn=[t for t in os.path.basename(f).split('_') if t.startswith('piece')][0]
    for o in lods[0].objects:
        zs=sorted({round((o.matrix_world@v.co).z,2) for v in o.data.vertices}); print(pn,o.name,'faces',len(o.data.polygons),'z levels',zs[:40])
        if 'chaine' in o.name or len(o.data.polygons)<30:
            xs=[(o.matrix_world@v.co) for v in o.data.vertices]; print('   bbox game x',round(-max(v.x for v in xs),2),round(-min(v.x for v in xs),2),'z',round(-max(v.y for v in xs),2),round(-min(v.y for v in xs),2),'y',round(min(v.z for v in xs),2),round(max(v.z for v in xs),2)); 
            if len(o.data.polygons)>=30 or pn!='piece01': continue
        if pn!='piece01' or 'chaine' in o.name: continue
        for h in HS:
            bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
            r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,h),plane_no=(0,0,1))
            E=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
            adj={}
            for e in E:
                a,b=e.verts; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
            seen=set(); loops=[]
            for s in adj:
                if s in seen: continue
                st=[s]; comp=[]
                while st:
                    v=st.pop()
                    if v in seen: continue
                    seen.add(v); comp.append(v); st+=adj[v]
                # order
                ends=[v for v in comp if len(adj[v])==1]; cur=ends[0] if ends else comp[0]; order=[cur]; prev=None
                while True:
                    nx=[w for w in adj[cur] if w is not prev and w not in order]
                    if not nx: break
                    prev,cur=cur,nx[0]; order.append(cur)
                P=[(round(-v.co.x,2),round(-v.co.y,2)) for v in order]
                # drop collinear
                Q=[]
                for i,p in enumerate(P):
                    if 0<i<len(P)-1:
                        a,b=P[i-1],P[i+1]; cr=(p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0])
                        if abs(cr)<0.02: continue
                    Q.append(p)
                loops.append(('open' if ends else 'closed',Q))
            print(f' section y={h}:',len(loops),'loops')
            for t,Q in sorted(loops,key=lambda l:-len(l[1])): print('    ',t,len(Q),Q[:60])
            bm.free()
sys.stdout.flush(); os._exit(0)

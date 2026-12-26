# stone faces above ground whose texture scale is far from 100 px/m (atlas 2048 x 4096) along one of their edges
import bpy,sys,os,bmesh
f=sys.argv[sys.argv.index('--')+1]; Z0=float(os.environ.get('Z0','0.3')); K=float(os.environ.get('K','2.5'))
bpy.ops.wm.open_mainfile(filepath=f); n=0; tot=0
for o in bpy.data.objects:
    if o.type!='MESH' or 'pierre' not in o.name: continue
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); L=bm.loops.layers.uv.get('UVMap')
    for fa in bm.faces:
        a=fa.calc_area(); zs=[v.co.z for v in fa.verts]
        if a<0.3 or max(zs)<Z0: continue
        ls=list(fa.loops); w=[]
        for i in range(len(ls)):
            p=ls[i]; q=ls[(i+1)%len(ls)]; d3=(p.vert.co-q.vert.co).length
            if d3<0.25: continue
            du=abs(p[L].uv.x-q[L].uv.x)*2048; dv=abs(p[L].uv.y-q[L].uv.y)*4096; px=(du*du+dv*dv)**0.5/d3
            w.append(px)
        if not w: continue
        tot+=1
        if max(w)==0: continue      # one texel: darkened slit
        if min(w)<100/K or max(w)>100*K:
            n+=1; c=fa.calc_center_median()
            print('  %-15s area %5.2f n(%.1f %.1f %.1f) at (%.2f %.2f %.2f) z %.2f..%.2f  px/m %.0f..%.0f'%(o.name,a,*fa.normal,*c,min(zs),max(zs),min(w),max(w)))
    bm.free()
print(os.path.basename(f),'faces',tot,'off-scale',n)
os._exit(0)

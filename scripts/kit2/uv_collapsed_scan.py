# faces whose UV is collapsed in one direction (stripes; declared hidden) but that can be seen from outside, above ground
import bpy,sys,os,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
f=sys.argv[sys.argv.index('--')+1]; Z0=float(os.environ.get('Z0','0.3'))
bpy.ops.wm.open_mainfile(filepath=f)
tris=[]; vs=[]; cand=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); L=bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.active
    for fa in bm.faces:
        b=len(vs); vs+= [v.co.copy() for v in fa.verts]; tris.append(list(range(b,b+len(fa.verts))))
        if L is None or 'vantaux' in o.name or 'bois' in o.name: continue
        us=[l[L].uv for l in fa.loops]; du=max(u.x for u in us)-min(u.x for u in us); dv=max(u.y for u in us)-min(u.y for u in us)
        a=fa.calc_area()
        if a>0.2 and ((du<1e-5) != (dv<1e-5)):      # one direction only: stripes. Both collapsed = one texel (darkened slit), by design
             cand.append((o.name,a,fa.normal.copy(),fa.calc_center_median(),[v.co.copy() for v in fa.verts]))
    bm.free()
t=BVHTree.FromPolygons(vs,tris)
dirs=[]
for i in range(12):
    for el in (5,20,40,60,80):
        a=math.radians(i*30); e=math.radians(el); dirs.append(Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))))
n=0
for name,a,nor,c,pts in cand:
    seen=0; tot=0
    samples=[c]+[(c+p)/2 for p in pts]
    for p in samples:
        if p.z<Z0: continue
        o=p+nor*0.03
        for d in dirs:
            if d.dot(nor)<=0.05: continue
            tot+=1
            if t.ray_cast(o,d,400)[0] is None: seen+=1
    if seen:
        n+=1; zs=[p.z for p in pts]
        print('  VISIBLE collapsed-UV face %-16s area %.2f n(%.1f %.1f %.1f) at (%.2f %.2f %.2f) z %.2f..%.2f  free rays %d/%d'%(name,a,*nor,*c,min(zs),max(zs),seen,tot))
print(os.path.basename(f),'collapsed faces',len(cand),'visible',n)
os._exit(0)

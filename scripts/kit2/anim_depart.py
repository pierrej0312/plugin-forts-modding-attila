"""Control: does a fall START from the state before it?  (9 Dec 2026, m7: the second fall started with a rubble surface in front of the wall face; the
frame-by-frame control saw nothing because it compares the LAST frame with the next state, and positions only.)
Rays are shot at the wall from outside and from the city side, on a 0.5 m grid, on (a) the static state before the fall and (b) frame 0 of the fall.
A ray differs when the depth of the first hit changes by more than TOL (0.25 m) or the texture family changes (stone / walkway / break / rubble / wood).
usage: blender-python anim_depart.py -- <static before>.rigid_model_v2 <fall>.rigid_model_v2 <half length> [more static files that are also there: columns, ends]"""
import sys, os
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2, import_anim
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; avant, chute, HL = a[0], a[1], float(a[2]); TOL=0.25
OPTS={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
FAM=('stonewall','stones','walkway','floor','damage','breaks','rubble','wood','bois')
def fam(o):
    t=[s.path for s in o.rmv2.textures if s.path]; return next((x for x in FAM if t and x in t[0]), '?')
def scene(path, anim):
    bpy.ops.wm.read_factory_settings(use_empty=True); root,_=import_rmv2.import_file(bpy.context,path,OPTS)
    lod0=sorted(root.children,key=lambda c:c.rmv2.camera_distance)[0]; ms=[o for o in lod0.objects if o.type=='MESH']
    if anim:
        allm=[o for o in root.all_objects if o.type=='MESH']
        for o in list(bpy.context.selected_objects): o.select_set(False)
        for o in allm: o.select_set(True)
        bpy.context.view_layer.objects.active=allm[0]; bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[root.name]
        import_anim.import_file(bpy.context,path[:-15]+'.anim',{"global_scale":1.0}); bpy.context.scene.frame_set(0)
    dg=bpy.context.evaluated_depsgraph_get(); V=[]; F=[]; K=[]
    for o in ms:
        e=o.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; b=len(V); V+=[M@v.co for v in me.vertices]; k=fam(o)
        for p in me.polygons: F.append([b+i for i in p.vertices]); K.append(k)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F), K
def tir(sc):
    bvh,K=sc; out={}
    for side,(y0,d) in (('outside',(30.0,Vector((0,-1,0)))),('city',(-40.0,Vector((0,1,0))))):
        x=-HL+0.25
        while x<HL:
            z=0.75
            while z<17.0:
                h=bvh.ray_cast(Vector((x,y0,z)),d); out[(side,round(x,2),round(z,2))]=None if h[0] is None else (h[0].y, K[h[2]])
                z+=0.5
            x+=0.5
    return out
A=tir(scene(avant,False)); B=tir(scene(chute,True)); n=len(A); prof=[]; tex=[]; trou=[]
for k in A:
    p,q=A[k],B[k]
    if p is None and q is None: continue
    if p is None or q is None: trou.append(k); continue
    if abs(p[0]-q[0])>TOL: prof.append((k,round(q[0]-p[0],2)))
    elif p[1]!=q[1] and not ({p[1],q[1]}<={'stonewall','stones'} or {p[1],q[1]}<={'walkway','floor'} or {p[1],q[1]}<={'damage','breaks'} or {p[1],q[1]}<={'wood','bois'}): tex.append((k,p[1],q[1]))
for side in ('outside','city'):
    m=sum(1 for k in A if k[0]==side); d=[x for x in prof if x[0][0]==side]; t=[x for x in tex if x[0][0]==side]; h=[x for x in trou if x[0]==side]
    print('DEPART',os.path.basename(chute)[-44:],side,'rays',m,'| depth differs',len(d),'(%.1f %%)'%(100*len(d)/m),'largest',max((abs(x[1]) for x in d),default=0),'| texture differs',len(t),'(%.1f %%)'%(100*len(t)/m),'| hit on one side only',len(h),'(%.1f %%)'%(100*len(h)/m))
if os.environ.get('DETAIL'):
    from collections import Counter
    print('  one side only, by x:', sorted(Counter(k[1] for k in trou).items())[:30], '| missing in', Counter(('fall' if B[k] is None else 'state') for k in trou))
    print('  depth differs, by x:', sorted(Counter(k[0][1] for k in prof).items())[:40])
os._exit(0)

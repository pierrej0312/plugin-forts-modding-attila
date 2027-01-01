import sys, math
ADD='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,ADD); sys.path.insert(0,ADD+'/io_scene_rmv2')
F=sys.argv[sys.argv.index('--')+1]; sys.argv=sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
import re, statistics
bpy.ops.wm.read_factory_settings(use_empty=True)
import_rmv2.import_file(bpy.context, F, {'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0})
obs=[o for o in bpy.data.objects if o.type=='MESH']
def kind(o):
    t=[x.path for x in o.rmv2.textures if x.path]
    if o.rmv2.alpha_mode!='OPAQUE': return 'chaine',(2048,4096)
    return ('pierre',(2048,4096)) if any('stones' in x for x in t) else ('chemin',(2048,1024))
ref={}
for o in sorted(obs,key=lambda o:o.name):
    m=re.search(r'lod(\d)',o.name); L=int(m.group(1)) if m else -1; k,(W,H)=kind(o); me=o.data; me.calc_loop_triangles()
    u0=me.uv_layers[0].data; u1=me.uv_layers[1].data if len(me.uv_layers)>1 else None
    OFF=[]; an=[]; den=[]; col=0; flip=0; out1=0; z=0; area=0
    for t in me.loop_triangles:
        P=[me.vertices[i].co for i in t.vertices]; U=[Vector((u0[l].uv.x*W,u0[l].uv.y*H)) for l in t.loops]
        e1=P[1]-P[0]; e2=P[2]-P[0]; A=e1.cross(e2).length/2
        if A<1e-6: z+=1; continue
        if sum(p.z for p in P)/3 < 0.3: continue
        area+=A
        # local frame
        x=e1.normalized(); n=e1.cross(e2).normalized(); y=n.cross(x); p1=(e1.length,0.0); p2=(e2.dot(x),e2.dot(y))
        du1=U[1]-U[0]; du2=U[2]-U[0]; det=p1[0]*p2[1]
        a=du1.x/p1[0]; b=(du2.x-a*p2[0])/p2[1]; c=du1.y/p1[0]; d=(du2.y-c*p2[0])/p2[1]
        S=a*a+b*b+c*c+d*d; D=a*d-b*c; s1=math.sqrt(max(0,(S+math.sqrt(max(0,S*S-4*D*D)))/2)); s2=math.sqrt(max(0,(S-math.sqrt(max(0,S*S-4*D*D)))/2))
        if s2<1.0: col+=1; OFF.append(('aplati',round(A,2),[tuple(round(c,2) for c in p) for p in P]))
        elif s1/s2>2.0 or not (50<=math.sqrt(s1*s2)<=200): OFF.append((round(s1/s2,2),round(math.sqrt(s1*s2),1),round(A,2),[tuple(round(c,2) for c in p) for p in P]))
        else: an.append((s1/s2,A)); den.append((math.sqrt(s1*s2),A))
        if u1:
            for l in t.loops:
                q=u1[l].uv
                if q.x<-0.001 or q.x>1.001 or q.y<-0.001 or q.y>1.001: out1+=1; break
    tot=sum(a for _,a in an) or 1
    bad=sum(a for r,a in an if r>2.0)/tot*100; med=statistics.median([d for d,_ in den]) if den else 0
    offd=sum(a for d,a in den if not (50<=d<=200))/tot*100
    # open border length
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); ob=sum(e.calc_length() for e in bm.edges if len(e.link_faces)==1); bm.free()
    import hashlib; hsh=hashlib.md5(str([tuple(round(c,4) for c in v.co) for v in me.vertices]+[tuple(round(c,5) for c in d.uv) for d in u0]).encode()).hexdigest()[:8]
    if L==0:
        for x in sorted(OFF,key=lambda x:-x[-2])[:14]: print('   OFF',k,x)
    print(hsh, f'LOD{L} {k:7s} tris {len(me.loop_triangles):5d} aire {area:8.1f} | aire nulle {z} | UV aplatis {col} | etire >2 : {bad:4.1f} % de l aire | densite mediane {med:6.1f} px/m, hors 50-200 : {offd:4.1f} % | UV salissures hors 0-1 : {out1} | bord ouvert {ob:7.1f} m | uv layers {len(me.uv_layers)}')

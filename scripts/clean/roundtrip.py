# aller-retour : collection nettoyee (sommets soudes, aretes vives, coutures) -> export rigid_model_v2 -> reimport -> comparaison triangle par triangle
import bpy, bmesh, sys, os, json
import numpy as np
REPO='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,REPO); sys.path.insert(0,REPO+'/io_scene_rmv2')
import io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import export_rmv2, import_rmv2
import rmv2_format as rf
blend, rootname, out = sys.argv[sys.argv.index('--')+1:][:3]
bpy.ops.wm.open_mainfile(filepath=blend)
root=bpy.data.collections[rootname]
print('rmv2 racine ?', getattr(root.rmv2,'is_rmv2_root',None), [ (c.name, getattr(c.rmv2,'camera_distance',None)) for c in root.children])
def find_lc(lc,name):
    if lc.collection.name==name: return lc
    for c in lc.children:
        r=find_lc(c,name)
        if r: return r
bpy.context.view_layer.active_layer_collection=find_lc(bpy.context.view_layer.layer_collection,rootname)
def soup(objs):
    D={}
    for o in objs:
        me=o.data; me.calc_loop_triangles(); M=o.matrix_world
        uv0=me.uv_layers[0].data; uv1=me.uv_layers[1].data if len(me.uv_layers)>1 else None
        cn=me.corner_normals
        for t in me.loop_triangles:
            pts=[tuple(round(c,3) for c in (M@me.vertices[me.loops[l].vertex_index].co)) for l in t.loops]
            key=tuple(sorted(pts))
            D.setdefault(key,[]).append({p:(tuple(uv0[l].uv), tuple(uv1[l].uv) if uv1 else None, tuple(cn[l].vector), tuple(t.normal)) for p,l in zip(pts,t.loops)})
    return D
src=[o for o in root.all_objects if o.type=='MESH']
S=soup(src)
opts={"source":"COLLECTION","version":"7","global_scale":1.0,"apply_modifiers":True,"auto_lods":False,"write_attach_points":True}
try:
    stats,warn=export_rmv2.export_file(bpy.context,out,opts); print('export ok',stats, 'avertissements',warn[:6] if warn else warn)
except Exception as e:
    import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
m=rf.load(open(out,'rb').read())
print('fichier: version',m.version if hasattr(m,'version') else '?','lods',len(m.lods),[(md.material.model_name,len(md.mesh.positions),len(md.mesh.indices)//3 if md.mesh.indices.ndim==1 else len(md.mesh.indices), md.material.material_id) for md in m.lods[0].models])
OPTS={"import_lods":"ALL","build_materials":False,"texture_root":"","create_attach_empties":False,"global_scale":1.0}
r2,_=import_rmv2.import_file(bpy.context,out,OPTS)
R=soup([o for o in r2.all_objects if o.type=='MESH' and o.users_collection[0].name in [c.name for c in sorted(r2.children,key=lambda c:c.rmv2.camera_distance)[:1]]])
miss=[k for k in S if k not in R]; extra=[k for k in R if k not in S]
duv0=duv1=dn=0.0; bad=0; n=0
for k in S:
    if k not in R: continue
    a=S[k][0]; b=R[k][0]
    for p in a:
        n+=1
        e0=max(abs(a[p][0][i]-b[p][0][i]) for i in range(2)); e1=max(abs(a[p][1][i]-b[p][1][i]) for i in range(2)) if a[p][1] and b[p][1] else 0
        en=1-sum(a[p][2][i]*b[p][2][i] for i in range(3))
        duv0=max(duv0,e0); duv1=max(duv1,e1); dn=max(dn,en); bad+= (e0>2e-3 or e1>2e-3 or en>2e-3)
def ar(k): 
    a,b,c=[np.array(p) for p in k]; return float(np.linalg.norm(np.cross(b-a,c-a))/2)
print('aire des triangles absents',round(sum(ar(k) for k in miss),3),'| aire des triangles en trop',round(sum(ar(k) for k in extra),3),'| memes sommets',set(p for k in miss for p in k)==set(p for k in extra for p in k))
print('triangles source',sum(len(v) for v in S.values()),'| reimportes',sum(len(v) for v in R.values()),'| absents apres aller-retour',len(miss),'| en trop',len(extra))
print('coins compares',n,'| ecart max UV atlas',round(duv0,5),'| ecart max UV masque',round(duv1,5),'| ecart max normale (1-cos)',round(dn,5),'| coins hors tolerance',bad)
tot=sum(len(md.mesh.positions) for md in m.lods[0].models); print('sommets ecrits dans le fichier (LOD0)',tot,'| sommets dans Blender',sum(len(o.data.vertices) for o in src))
sys.stdout.flush(); os._exit(0)

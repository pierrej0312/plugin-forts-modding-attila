import sys, os, json, math, glob
ADD='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,ADD); sys.path.insert(0,ADD+'/io_scene_rmv2')
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv=sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict
O={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
L=os.environ.get('LOTDIR','/root/w/geo/kit2/lot_v7')
def b2g(c): return (round(-c[0],2), round(c[2],2), round(-c[1],2))
def matname(o):
    try:
        for t in o.rmv2.textures:
            p=(t.path or '')
            if p: return os.path.basename(p).replace('.dds','')
    except Exception: pass
    return '?'
def load(f, lod=0):
    """returns list of meshes: dict(name, piece, mat, V[list Vector], T[list tuple])"""
    root,_=import_rmv2.import_file(bpy.context,f,O)
    lods=sorted([c for c in root.children if hasattr(c,'rmv2')],key=lambda c:c.rmv2.camera_distance)
    if lod>=len(lods): return []
    out=[]; stem=os.path.basename(f).replace('.rigid_model_v2','')
    import re; pc=re.search(r'(piece\d+_destruct\d+(?:_anim)?)',stem).group(1)
    for o in lods[lod].objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); mw=o.matrix_world
        V=[mw@v.co for v in me.vertices]; T=[tuple(t.vertices) for t in me.loop_triangles]
        out.append(dict(name=o.name, piece=pc, mat=matname(o), V=V, T=T))
    return out
def soup(meshes):
    V=[];T=[];own=[]
    for mi,m in enumerate(meshes):
        b=len(V); V+=m['V']
        for t in m['T']: T.append((b+t[0],b+t[1],b+t[2])); own.append(mi)
    N=[]; A=[]
    for t in T:
        n=(V[t[1]]-V[t[0]]).cross(V[t[2]]-V[t[0]]); a=n.length/2; A.append(a); N.append(n/(2*a) if a>1e-12 else Vector((0,0,0)))
    return V,T,N,A,own
def statics(key, state='destruct01'):
    d=f'{L}/{key}'; return sorted(f for f in glob.glob(d+'/*.rigid_model_v2') if f.endswith(state+'.rigid_model_v2'))

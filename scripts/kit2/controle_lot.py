"""controle du lot final d'un mur : faces vues de dos, colonnes avec pied, raccord bouts / piece principale, morceaux qui flottent"""
import sys, os, json
ADD='/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0,ADD); sys.path.insert(0,ADD+'/io_scene_rmv2')
keys=sys.argv[sys.argv.index('--')+1:]; sys.argv=sys.argv[:1]
import bpy, bmesh, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O={'import_lods':'ALL','build_materials':False,'texture_root':'','create_attach_empties':False,'global_scale':1.0}
L='/root/w/geo/kit2/livraison_murs'
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root,_=import_rmv2.import_file(bpy.context,f,O); lods=sorted([c for c in root.children if hasattr(c,'rmv2')],key=lambda c:c.rmv2.camera_distance)
    objs=[o for o in lods[0].objects if o.type=='MESH']; V=[];T=[];N=[];S=[]
    for o in objs:
        b=len(V); V+=[o.matrix_world@v.co for v in o.data.vertices]; o.data.calc_loop_triangles(); st=any('stonewall' in (t.path or '') for t in o.rmv2.textures)
        for t in o.data.loop_triangles: T.append(tuple(b+i for i in t.vertices)); N.append(t.normal.copy()); S.append(st)
    tris=[]
    for l in lods:
        n=0
        for o in l.objects:
            if o.type=='MESH': o.data.calc_loop_triangles(); n+=len(o.data.loop_triangles)
        tris.append(n)
    return objs,V,T,N,S,tris
def backfaces(V,T,N):
    bv=BVHTree.FromPolygons(V,T); r={}
    for name,d in (('exterieur',Vector((0,-1,0))),('ville',Vector((0,1,0))),('dessus',Vector((0,0,-1)))):
        tot=bad=0
        for i in range(160):
            for j in range(140):
                a=-10+20*(i+0.5)/160
                o_=Vector((a,-40*d.y,0.05+20*(j+0.5)/140)) if name!='dessus' else Vector((a,-22+34*(j+0.5)/140,60))
                h=bv.ray_cast(o_,d)
                if h[0] is None: continue
                tot+=1; bad+= N[h[2]].dot(d)>0.05
        r[name]=round(100.0*bad/max(tot,1),2)
    return r
def islands(objs):
    out=[]
    for o in objs:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); seen=set()
        for f0 in bm.faces:
            if f0 in seen: continue
            isl={f0}; pile=[f0]
            while pile:
                f=pile.pop()
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in isl: isl.add(g); pile.append(g)
            seen|=isl; out.append([o.matrix_world@v.co for v in {v for f in isl for v in f.verts}])
        bm.free()
    return out
rep={}
for key in keys:
    R={}; D=f'{L}/{key}/{key}'
    for st in ('piece01_destruct02','piece01_destruct03'):
        objs,V,T,N,S,tris=load(f'{D}_{st}.rigid_model_v2'); R[st]=dict(triangles_par_lod=tris, faces_vues_de_dos_pct=backfaces(V,T,N))
        if st=='piece01_destruct02':
            # morceaux qui flottent : ilot dont le point bas est a plus de 0,4 m au-dessus de tout (rayon vers le bas depuis 5 points bas), hors sol
            bv=BVHTree.FromPolygons(V,T); fl=[]
            for pts in islands(objs):
                lo=min(p.z for p in pts)
                if lo<0.4 or len(pts)<4: continue
                low=sorted(pts,key=lambda p:p.z)[:5]; gaps=[]
                for p in low:
                    h=bv.ray_cast(p+Vector((0,0,-0.02)),Vector((0,0,-1)))
                    gaps.append(h[3] if h[0] is not None else p.z)
                cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts)
                if min(gaps)>0.4: fl.append(dict(x=round(-cx,2),y=round(lo,2),z=round(-cy,2),vide=round(min(gaps),2),taille=round(max(max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3)),2)))
            R[st]['ilots_qui_flottent']=sorted(fl,key=lambda f:-f['taille'])[:8]; R[st]['nb_ilots_qui_flottent']=len(fl)
            main=(V,T)
    # raccord bouts / piece principale : hauteur du dessus casse de part et d'autre de x = +-8
    bvm=BVHTree.FromPolygons(*main); worst=0
    for pc,sx in (('piece02',-1),('piece03',1)):
        objs,V,T,N,S,tris=load(f'{D}_{pc}_destruct02.rigid_model_v2'); bve=BVHTree.FromPolygons(V,T); w=0; at=None
        for j in range(60):
            z=0.0+9.2*(j+0.5)/60; xa=sx*7.9; xb=sx*8.1          # jeu ; Blender X=-x, Y=-z
            ha=bvm.ray_cast(Vector((-xa,-z,40)),Vector((0,0,-1))); hb=bve.ray_cast(Vector((-xb,-z,40)),Vector((0,0,-1)))
            if ha[0] is None or hb[0] is None: continue
            dlt=abs(ha[0].z-hb[0].z)
            if dlt>w: w=dlt; at=(round(z,2),round(ha[0].z,2),round(hb[0].z,2))
        R[pc+'_marche_max_m']=round(w,2); R[pc+'_ou']=at; R[pc+'_vide_dessous_m']=round(min(v.z for v in V)-10.95,3)
    suf=key.replace('jerusalem_fort_straight','')
    for side in ('left','right'):
        c=f'jerusalem_fort_bridgingcolumn{suf}_{side}'; objs,V,T,N,S,tris=load(f'{L}/colonnes/{c}/{c}_piece01_destruct01.rigid_model_v2')
        ys=[V[i].z for t,s in zip(T,S) if s for i in t]
        R['colonne_'+side]=dict(pierre_de=round(min(ys),2) if ys else None, pierre_a=round(max(ys),2) if ys else None, triangles_par_lod=tris, faces_vues_de_dos_pct=(backfaces([v+Vector((10,0,0)) for v in V],T,N) if side=='right' else backfaces([Vector((-v.x-10,-v.y,v.z)) for v in V],T,[Vector((-n.x,-n.y,n.z)) for n in N])))      # 05/12 : la colonne left est posee avec un demi-tour (fichier tech) ; sans lui, exterieur et ville etaient inverses
    rep[key]=R; print('LOT',key,json.dumps(R)[:1500])
json.dump(rep,open('/tmp/audit/controle_lot.json','w'),indent=1)
os._exit(0)

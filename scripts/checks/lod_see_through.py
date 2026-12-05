import os
exec(open('' + os.path.dirname(os.path.abspath(__file__)) + '/lod_see_through_lib.py').read())
import time
key=ARGS[0]; state=ARGS[1] if len(ARGS)>1 else 'destruct01'; lod=int(ARGS[2]) if len(ARGS)>2 else 0; step=float(ARGS[3]) if len(ARGS)>3 else 0.15
excl=ARGS[4].split(',') if len(ARGS)>4 else []
t0=time.time()
files=sorted(f for f in glob.glob(f'{L}/{key}/*.rigid_model_v2') if not f.endswith('_anim.rigid_model_v2'))
# composite = for each piece, the requested state if it exists else destruct01
pcs=defaultdict(dict)
import re
for f in files:
    m=re.search(r'(piece\d+)_(destruct\d+)',f); pcs[m.group(1)][m.group(2)]=f
sel=[]
for p,d in sorted(pcs.items()):
    if p in excl: continue
    sel.append(d.get(state) if (state in d and (p=='piece01' or state=='destruct01' or ARGS[-1]=='allstate')) else d['destruct01'])
meshes=[]
for f in sel: meshes+=load(f,lod)
V,T,N,A,own=soup(meshes)
R=dict(key=key,state=state,lod=lod,files=[os.path.basename(f) for f in sel],tris=len(T))
def pk(v,q=3): return (round(v.x,q),round(v.y,q),round(v.z,q))
# ---------- 1 topology per mesh
topo={}
for mi,m in enumerate(meshes):
    P=[pk(v) for v in m['V']]; uniq=len(set(P)); ed=defaultdict(list); deg=0; dirs=Counter()
    for ti,t in enumerate(m['T']):
        a,b,c=P[t[0]],P[t[1]],P[t[2]]
        if a==b or b==c or a==c: deg+=1; continue
        for u,w in ((a,b),(b,c),(c,a)):
            ed[(u,w) if u<w else (w,u)].append(ti); dirs[(u,w)]+=1
    op=[e for e,fs in ed.items() if len(fs)==1]; e3=[e for e,fs in ed.items() if len(fs)>2]
    flipadj=[e for e,fs in ed.items() if len(fs)==2 and (dirs[e]==2 or dirs[(e[1],e[0])]==2)]   # two faces sharing an edge with inconsistent winding
    def mid(e): return b2g(((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2,(e[0][2]+e[1][2])/2))
    topo[f"{m['piece']}|{m['mat'].replace('jerusalem_citadel_','').replace('_diffuse','')}|{mi}"]=dict(tris=len(m['T']),verts=len(m['V']),verts_per_pos=round(len(m['V'])/max(uniq,1),2),degenerate=deg,open_edges=len(op),open_len=round(sum((Vector(e[0])-Vector(e[1])).length for e in op),1),edges_3plus=len(e3),e3_examples=[mid(e) for e in e3[:400]],inconsistent_winding_edges=len(flipadj),flip_examples=[mid(e) for e in flipadj[:40]])
R['topo']=topo
# ---------- 2 duplicate faces over the whole soup
seen={}; dup_same=[]; dup_opp=[]
for ti,t in enumerate(T):
    ks=tuple(sorted(pk(V[i]) for i in t))
    if ks in seen:
        tj=seen[ks]
        (dup_same if N[ti].dot(N[tj])>0 else dup_opp).append((ti,tj))
    else: seen[ks]=ti
def cen(ti): t=T[ti]; return (V[t[0]]+V[t[1]]+V[t[2]])/3
def lab(ti): m=meshes[own[ti]]; return m['piece']+'/'+m['mat'].replace('jerusalem_citadel_','').replace('_diffuse','')
R['dup_same_facing']=dict(n=len(dup_same),ex=[(b2g(cen(a)),lab(a),lab(b),round(A[a],3)) for a,b in dup_same[:30]])
R['dup_opposite']=dict(n=len(dup_opp),ex=[(b2g(cen(a)),lab(a),lab(b),round(A[a],3)) for a,b in dup_opp[:30]])
R['zero_area_tris']=sum(1 for a in A if a<1e-8)
# ---------- 3 combined stone+walkway open edges (real holes): weld all meshes except overlays
solid=[mi for mi,m in enumerate(meshes) if any(s in m['mat'] for s in ('pierre','chemin','cassure','gravats'))]
ed=defaultdict(int)
for ti,t in enumerate(T):
    if own[ti] not in solid: continue
    a,b,c=(pk(V[i]) for i in t)
    if a==b or b==c or a==c: continue
    for u,w in ((a,b),(b,c),(c,a)): ed[(u,w) if u<w else (w,u)]+=1
op=[e for e,n in ed.items() if n==1]
cl=defaultdict(lambda:[0,0.0])
for e in op:
    g=b2g(((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2,(e[0][2]+e[1][2])/2)); k=(round(g[0]),round(g[1]),round(g[2])); cl[k][0]+=1; cl[k][1]+=(Vector(e[0])-Vector(e[1])).length
R['combined_open']=dict(n=len(op),length=round(sum((Vector(e[0])-Vector(e[1])).length for e in op),1),cells=sorted([(k,v[0],round(v[1],2)) for k,v in cl.items()]))
R['combined_e3']=sum(1 for n in ed.values() if n>2)
# ---------- 4 islands
isl=[]
for mi,m in enumerate(meshes):
    P=[pk(v) for v in m['V']]; par={}
    def find(x):
        while par.setdefault(x,x)!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for t in m['T']:
        a,b,c=P[t[0]],P[t[1]],P[t[2]]; ra=find(a)
        for o_ in (b,c):
            ro=find(o_)
            if ro!=ra: par[ro]=ra
    g=defaultdict(list)
    for t in m['T']: g[find(P[t[0]])].append(t)
    for r,ts in g.items():
        pts=[m['V'][i] for t in ts for i in t]
        mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]
        isl.append(dict(mesh=mi,lab=m['piece']+'/'+m['mat'].replace('jerusalem_citadel_','').replace('_diffuse',''),tris=len(ts),lo=b2g(mx[:2]+[mn[2]]) ,hi=b2g(mn[:2]+[mx[2]]),dims=[round(mx[i]-mn[i],3) for i in range(3)]))
R['islands']=dict(n=len(isl),per_mesh=Counter(i['lab'] for i in isl),thin=[i for i in isl if min(i['dims'])<0.3 and 'pierre' in i['lab'] and max(i['dims'])>0.01][:60],small=[i for i in isl if max(i['dims'])<0.3][:40])
# ---------- 5 coplanar same-facing (author's method) on the delivered soup
bvh=BVHTree.FromPolygons(V,T); zf=Counter(); ex={}
for i,t in enumerate(T):
    if A[i]<0.02: continue
    c=cen(i); n=N[i]
    for sgn in (1,-1):
        r=bvh.ray_cast(c+n*0.00401*sgn,-n*sgn,0.0075)
        if r[0] is not None and r[2]!=i and N[r[2]].dot(n)>0.999:
            k=(lab(i),lab(r[2])) ; zf[k]+=1; ex.setdefault(k,[]).append((b2g(c),round((r[0]-c).dot(n)*1000,2),round(A[i],2)))
R['coplanar_same_facing']={' / '.join(k):dict(n=v,ex=ex[k][:40]) for k,v in zf.items()}
# opposite-facing coincident faces between different meshes within 2 cm (parallel, z-fight if both visible is impossible, but overlay-vs-stone gap check)
# ---------- 6 thin blades: stone triangles whose solid thickness behind them is < 6 cm
thin=[]
for i,t in enumerate(T):
    m=meshes[own[i]]
    if 'pierre' not in m['mat'] or A[i]<0.05: continue
    c=cen(i); n=N[i]; r=bvh.ray_cast(c-n*0.002,-n,0.3)
    if r[0] is not None and r[2]!=i and N[r[2]].dot(n)<-0.5 and r[3]<0.06: thin.append((b2g(c),round(r[3]*1000,1),round(A[i],2),lab(i),[round(x,2) for x in (-n.x,n.z,-n.y)]))
R['thin_lt_6cm']=dict(n=len(thin),ex=sorted(thin,key=lambda x:-x[2])[:60])
# ---------- 7 views: backfaces + see-through
xs=[v.x for v in V]; ys=[v.y for v in V]; zs=[v.z for v in V]
bb=(min(xs),max(xs),min(ys),max(ys),max(0,min(zs)),max(zs))
# blockers: ground plane and neighbour walls at both ends (wall section z 0..3 game => Blender y -3..0.14, height 0..16.83)
BV=list(V); BT=list(T); G=10000
def quad(p):
    b=len(BV); BV.extend(Vector(q) for q in p); BT.append((b,b+1,b+2)); BT.append((b,b+2,b+3))
quad([(-G,-G,0),(G,-G,0),(G,G,0),(-G,G,0)])
for xe in (bb[0],bb[1]):
    quad([(xe,-3.0,0),(xe,0.14,0),(xe,0.14,16.83),(xe,-3.0,16.83)])
nT=len(T); bv2=BVHTree.FromPolygons(BV,BT)
dirs=[('top',Vector((0,0,-1)))]
for el in (8,30,55):
    for az in range(0,360,45):
        e=math.radians(el); a=math.radians(az); dirs.append((f'az{az}_el{el}',Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),-math.sin(e)))))
# az0 = ray travelling toward Blender -Y = toward game +z : viewer stands OUTSIDE (exterior, game z<0); az180 = viewer in the city
ctr=Vector(((bb[0]+bb[1])/2,(bb[2]+bb[3])/2,(bb[4]+bb[5])/2)); rad=math.sqrt((bb[1]-bb[0])**2+(bb[3]-bb[2])**2+(bb[5]-bb[4])**2)/2+0.5
bf=[]; holes=[]; nray=0
for name,d in dirs:
    up=Vector((0,0,1)) if abs(d.z)<0.99 else Vector((0,1,0)); u=d.cross(up).normalized(); w=u.cross(d).normalized()
    n_=int(2*rad/step)+1; img=[[0]*n_ for _ in range(n_)]; org=ctr-d*(rad+5)
    for i in range(n_):
        pu=u*(-rad+i*step)
        for j in range(n_):
            o_=org+pu+w*(-rad+j*step); h=bv2.ray_cast(o_,d); nray+=1
            if h[0] is None or h[2]<nT+2 and h[2]>=nT: continue       # sky or ground
            img[i][j]=1
            if h[2]>=nT: continue                       # neighbour wall: opaque, not judged
            if N[h[2]].dot(d)>0.02: bf.append((name,h[0].copy(),h[2]))
    # enclosed non-model regions = see-through
    seen=[[False]*n_ for _ in range(n_)]; st=[]
    for i in range(n_):
        for j in (0,n_-1):
            st.append((i,j)); st.append((j,i))
    while st:
        i,j=st.pop()
        if i<0 or j<0 or i>=n_ or j>=n_ or seen[i][j] or img[i][j]: continue
        seen[i][j]=True; st+=[(i+1,j),(i-1,j),(i,j+1),(i,j-1)]
    for i in range(n_):
        for j in range(n_):
            if img[i][j] or seen[i][j]: continue
            comp=[]; st=[(i,j)]
            while st:
                a,b=st.pop()
                if a<0 or b<0 or a>=n_ or b>=n_ or seen[a][b] or img[a][b]: continue
                seen[a][b]=True; comp.append((a,b)); st+=[(a+1,b),(a-1,b),(a,b+1),(a,b-1)]
            # where does the ray through the middle of the component end?
            a,b=comp[len(comp)//2]; o_=org+u*(-rad+a*step)+w*(-rad+b*step); h=bv2.ray_cast(o_,d)
            end='sky' if h[0] is None else ('ground' if h[2]<nT+2 else 'neighbour'); pos=b2g(h[0]) if h[0] is not None else None
            # entry point: nearest model point along neighbouring rays
            holes.append(dict(view=name,pixels=len(comp),area_m2=round(len(comp)*step*step,2),ends_on=end,at=pos,ray_origin=b2g(o_),ray_dir=[round(x,2) for x in (-d.x,d.z,-d.y)]))
R['rays']=nray
cl=defaultdict(lambda:dict(n=0,views=Counter(),labs=Counter(),lo=[9e9]*3,hi=[-9e9]*3,nrm=Counter()))
for name,p,ti in bf:
    g=b2g(p); k=(round(g[0]/2)*2,round(g[1]/2)*2,round(g[2]/2)*2); c=cl[k]; c['n']+=1; c['views'][name]+=1; c['labs'][lab(ti)]+=1
    n=N[ti]; c['nrm'][(round(-n.x,1),round(n.z,1),round(-n.y,1))]+=1
    for q in range(3): c['lo'][q]=min(c['lo'][q],g[q]); c['hi'][q]=max(c['hi'][q],g[q])
R['backface']=dict(n=len(bf),pct=round(100.0*len(bf)/max(nray,1),4),clusters=[dict(cell=k,n=c['n'],lo=c['lo'],hi=c['hi'],views=c['views'].most_common(4),labs=c['labs'].most_common(3),normals=c['nrm'].most_common(3)) for k,c in sorted(cl.items(),key=lambda kv:-kv[1]['n'])[:60]])
R['see_through']=sorted(holes,key=lambda h:-h['pixels'])[:80]; R['see_through_n']=len(holes)
R['seconds']=round(time.time()-t0,1)
out=os.path.join(os.environ.get('OUTDIR', '.'), f'ana_{key}_{state}_lod{lod}.json')
json.dump(R,open(out,'w'),default=lambda o: dict(o) if isinstance(o,Counter) else str(o))
print('ANA done',out,R['seconds'],'s rays',nray,'bf',len(bf),'holes',len(holes))
os._exit(0)

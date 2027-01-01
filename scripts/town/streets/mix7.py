import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from skimage.draw import polygon as skpoly
from skimage.measure import find_contours
from shapely.geometry import LineString, Polygon, Point, box
from shapely import affinity
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
rng=np.random.default_rng(29)
H=np.load(S+'H_jer_513.npy'); blocs=pickle.load(open('blocs.pkl','rb')); second,_,_=pickle.load(open('fin.pkl','rb'))
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def rast(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
exec(open('axes2.py').read().split("# real lanes of the plan")[0].split("rng=np.random.default_rng(1212)")[1].replace("blocs=pickle.load(open('blocs.pkl','rb')); segs=pickle.load(open('segs.pkl','rb'))",""))
yy,xx=np.mgrid[0:1280,0:1280]; X2=xx*2-256.0; Y2=yy*2-256.0
gen=np.zeros(clean.shape,bool); rast(Polygon([(395,1060),(395,1335),(560,1395),(700,1445),(790,1520),(832,1520),(832,1060)]),gen)
li,_n=ndi.label(gen&~Rm); r_,c_=cell(np.array([[650.,1250.]])); Q=li==li[r_[0],c_[0]]; print('interieur des remparts retrouve par remplissage: %.1f ha'%(Q.sum()*4/1e4))
SEPn=np.array([(452,1262),(494,1281),(560,1290),(600,1293),(640,1305),(665,1313),(840,1336.5)],float)
_yc=np.interp(X2,SEPn[:,0],SEPn[:,1]); clean0=clean.copy()
old=clean&(X2>=520)&(X2<653)&(Y2>_yc-40)&(Y2<_yc-9)          # old painted rue du Sepulcre, south of the moved street: given back to the blocks
new=(abs(Y2-_yc)<=9)&(X2>=452)&(X2<=840)
new|=(abs(X2-661)<=8)&(Y2>=1150)&(Y2<=1316)
clean=(clean&~old)|new; print('ancienne rue peinte rendue aux ilots: %d m2'%(old.sum()*4))
free=ndi.binary_opening(Q&~Bm&~clean,iterations=2)
free&=(Y2<np.interp(X2,SEPn[:,0],SEPn[:,1])-10)&~((X2>653)&(Y2>1150))
# ---- 1 m working grid on the south window
x0,x1,y0,y1=440,670,1120,1310; W=x1-x0; Hh=y1-y0; gy,gx=np.mgrid[0:Hh,0:W]; GX=gx+x0+0.5; GY=gy+y0+0.5
def up(m): r,c=cell(np.c_[GX.ravel(),GY.ravel()]); return m[r,c].reshape(Hh,W)
FREE=up(free); FREE=ndi.binary_opening(FREE,iterations=1); Z=map_coordinates(H,[GY/4,GX/4],order=1,mode='nearest'); Zs=gaussian_filter(Z,20)
zy,zx=np.gradient(Z,1.0); SL=np.hypot(zx,zy)*100
def hz(p): p=np.atleast_2d(p); return map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
def R(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly(y-y0,x-x0,m.shape); m[rr,cc]=True
def smooth(q,step=2.0,s=2):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if d[-1]<step*2: return q
    t=np.arange(0,d[-1]+.01,step); q=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]
    return np.c_[gaussian_filter1d(q[:,0],s,mode='nearest'),gaussian_filter1d(q[:,1],s,mode='nearest')] if len(q)>6 else q
lab,nl=ndi.label(FREE); cut=np.zeros_like(FREE); streets=[]      # (kind,width,polyline)
_sg=pickle.load(open('segs.pkl','rb')); _g=warp(np.asarray(_sg[192][0],float)); _g=_g[_g[:,0]<=655][::4]
second=[np.vstack([[(596,1221)],_g,[(661,1239)]]) if abs(np.array(l)[0][0]-528)<2 else l for l in second]      # 7 m axis moved onto the real lane
for l in second: streets.append(('axe',7.0,smooth(l)))
_h=warp(np.asarray(_sg[238][0],float)); _h=_h[_h[:,1]>=1121][::4]; streets.append(('reel',4.0,smooth(np.vstack([_h,[(630,1173)]]))))      # real north-south lane
# the lane of the real plan in the flat block, extended to both painted streets
streets.append(('reel',4.0,np.array([(606,1180),(630,1173),(659,1165),(672,1161)],float)))
for k_,w_,q in streets: R(LineString(q).buffer(w_/2,cap_style=2),cut)
# ---- through lanes: one per ~38 m of block width, on the general contour (or along the block if flat)
for b in range(1,nl+1):
    m=lab==b; area=m.sum()
    if area<1200: continue
    ys,xs=np.where(m); P=np.c_[GX[ys,xs],GY[ys,xs]]; c0=P.mean(0); flat=np.median(SL[ys,xs])<5
    g=np.array([np.gradient(Zs,axis=1)[ys,xs].mean(),np.gradient(Zs,axis=0)[ys,xs].mean()])
    if not flat: n=g/np.hypot(*g); field=Zs
    else: w,v=np.linalg.eigh(np.cov((P-c0).T)); n=v[:,0]; field=(GX-c0[0])*n[0]+(GY-c0[1])*n[1]
    pn=(P-c0)@n; Wd=np.percentile(pn,98)-np.percentile(pn,2); k=max(0,int(round(Wd/38.0))-1); md=ndi.binary_dilation(m,iterations=3)
    for i in range(k):
        lv=np.quantile(field[ys,xs],(i+1)/(k+1))
        for c in find_contours(np.where(md,field,np.nan),lv):
            q=np.c_[c[:,1]+x0+0.5,c[:,0]+y0+0.5]
            if np.hypot(*np.diff(q,axis=0).T).sum()<25: continue
            q=smooth(q[::2]); L_=LineString(q); 
            if any(L_.hausdorff_distance(LineString(s[2]))<14 or LineString(s[2]).buffer(9).contains(L_) for s in streets): continue
            if np.mean([min(Point(p).distance(LineString(s[2])) for s in streets)<10 for p in q[::4]])>0.5: continue
            streets.append(('ruelle',4.0,q)); R(L_.buffer(2,cap_style=2),cut)
    print('ilot (%.0f ; %.0f) %5d m2 %s largeur %.0f m -> %d ruelle(s) de niveau'%(c0[0],c0[1],area,'plat' if flat else 'en pente',Wd,k))
# ---- dead ends with a small court, where the ground is still too far from any street
DEPTH=10.6; courts=[]
for it in range(14):
    d=ndi.distance_transform_edt(FREE&~cut); 
    if d.max()<=DEPTH+2.5: break
    r,c=np.unravel_index(np.argmax(d),d.shape); tgt=np.array([c+x0+0.5,r+y0+0.5])
    dc,(ir,ic)=ndi.distance_transform_edt(~cut,return_indices=True); dn,(jr,jc)=ndi.distance_transform_edt(FREE,return_indices=True)
    a=np.array([ic[r,c]+x0+0.5,ir[r,c]+y0+0.5]); bnd=np.array([jc[r,c]+x0+0.5,jr[r,c]+y0+0.5])     # nearest lane, nearest painted street
    src=a if (cut.any() and np.hypot(*(a-tgt))<=np.hypot(*(bnd-tgt))+6) else bnd
    q=np.array([src,tgt]); streets.append(('impasse',3.0,q)); R(LineString(q).buffer(1.5,cap_style=2),cut); ct=box(tgt[0]-3,tgt[1]-3,tgt[0]+3,tgt[1]+3); R(ct,cut); courts.append(tgt)
dfin=ndi.distance_transform_edt(FREE&~cut); print('impasses: %d ; sol libre a plus de 10,6 m d une rue ou cour: %.0f %%'%(len(courts),100*(dfin>DEPTH).sum()/FREE.sum()))
# ---- your future modules (sizes of your concept boards), fronting streets
MODS=[('maison d angle 8 x 7,5',8,7.5,3),('maison toit plat 8 x 7',8,7,3),('maison atelier 8 x 10',8,10,2),('marchand 10,8 x 8,4',10.8,8.4,1.2),('marchand 14,6 x 9,5',14.6,9.5,0.6),('marchand 15,4 x 13,4',15.4,13.4,0.3)]
pw=np.array([m[3] for m in MODS]); pw=pw/pw.sum(); occ=np.zeros_like(FREE); placed=[]
def try_place(c,ang,w,d):
    g=affinity.rotate(box(c[0]-w/2,c[1]-d/2,c[0]+w/2,c[1]+d/2),ang,origin=tuple(c),use_radians=True); m=np.zeros_like(FREE); R(g,m); n=m.sum()
    if n<w*d*0.8: return None
    if (m&FREE&~cut).sum()<0.93*n or (m&occ).sum()>0.06*n: return None
    if np.ptp(Z[m])>11.0: return None            # houses on slopes, on a stone plateau: at most one retaining-wall height (5.5 m) under a module
    occ[m]=True; return g
def along(q,side,off,big_ok=True):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s=0.0
    while s<d[-1]-5:
        i=rng.choice(len(MODS),p=pw); order=[i]+[j for j in (1,0) if j!=i]; ok=False
        for j in order:
            nm,w,dp,_=MODS[j]
            if s+w>d[-1]+1: continue
            pm=np.array([np.interp(s+w/2,d,q[:,0]),np.interp(s+w/2,d,q[:,1])]); p1=np.array([np.interp(s,d,q[:,0]),np.interp(s,d,q[:,1])]); p2=np.array([np.interp(min(s+w,d[-1]),d,q[:,0]),np.interp(min(s+w,d[-1]),d,q[:,1])])
            t=p2-p1; t/=max(np.hypot(*t),1e-6); nrm=np.array([-t[1],t[0]])*side; g=try_place(pm+nrm*(off+dp/2),np.arctan2(t[1],t[0]),w,dp)
            if g is not None: placed.append((j,g,pm+nrm*(off+dp/2))); s+=w; ok=True; break
        if not ok: s+=2.0
for k_,w_,q in streets:                                              # 0) first, both sides of every stair run (lanes in steps between houses)
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if d[-1]<6: continue
    t=np.arange(0,d[-1]+0.01,1.0); P_=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; s_=np.abs(np.gradient(gaussian_filter1d(hz(P_),1.5),1.0))*100>8
    i=0
    while i<len(t):
        if not s_[i]: i+=1; continue
        j=i
        while j<len(t) and s_[j]: j+=1
        if j-i>=3:
            a_,b_=max(0,i-4),min(len(t)-1,j+4)
            if b_-a_>=9:
                for side in (1,-1): along(P_[a_:b_+1],side,w_/2+0.2)
        i=j
print('modules poses d abord le long des escaliers: %d'%len(placed))
for b in range(1,nl+1):                                             # 1) fronts on your wide painted streets
    m=lab==b
    if m.sum()<1200: continue
    for c in find_contours(np.pad(m,1).astype(float),0.5):
        q=smooth(np.c_[c[:,1]-1+x0+0.5,c[:,0]-1+y0+0.5][::2],2.0,3); mid=q[len(q)//2]; t=q[min(len(q)//2+2,len(q)-1)]-q[len(q)//2-2]; nn=np.array([-t[1],t[0]]); nn/=max(np.hypot(*nn),1e-6); p=mid+nn*4
        inside=0<=int(p[1]-y0)<Hh and 0<=int(p[0]-x0)<W and m[int(p[1]-y0),int(p[0]-x0)]; along(q,1 if inside else -1,0.3)
for kind in ('axe','reel','ruelle','impasse'):                      # 2) then both sides of each lane
    for k_,w_,q in streets:
        if k_==kind:
            for side in (1,-1): along(q,side,w_/2+0.2)
n1=len(placed); tried=np.zeros_like(FREE)
def emptiest(): return ndi.distance_transform_edt(FREE&~cut&~occ&~tried)
r0=emptiest().max()
for it in range(400):                                               # 3) back rows: fill the deep pockets, keep the small ones as courts
    d=emptiest(); 
    if d.max()<=5.0: break
    r,c=np.unravel_index(np.argmax(d),d.shape); p=np.array([c+x0+0.5,r+y0+0.5])
    if placed: k=int(np.argmin([np.hypot(*(q[2]-p)) for q in placed])); g0=placed[k][1]; e=np.array(g0.exterior.coords); ang=np.arctan2(e[1,1]-e[0,1],e[1,0]-e[0,0])
    else: ang=0.0
    ok=False
    for j in (int(rng.choice(len(MODS),p=pw)),1,0):
        for a in (ang,ang+np.pi/2):
            g=try_place(p,a,MODS[j][1],MODS[j][2])
            if g is not None: placed.append((j,g,p)); ok=True; break
        if ok: break
    if not ok: tried[max(r-2,0):r+3,max(c-2,0):c+3]=True
print('modules en facade: %d ; modules de second rang ajoutes: %d ; plus grand vide: rayon %.0f m avant, %.0f m apres'%(n1,len(placed)-n1,r0,ndi.distance_transform_edt(FREE&~cut&~occ).max()))
cnt=np.bincount([p[0] for p in placed],minlength=len(MODS)); print('modules poses: %d'%len(placed)); [print('   %-24s %d'%(MODS[i][0],cnt[i])) for i in range(len(MODS))]
build=FREE&~cut; print('terrain a batir %.2f ha ; couvert par les modules %.0f %% (tes paquets batis: 64 %%) ; %.0f modules par hectare (toi: 75)'%(build.sum()/1e4,100*(occ&build).sum()/build.sum(),len(placed)/(build.sum()/1e4)))
# leftover pockets = courts and yards
left=build&~occ; lf,nlf=ndi.label(ndi.binary_opening(left,iterations=2)); sz=np.bincount(lf.ravel())[1:]; sz=sz[sz>=16]; print('vides restants de 16 m2 et plus: %d ; surface mediane %.0f m2 (tes cours: 36 m2) ; quartiles %.0f / %.0f'%(len(sz),np.median(sz),*np.percentile(sz,[25,75])))
# platforms: modules whose ground varies by more than 1 m need a stone plateau; retaining walls where levels step
need=0; hts=[]
for j,g,c in placed:
    m=np.zeros_like(FREE); R(g,m); z=Z[m]; hts.append(np.median(z)); need+= (z.max()-z.min())>1.0
print('modules sur un sol qui varie de plus de 1 m (plateau de pierre necessaire dessous): %d sur %d'%(need,len(placed)))
steep=(SL>30)&build; print('talus laisses libres (murs et terrasses plantees): %.0f m2, soit %.0f %% du terrain a batir ; modules encore a cheval sur un talus: %d'%((steep&~occ).sum(),100*(steep&~occ).sum()/build.sum(),sum(1 for j,g,c in placed if (lambda mm:(mm&(SL>30)).sum()>0.15*mm.sum())( (lambda g_: (lambda a:(R(g_,a),a)[1])(np.zeros_like(FREE)))(g) )))); wl=steep.sum()/6.0; print('talus a plus de 30 %% dans le terrain a batir: %.0f m2 -> environ %.0f m de mur de soutenement, soit %d pieces de 10 m (hauteur 5,5 m)'%(steep.sum(),wl,round(wl/10)))
tot={}
for k_,w_,q in streets:
    L_=np.hypot(*np.diff(q,axis=0).T).sum(); t=np.arange(0,L_+.01,2.0); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; qq=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; z=hz(qq); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>3 else np.zeros(len(z)); a=tot.setdefault(k_,[0,0,0,0]); a[0]+=1; a[1]+=L_; a[2]+=(gr>8).sum()*2; a[3]+=np.abs(np.diff(z))[(gr>8)[1:]].sum()
for k_,a in tot.items(): print('%-8s %2d, %4.0f m, dont %3.0f m en escalier (denivele %.0f m)'%(k_,a[0],a[1],a[2],a[3]))
Ls=sum(a[1] for a in tot.values()); print('densite de rues nouvelles: %.0f m par hectare de terrain libre (plan reel: 240 ; proposition fine: 697)'%(Ls/(FREE.sum()/1e4)))
# ---- your road arches (crusader_jerusalem_road_arcade-tiny, 5.1 m span) over lanes lined with houses on both sides
_U=unary_union([g for j,g,c in placed]); arches=[]; lined=0.0; stair_l=0.0; stair_lined=0.0
for k_,w_,q in streets:
    if w_>5:
        _q=np.array(q,float); _d=np.r_[0,np.cumsum(np.hypot(*np.diff(_q,axis=0).T))]; _t=np.arange(0,_d[-1],1.0); _P=np.c_[np.interp(_t,_d,_q[:,0]),np.interp(_t,_d,_q[:,1])]; _T=np.gradient(_P,axis=0); _T/=np.hypot(*_T.T)[:,None]+1e-9; _N=np.c_[-_T[:,1],_T[:,0]]; _b=np.array([all(_U.intersects(LineString([p+sg*n*(w_/2),p+sg*n*(w_/2+3.0)])) for sg in (1,-1)) for p,n in zip(_P,_N)]); _s=np.abs(np.gradient(gaussian_filter1d(hz(_P),1.5),1.0))*100>8; print('axe de 7 m: %d m, dont %d m en escalier ; escalier entre deux rangs de maisons: %d m'%(len(_t),_s.sum(),(_s&_b).sum())); continue
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if d[-1]<6: continue
    t=np.arange(0,d[-1],1.0); P_=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; T_=np.gradient(P_,axis=0); T_/=np.hypot(*T_.T)[:,None]+1e-9; N_=np.c_[-T_[:,1],T_[:,0]]
    both=np.array([all(_U.intersects(LineString([p+sg*n*(w_/2),p+sg*n*(w_/2+3.0)])) for sg in (1,-1)) for p,n in zip(P_,N_)])
    z_=hz(P_); st_=np.abs(np.gradient(gaussian_filter1d(z_,1.5),1.0))*100>8; lined+=both.sum(); stair_l+=st_.sum(); stair_lined+=(st_&both).sum()
    i=0
    while i<len(t):
        if not both[i]: i+=1; continue
        j=i
        while j<len(t) and both[j]: j+=1
        if j-i>=6:
            n_=min(5,max(1,int(round((j-i)/9.6)))); 
            for u in (np.linspace(i+1,j-2,n_) if n_>1 else [(i+j-1)/2]):
                u=int(round(u)); arches.append((P_[u][0],P_[u][1],float(np.degrees(np.arctan2(N_[u][1],N_[u][0]))),float(z_[u]),k_))
        i=j
Lsm=sum(np.hypot(*np.diff(np.array(q),axis=0).T).sum() for k_,w_,q in streets if w_<=5)
print('ruelles et impasses: %.0f m, dont %.0f m bordees de maisons des deux cotes (%.0f %%) ; troncons en escalier %.0f m, dont %.0f m entre deux rangs de maisons'%(Lsm,lined,100*lined/Lsm,stair_l,stair_lined))
print('arches de rue posees: %d (ton arche de 5,1 m ; tous les 9,6 m environ, 5 au plus par serie)'%len(arches))
_dz=np.array([np.ptp(Z[(lambda a:(R(g,a),a)[1])(np.zeros_like(FREE))]) for j,g,c in placed]); print('denivele sous les modules: moins de 1 m %d ; 1 a 3 m %d ; 3 a 5,5 m %d ; 5,5 a 11 m (gradins, deux hauteurs de mur) %d ; max %.1f m'%((_dz<1).sum(),((_dz>=1)&(_dz<3)).sum(),((_dz>=3)&(_dz<5.5)).sum(),(_dz>=5.5).sum(),_dz.max())); pickle.dump(_dz,open('dz7.pkl','wb'))
pickle.dump((streets,courts,[(j,list(g.exterior.coords)) for j,g,c in placed]),open('mix7.pkl','wb')); pickle.dump(arches,open('arches7.pkl','wb'))
# ---- drawing
fig,ax=plt.subplots(figsize=(18,12.8),dpi=130); xs_=np.arange(513)*4.0
im=ax.imshow(H,extent=(-2,2050,-2,2050),origin='lower',cmap='terrain',vmin=165,vmax=265,alpha=0.55,zorder=0)
ax.contour(xs_,xs_,H,levels=np.arange(170,266,2),colors='#666',linewidths=0.3,zorder=1); c10=ax.contour(xs_,xs_,H,levels=np.arange(170,266,10),colors='k',linewidths=0.9,zorder=1); ax.clabel(c10,fmt='%d m',fontsize=8)
ax.imshow(np.ma.masked_where(~clean,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=1.6,alpha=0.5,zorder=2)
ax.imshow(np.ma.masked_where(~steep,np.ones(steep.shape)),extent=(x0,x1,y0,y1),origin='lower',cmap='copper',vmin=0,vmax=2.2,alpha=0.85,zorder=3)
from shapely.geometry import LineString as _LS
for g_ in (_LS(SEPn).buffer(9,cap_style=2,join_style=1),_LS([(661,1150),(661,1224),(660,1316)]).buffer(7,cap_style=2,join_style=1)):
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#7fa6dd',ec='#0b3d91',lw=1.0,alpha=0.8,zorder=2.5))
COL={'rocher':('#e6e0d4','none',3),'objet':('#b5ab9a','none',3),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    fc,ec,z=COL[c]
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
SC={'axe':'#1f6fd0','reel':'#0aa39a','ruelle':'#d11a1a','impasse':'#8e24aa'}
for k_,w_,q in streets:
    L_=np.hypot(*np.diff(q,axis=0).T).sum(); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.arange(0,L_+.01,2.0); qq=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; z=hz(qq); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>3 else np.zeros(len(z)); st=ndi.binary_closing(gr>8,iterations=2) if len(z)>5 else gr>8; i=0
    while i<len(qq):
        j=i
        while j<len(qq) and st[j]==st[i]: j+=1
        seg=qq[max(i-1,0):j]
        if len(seg)>1:
            for p in polys(LineString(seg).buffer(w_/2,cap_style=2)):
                v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc='#f6f6f6' if st[i] else SC[k_],ec='#111' if st[i] else 'none',lw=0.6,hatch='|||||' if st[i] else None,zorder=8))
        i=j
for c in courts: ax.add_patch(plt.Rectangle((c[0]-3,c[1]-3),6,6,fc='#fff3a6',ec='#8a6d00',lw=1.0,zorder=9))
MC=['#d98b6a','#e2a37f','#c4694a','#b0563f','#93432f','#6f2f20']
for j,g,c in placed:
    v2=list(g.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=MC[j],ec='#3a1a10',lw=0.5,zorder=7))
h=[Patch(fc='#9a9a9a',label='tes rues larges peintes'),Patch(fc='#7fa6dd',ec='#0b3d91',label='rues larges déplacées'),Patch(fc=SC['axe'],label='axes secondaires, 7 m'),Patch(fc=SC['reel'],label='ruelle du plan réel, 4 m'),Patch(fc=SC['ruelle'],label='ruelles de niveau, 4 m'),Patch(fc=SC['impasse'],label='impasses, 3 m'),Patch(fc='#fff3a6',ec='#8a6d00',label='cour de fond d\'impasse, 6 × 6 m'),Patch(fc='#f6f6f6',ec='k',hatch='|||||',label='tronçon en escalier'),Patch(fc='#7a4a1e',label='talus à plus de 30 % : plateaux de pierre et murs de soutènement')]+[Patch(fc=MC[i],ec='#3a1a10',label='module '+MODS[i][0]+' m') for i in range(len(MODS))]
for ax_,ay_,aa_,az_,ak_ in arches:
    dx_,dy_=np.cos(np.radians(aa_))*2.55,np.sin(np.radians(aa_))*2.55; ax.plot([ax_-dx_,ax_+dx_],[ay_-dy_,ay_+dy_],color='k',lw=3.2,solid_capstyle='butt',zorder=30); ax.plot([ax_-dx_,ax_+dx_],[ay_-dy_,ay_+dy_],color='#ffe066',lw=1.4,solid_capstyle='butt',zorder=31)
h.append(ml.Line2D([],[],color='k',lw=3.2,label='arche de rue (ton modèle de 5,1 m) entre deux maisons'))
ax.legend(handles=h,loc='upper center',bbox_to_anchor=(0.5,-0.06),fontsize=8.8,framealpha=0.96,ncol=4)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.set_xticks(range(x0,x1+1,20)); ax.set_yticks(range(y0,y1+1,20)); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Îlots jouables du sud sur les rues définitives : maisons posées en premier le long des escaliers, gradins sur le grand talus, arches de rue. Esquisse, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_sud_esquisse_mixte.png',bbox_inches='tight')

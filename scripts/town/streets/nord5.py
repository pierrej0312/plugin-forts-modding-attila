import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from skimage.draw import polygon as skpoly
from skimage.measure import find_contours
from skimage.morphology import skeletonize
from shapely.geometry import LineString, Polygon, Point, box
from shapely import affinity
from shapely.ops import unary_union
import networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
rng=np.random.default_rng(1229)
H=np.load(S+'H_jer_513.npy'); blocs=pickle.load(open('blocs.pkl','rb')); segs=pickle.load(open('segs.pkl','rb')); gaps=pickle.load(open('gaps.pkl','rb')); rk_cut=[Polygon(c) for c in pickle.load(open('rk_cut.pkl','rb'))]
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def rast2(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
wallg=unary_union([g for k,c,g in blocs if c=='rempart']); Wm=np.zeros(clean.shape,bool); rast2(wallg,Wm); Rm=np.zeros(clean.shape,bool); rast2(wallg.buffer(10),Rm)
keepg=unary_union([g for k,c,g in blocs if c in('maison','marche','monument','mur') or (c=='rocher' and not any(g.equals(r) or g.intersection(r).area>0.9*g.area for r in rk_cut))]).buffer(4.0); Bm=np.zeros(clean.shape,bool); rast2(keepg,Bm)
gen=np.zeros(clean.shape,bool); rast2(Polygon([(395,1060),(395,1335),(560,1395),(700,1445),(790,1520),(832,1520),(832,1060)]),gen)
li,_=ndi.label(gen&~Rm); r_,c_=cell(np.array([[650.,1250.]])); inside=ndi.binary_dilation(li==li[r_[0],c_[0]],iterations=6)&~Wm
yy,xx=np.mgrid[0:1280,0:1280]; X2=xx*2-256.0; Y2=yy*2-256.0
# decor zone: north of the Sepulchre street (its north edge), west of the gate axis which stays playable
SEP=np.array([(452,1262),(494,1281),(560,1290),(600,1293),(640,1305),(665,1313),(840,1336.5)],float)
sepL=LineString(SEP).buffer(9,cap_style=2,join_style=1); patL=LineString([(661,1150),(661,1224),(660,1316)]).buffer(7,cap_style=2,join_style=1)
south=np.interp(X2,SEP[:,0],SEP[:,1])
stair=box(417,1270,451,1290); access=box(449,1262,474,1296); ACC=np.zeros(clean.shape,bool); rast2(access,ACC)
# east limit = the real west edge of your painted gate axis, row by row (not a straight line)
from scipy.ndimage import median_filter
xw=np.full(1280,812.0)
for r in range(1280):
    y=r*2-256.0
    if not (1300<=y<=1530): continue
    xc=np.interp(y,[1300,1320,1360,1400,1440,1475,1510],[856,852,846,836,830,828,822]); c0=int((xc+256)/2); row=clean[r]; cc=c0
    if not row[cc]:
        near=[c for c in range(c0-6,c0+7) if row[c]]
        if not near: continue
        cc=min(near,key=lambda c:abs(c-c0))
    c=cc
    while c>0 and row[c-1] and (c0-(c-1))*2<=20: c-=1
    xw[r]=c*2-256.0
xw=median_filter(xw,size=9); XW=np.repeat(xw[:,None],1280,axis=1)
print('bord ouest de l axe de la porte, Y 1320/1360/1400/1440/1480 ->',[round(float(xw[int((y+256)/2)])) for y in (1320,1360,1400,1440,1480)])
zone=inside&(Y2>south+10)&(X2<XW-1)&~Bm&~ACC
zone=ndi.binary_opening(zone,iterations=1); lz,_=ndi.label(zone); zone=lz==np.argmax(np.bincount(lz.ravel())[1:])+1
print('zone de decor a batir: %.2f ha, dont %.2f ha aujourd hui peints en rue large'%(zone.sum()*4/1e4,(zone&clean).sum()*4/1e4))
# ---- 1 m grid
x0,x1,y0,y1=395,850,1240,1530; W=x1-x0; Hh=y1-y0; gy,gx=np.mgrid[0:Hh,0:W]; GX=gx+x0+0.5; GY=gy+y0+0.5
def up(m): r,c=cell(np.c_[GX.ravel(),GY.ravel()]); return m[r,c].reshape(Hh,W)
FREE=up(zone); Z=map_coordinates(H,[GY/4,GX/4],order=1,mode='nearest'); zy,zx=np.gradient(Z,1.0); SL=np.hypot(zx,zy)*100
def hz(p): p=np.atleast_2d(p); return map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
def R(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly(y-y0,x-x0,m.shape); m[rr,cc]=True
def smooth(q,step=2.0,s=2):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if d[-1]<step*3: return q
    t=np.arange(0,d[-1]+.01,step); q=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]
    return np.c_[gaussian_filter1d(q[:,0],s,mode='nearest'),gaussian_filter1d(q[:,1],s,mode='nearest')] if len(q)>6 else q
streets=[]; cut=np.zeros_like(FREE); WALL=up(Wm); nearwall=ndi.distance_transform_edt(~WALL); DISP=np.zeros_like(FREE); R(unary_union([g for k,c,g in blocs if 'display' in k]),DISP); GARD=FREE&(ndi.distance_transform_edt(~DISP)<=22); FREEB=FREE&~GARD
dropped=[]
def add(kind,w,q):
    q=np.array(q,float); r=np.clip((q[:,1]-y0).astype(int),0,Hh-1); c=np.clip((q[:,0]-x0).astype(int),0,W-1); ok=ndi.binary_dilation(FREE,iterations=2)[r,c]; idx=np.where(ok)[0]
    if len(idx)<4: return
    q=q[idx[0]:idx[-1]+1]
    if kind=='peinte' and np.median(nearwall[np.clip((q[:,1]-y0).astype(int),0,Hh-1),np.clip((q[:,0]-x0).astype(int),0,W-1)])<16: dropped.append(q); return
    if np.hypot(*np.diff(q,axis=0).T).sum()<14: return
    streets.append((kind,w,q)); R(LineString(q).buffer(w/2,cap_style=2),cut)
# a) your painted streets of this zone, kept as the line of a narrow decor lane
sk=skeletonize(ndi.binary_closing(clean,iterations=2)&zone&(X2<XW-8)); ys,xs=np.where(sk); idx={(y,x):i for i,(y,x) in enumerate(zip(ys,xs))}; G=nx.Graph()
for (y,x),i in idx.items():
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if (dy or dx) and (y+dy,x+dx) in idx: G.add_edge(i,idx[(y+dy,x+dx)])
deg=dict(G.degree()); Hg_=G.copy(); Hg_.remove_nodes_from([n for n in G if deg[n]>2]); npaint=0
for comp in nx.connected_components(Hg_):
    if len(comp)<10: continue
    sub=Hg_.subgraph(comp); ends=[n for n in sub if sub.degree(n)<=1]
    if len(ends)<2: continue
    path=nx.shortest_path(sub,ends[0],ends[1]); q=np.array([(xs[i]*2-256.0,ys[i]*2-256.0) for i in path]); n0=len(streets); add('peinte',5.0,smooth(q,2.0,3)); npaint+=len(streets)-n0
# b) lanes of the real plan that fall in the zone and are not already one of yours
def near_existing(q,tol=10):
    if not streets: return False
    U=unary_union([LineString(s[2]) for s in streets]); return np.mean([U.distance(Point(p))<tol for p in q[::3]])>0.5
for pts,touch,wd in segs:
    g=warp(pts)
    if len(g)<6 or np.hypot(*np.diff(g,axis=0).T).sum()<35 or near_existing(g,14): continue
    add('reel',3.5,smooth(g,2.0,2))
_q=np.array([(682,1385),(682,1388),(682,1391),(681.3,1393),(680.5,1395)],float); streets.append(('reel',3.5,_q)); R(LineString(_q).buffer(1.75,cap_style=2),cut)      # real curved lane carried on to the foot of the display rampart (dead end)
_z=hz(_q); print('prolongement de la ruelle reelle: %.0f m, altitude %.1f -> %.1f ; fin a %.0f m du rempart display'%(np.hypot(*np.diff(_q,axis=0).T).sum(),_z[0],_z[-1],nearwall[int(_q[-1][1]-y0),int(_q[-1][0]-x0)]))
# c) dead ends towards the deepest ground
DEPTH=10.6; courts=[]
for it in range(40):
    d=ndi.distance_transform_edt(FREEB&~cut)
    if d.max()<=DEPTH+3: break
    r,c=np.unravel_index(np.argmax(d),d.shape); tgt=np.array([c+x0+0.5,r+y0+0.5])
    if cut.any(): dc,(ir,ic)=ndi.distance_transform_edt(~cut,return_indices=True); src=np.array([ic[r,c]+x0+0.5,ir[r,c]+y0+0.5])
    else: break
    q=np.array([src,tgt]); streets.append(('impasse',3.0,q)); R(LineString(q).buffer(1.5,cap_style=2),cut); R(box(tgt[0]-3,tgt[1]-3,tgt[0]+3,tgt[1]+3),cut); courts.append(tgt)
print('rue peinte au pied du rempart remplacee par des maisons adossees: %d troncon(s), %.0f m'%(len(dropped),sum(np.hypot(*np.diff(q,axis=0).T).sum() for q in dropped)))
print('voies: %d sur tes rues peintes, %d du plan reel, %d impasses'%(sum(s[0]=='peinte' for s in streets),sum(s[0]=='reel' for s in streets),len(courts)))
# ---- modules
MODS=[('maison d angle 8 x 7,5',8,7.5,3),('maison toit plat 8 x 7',8,7,3),('maison atelier 8 x 10',8,10,2),('marchand 10,8 x 8,4',10.8,8.4,1.2),('marchand 14,6 x 9,5',14.6,9.5,0.6),('marchand 15,4 x 13,4',15.4,13.4,0.3)]
pw=np.array([m[3] for m in MODS]); pw=pw/pw.sum(); occ=np.zeros_like(FREE); placed=[]
def try_place(c,ang,w,d,tag):
    g=affinity.rotate(box(c[0]-w/2,c[1]-d/2,c[0]+w/2,c[1]+d/2),ang,origin=tuple(c),use_radians=True); m=np.zeros_like(FREE); R(g,m); n=m.sum()
    if n<w*d*0.8: return None
    if (m&FREE&~cut).sum()<0.93*n or (m&occ).sum()>0.06*n: return None
    occ[m]=True; placed.append((MODS.index(next(M for M in MODS if M[1]==w and M[2]==d)),g,np.array(c),tag)); return g
def along(q,side,off,tag):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s=0.0
    while s<d[-1]-5:
        i=rng.choice(len(MODS),p=pw); ok=False
        for j in [i]+[k for k in (1,0) if k!=i]:
            nm,w,dp,_=MODS[j]
            if s+w>d[-1]+1: continue
            f=lambda t: np.array([np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]); pm=f(s+w/2); t=f(min(s+w,d[-1]))-f(s); t/=max(np.hypot(*t),1e-6); nrm=np.array([-t[1],t[0]])*side
            if try_place(pm+nrm*(off+dp/2),np.arctan2(t[1],t[0]),w,dp,tag) is not None: s+=w; ok=True; break
        if not ok: s+=2.0
# 1) hide the bad junctions of the display wall first: the biggest module that fits, back against the wall
hot=[g for g in gaps if (5<g[2]<60) or g[3]>=4 or g[1]>=0.3]; dW,(wr,wc)=ndi.distance_transform_edt(~(FREE&~cut),return_indices=True)
dF,(fr,fc)=ndi.distance_transform_edt(~FREE,return_indices=True)
for (jx,jy),dg,da,dz in hot:
    r=int(np.clip(jy-y0,0,Hh-1)); c=int(np.clip(jx-x0,0,W-1)); p0=np.array([fc[r,c]+x0+0.5,fr[r,c]+y0+0.5]); v=p0-np.array([jx,jy]); v/=max(np.hypot(*v),1e-6); done=False
    for j in (4,3,2,0,1):
        for a in np.radians(np.arange(0,180,15)):
            for k in (0.6,2.0,4.0):
                if try_place(p0+v*(MODS[j][2]/2+k),a,MODS[j][1],MODS[j][2],'jonction') is not None: done=True; break
            if done: break
        if done: break
njun=len(placed); FREE=FREEB
# 2) perimeter of the built part: fronts on the Sepulchre street, the gate axis and the garden edge
for c in find_contours(np.pad(FREE,1).astype(float),0.5):
    q=np.c_[c[:,1]-1+x0+0.5,c[:,0]-1+y0+0.5]
    if len(q)<20: continue
    q=smooth(q[::2],2.0,3); mid=q[len(q)//2]; t=q[min(len(q)//2+2,len(q)-1)]-q[len(q)//2-2]; nn=np.array([-t[1],t[0]]); nn/=max(np.hypot(*nn),1e-6); p=mid+nn*4; rr_=int(p[1]-y0); cc_=int(p[0]-x0)
    ins=0<=rr_<Hh and 0<=cc_<W and FREE[rr_,cc_]; along(q,1 if ins else -1,0.3,'pourtour')
for kind in ('peinte','reel','impasse'):
    for k_,w_,q in streets:
        if k_==kind:
            for side in (1,-1): along(q,side,w_/2+0.2,'rue')
n1=len(placed); tried=np.zeros_like(FREE)
for it in range(900):
    d=ndi.distance_transform_edt(FREE&~cut&~occ&~tried)
    if d.max()<=5.0: break
    r,c=np.unravel_index(np.argmax(d),d.shape); p=np.array([c+x0+0.5,r+y0+0.5]); k=int(np.argmin([np.hypot(*(q[2]-p)) for q in placed])); e=np.array(placed[k][1].exterior.coords); ang=np.arctan2(e[1,1]-e[0,1],e[1,0]-e[0,0]); ok=False
    for j in (int(rng.choice(len(MODS),p=pw)),1,0):
        for a in (ang,ang+np.pi/2):
            if try_place(p,a,MODS[j][1],MODS[j][2],'fond') is not None: ok=True; break
        if ok: break
    if not ok: tried[max(r-2,0):r+3,max(c-2,0):c+3]=True
cnt=np.bincount([p[0] for p in placed],minlength=len(MODS)); print('modules poses: %d (dont %d en second rang)'%(len(placed),len(placed)-n1)); [print('   %-24s %d'%(MODS[i][0],cnt[i])) for i in range(len(MODS))]
build=FREEB&~cut; print('terrain a batir %.2f ha ; couvert %.0f %% ; %.0f modules par hectare'%(build.sum()/1e4,100*(occ&build).sum()/build.sum(),len(placed)/(build.sum()/1e4)))
# modules against the wall, junction coverage
aw=0
for j,g,c,tag in placed:
    m=np.zeros_like(FREE); R(g,m); aw+= nearwall[m].min()<=2.0
print('modules adosses au rempart (a moins de 2 m): %d'%aw); print('ceinture de jardins contre le rempart (22 m): %.2f ha ; modules poses expres dans la ceinture pour cacher une jonction: %d ; acces au mur a escalier: couloir X 449-474, Y 1262-1296 laisse libre'%(GARD.sum()/1e4,njun))
cov=[]
for (jx,jy),dg,da,dz in hot:
    dmin=min(g.distance(Point(jx,jy)) for j,g,c,tag in placed); cov.append(dmin)
    print('   jonction (%.0f ; %.0f) : module le plus proche a %.1f m%s'%(jx,jy,dmin,'' if dmin<=9 else '  -> NON couverte'))
print('jonctions couvertes (module a moins de 9 m, la moitie de l epaisseur du rempart comprise): %d sur %d'%(sum(c<=9 for c in cov),len(cov)))
need=0
for j,g,c,tag in placed:
    m=np.zeros_like(FREE); R(g,m); z=Z[m]; need+=(z.max()-z.min())>1.0
steep=(SL>30)&build; print('modules a poser sur plateau de pierre: %d ; murs de soutenement: environ %.0f m'%(need,steep.sum()/6.0))
tot={}
for k_,w_,q in streets:
    L_=np.hypot(*np.diff(q,axis=0).T).sum(); t=np.arange(0,L_+.01,2.0); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; qq=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; z=hz(qq); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>3 else np.zeros(len(z)); a=tot.setdefault(k_,[0,0,0,0]); a[0]+=1; a[1]+=L_; a[2]+=(gr>8).sum()*2; a[3]+=np.abs(np.diff(z))[(gr>8)[1:]].sum()
for k_,a in tot.items(): print('voies %-8s %2d, %4.0f m, dont %3.0f m en escalier (denivele %.0f m)'%(k_,a[0],a[1],a[2],a[3]))
print('densite de voies: %.0f m par hectare (reel au nord de la rue du Sepulcre: 182)'%(sum(a[1] for a in tot.values())/(FREE.sum()/1e4)))
pickle.dump((streets,courts,[(j,list(g.exterior.coords),tag) for j,g,c,tag in placed]),open('nord5.pkl','wb')); np.save('gard.npy',GARD&~occ)
fig,ax=plt.subplots(figsize=(19,13.5),dpi=125); xs_=np.arange(513)*4.0
im=ax.imshow(H,extent=(-2,2050,-2,2050),origin='lower',cmap='terrain',vmin=165,vmax=265,alpha=0.5,zorder=0)
ax.contour(xs_,xs_,H,levels=np.arange(170,266,2),colors='#777',linewidths=0.25,zorder=1); c10=ax.contour(xs_,xs_,H,levels=np.arange(170,266,10),colors='k',linewidths=0.8,zorder=1); ax.clabel(c10,fmt='%d m',fontsize=8)
np.save('xw.npy',xw); pm=clean&((Y2<south-9)|(X2>=XW-1)); ax.imshow(np.ma.masked_where(~pm,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=1.6,alpha=0.45,zorder=2)
for g_ in (sepL,patL):
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#9a9a9a',ec='#333',lw=1.0,alpha=0.85,zorder=2.5))
try:
    hm=pickle.load(open('hs7.pkl','rb'))
    for j_,cc,t_,o_ in hm[0]: ax.add_patch(PathPatch(Path(cc,[Path.MOVETO]+[Path.LINETO]*(len(cc)-2)+[Path.CLOSEPOLY]),fc='#cfe3d4',ec='#4a6b52',lw=0.4,zorder=6))
    cc=hm[3]; ax.add_patch(PathPatch(Path(cc,[Path.MOVETO]+[Path.LINETO]*(len(cc)-2)+[Path.CLOSEPOLY]),fc='#1b5e20',ec='k',lw=0.8,zorder=6))
except Exception as e: print(e)
ax.imshow(np.ma.masked_where(~steep,np.ones(steep.shape)),extent=(x0,x1,y0,y1),origin='lower',cmap='copper',vmin=0,vmax=2.2,alpha=0.8,zorder=3)
gm=GARD&~occ&~cut; ax.imshow(np.ma.masked_where(~gm,np.ones(gm.shape)),extent=(x0,x1,y0,y1),origin='lower',cmap='Greens',vmin=0,vmax=1.5,alpha=0.75,zorder=3.5)
ty,tx=np.where(gm); sel=rng.choice(len(ty),size=min(260,len(ty)),replace=False); ax.scatter(tx[sel]+x0,ty[sel]+y0,s=26,c='#1f6b2a',edgecolors='#0d3d14',linewidths=0.4,zorder=3.8)
ax.add_patch(plt.Rectangle((449,1262),25,34,fc='#b7f0c0',ec='#0a7a2a',lw=1.8,alpha=0.8,zorder=6)); ax.text(461,1279,'accès au\nmur à\nescalier',ha='center',va='center',fontsize=8,weight='bold',color='#064d1a',zorder=12); ax.add_patch(plt.Rectangle((417,1270),34,20,fc='none',ec='#0a7a2a',lw=2.2,zorder=12))
COL={'rocher':('#e6e0d4','#bbb',3),'objet':('#b5ab9a','none',3),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    fc,ec,z=COL[c]
    if 'display' in k_: fc='#6b4f8c'
    if c=='rocher' and any(g.intersection(r).area>0.9*g.area for r in rk_cut): continue
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
SC={'peinte':'#1f6fd0','reel':'#0aa39a','impasse':'#8e24aa'}
for k_,w_,q in streets:
    L_=np.hypot(*np.diff(q,axis=0).T).sum(); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.arange(0,L_+.01,2.0); qq=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; z=hz(qq); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>3 else np.zeros(len(z)); st=ndi.binary_closing(gr>8,iterations=2) if len(z)>5 else gr>8; i=0
    while i<len(qq):
        j=i
        while j<len(qq) and st[j]==st[i]: j+=1
        seg=qq[max(i-1,0):j]
        if len(seg)>1:
            for p in polys(LineString(seg).buffer(w_/2,cap_style=2)):
                v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc='#f6f6f6' if st[i] else SC[k_],ec='#111' if st[i] else 'none',lw=0.5,hatch='|||||' if st[i] else None,zorder=8))
        i=j
for c in courts: ax.add_patch(plt.Rectangle((c[0]-3,c[1]-3),6,6,fc='#fff3a6',ec='#8a6d00',lw=0.9,zorder=9))
MC=['#d98b6a','#e2a37f','#c4694a','#b0563f','#93432f','#6f2f20']
for j,g,c,tag in placed:
    v2=list(g.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=MC[j],ec='#e60000' if tag=='jonction' else '#3a1a10',lw=1.8 if tag=='jonction' else 0.45,zorder=7))
for (jx,jy),dg,da,dz in hot: ax.scatter([jx],[jy],s=150,facecolors='none',edgecolors='#e60000',lw=1.8,zorder=10)
h=[Patch(fc='#9a9a9a',ec='#333',label='rues larges jouables : rue du Sépulcre et rue du Patriarche déplacées'),Patch(fc='#cfe3d4',ec='#4a6b52',label='habillage du Saint-Sépulcre (esquisse précédente)'),Patch(fc='#6b4f8c',label='rempart display'),Patch(fc='#5aa469',label='ceinture de jardins et vergers, 22 m contre le rempart'),Patch(fc='#b7f0c0',ec='#0a7a2a',label='accès dégagé au mur à escalier du kit'),Patch(fc=SC['peinte'],label='ruelle de décor sur l\'axe d\'une de tes rues peintes, 5 m'),Patch(fc=SC['reel'],label='ruelle du plan réel, 3,5 m'),Patch(fc=SC['impasse'],label='impasse, 3 m, et sa cour'),Patch(fc='#f6f6f6',ec='k',hatch='|||||',label='tronçon en escalier'),Patch(fc='#7a4a1e',label='talus à plus de 30 % : mur et plateau'),ml.Line2D([],[],marker='o',mfc='none',mec='#e60000',mew=1.8,ms=11,ls='',label='jonction du rempart à cacher'),Patch(fc=MC[4],ec='#e60000',lw=1.8,label='module posé exprès sur une jonction')]+[Patch(fc=MC[i],ec='#3a1a10',label='module '+MODS[i][0]+' m') for i in range(len(MODS))]
ax.legend(handles=h,loc='upper left',fontsize=8.6,framealpha=0.96,ncol=1)
ax.set_xlim(x0,x1+5); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.set_xticks(range(400,x1+21,20)); ax.set_yticks(range(y0,y1+1,20)); ax.tick_params(labelsize=7); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Nord de la rue du Sépulcre : jardins contre le rempart, maisons sur la rue, accès au mur à escalier, ruelle réelle menée au pied du rempart. Esquisse, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_nord_esquisse_decor.png',bbox_inches='tight')

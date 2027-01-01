import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.draw import polygon as skpoly
from skimage.measure import find_contours
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
rng=np.random.default_rng(7)
H=np.load(S+'H_jer_513.npy'); blocs=pickle.load(open('blocs.pkl','rb')); second,ruelles0,_=pickle.load(open('axes.pkl','rb'))
def hz(p): p=np.atleast_2d(p); return map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def rast(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
exec(open('axes2.py').read().split("# real lanes of the plan")[0].split("rng=np.random.default_rng(1212)")[1].replace("blocs=pickle.load(open('blocs.pkl','rb')); segs=pickle.load(open('segs.pkl','rb'))",""))
yy,xx=np.mgrid[0:1280,0:1280]; X=xx*2-256.0; Y=yy*2-256.0
ysouth=np.interp(X,[432,480,545,690,832],[1250,1262,1293,1300,1300]); free&=(Y<ysouth-2)
Hg=map_coordinates(H,[Y/4,X/4],order=1,mode='nearest'); Hs=gaussian_filter(Hg,10)       # 20 m smoothing: the general slope, not each bank
DEPTH=10.6; STRIP=22.0
def far(mask,cut): 
    d=ndi.distance_transform_edt(mask&~cut)*2; return (d>DEPTH).sum()*4
old_cut=np.zeros(clean.shape,bool)
south=lambda l: (np.array(l)[:,1].mean()<np.interp(np.array(l)[:,0].mean(),[432,480,545,690,832],[1250,1262,1293,1300,1300]))
second=[l for l in second if south(l)]; ruelles0=[l for l in ruelles0 if south(l)]
for l in second: rast(LineString(l).buffer(3.5,cap_style=2),old_cut)
for l in ruelles0: rast(LineString(l).buffer(2,cap_style=2),old_cut)
lab,nl=ndi.label(free); along=[]; cross=[]
for b in range(1,nl+1):
    m=lab==b; area=m.sum()*4
    if area<1200: continue
    md=ndi.binary_dilation(m,iterations=2); ys,xs=np.where(m); P=np.c_[X[ys,xs],Y[ys,xs]]; hs=Hs[ys,xs]; c0=P.mean(0)
    gyy,gxx=np.gradient(Hs,2.0); g=np.array([gxx[ys,xs].mean(),gyy[ys,xs].mean()]); slope=np.hypot(*g)*100
    if slope>4: n=g/np.hypot(*g); u=np.array([-n[1],n[0]])            # u = along the contours, n = down/up the slope
    else: w,v=np.linalg.eigh(np.cov((P-c0).T)); u=v[:,1]; n=v[:,0]
    pn=(P-c0)@n; pu=(P-c0)@u; W=np.percentile(pn,98)-np.percentile(pn,2); L=np.percentile(pu,98)-np.percentile(pu,2); k=max(0,int(round(W/STRIP))-1)
    field=Hs if slope>4 else ((X-c0[0])*n[0]+(Y-c0[1])*n[1]); fv=field[ys,xs]; levels=[np.quantile(fv,(i+1)/(k+1)) for i in range(k)]
    lanes_b=[]
    for lv in levels:
        for c in find_contours(np.where(md,field,np.nan),lv):
            q=np.c_[c[:,1]*2-256.0,c[:,0]*2-256.0]
            if len(q)>8 and np.hypot(*np.diff(q,axis=0).T).sum()>=18: lanes_b.append(q)
    along+=lanes_b
    # cross lanes: straight down the slope, every ~50 m, each one spanning two strips only and staggered
    nc=max(0,int(round(L/50.0))-1) if k>=1 else max(0,int(round(L/45.0))-1); bounds=[np.percentile(pn,1)-4]+sorted([np.median(((np.array(l)-c0)@n)) for l in lanes_b])+[np.percentile(pn,99)+4] if lanes_b else [np.percentile(pn,1)-4,np.percentile(pn,99)+4]
    for s in range(len(bounds)-1):
        for j in range(nc):
            uk=np.percentile(pu,2)+L*(j+1)/(nc+1)+(9 if s%2 else -9)+rng.uniform(-4,4); t=np.arange(bounds[s],bounds[s+1],1.0); q=c0+np.outer(t,n)+u*uk; r_,c_=cell(q); ok=md[r_,c_]
            if ok.sum()>=8: cross.append(q[ok])
    print('ilot (%.0f ; %.0f) %5.0f m2  pente generale %.0f %%  largeur en travers %.0f m -> %d ruelle(s) de niveau, %d traverse(s) par bande'%(c0[0],c0[1],area,slope,W,k,nc))
def dup(q,others,tol=9):
    if not others: return False
    U=unary_union([LineString(o) for o in others]); return np.mean([U.distance(Point(p))<tol for p in q[::3]])>0.6
along=[q for q in along if not dup(q,second)]; cross=[q for q in cross if not dup(q,second)]
new_cut=old_cut.copy()
for l in along+cross: rast(LineString(l).buffer(2,cap_style=2),new_cut)
tot=free.sum()*4; f0=far(free,np.zeros_like(free)); f1=far(free,old_cut); f2=far(free,new_cut)
print('terrain libre au sud de la rue du Sepulcre: %.1f ha'%(tot/1e4))
print('sol a plus d une profondeur de maison (10,6 m) de toute rue: sans ruelles %.0f %% ; proposition precedente %.0f %% ; nouvelle %.0f %%'%(100*f0/tot,100*f1/tot,100*f2/tot))
def prof(ls):
    P_=0;S_=0;dz=0
    for l in ls:
        l=np.array(l); d=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; t=np.arange(0,d[-1]+.01,2.0); q=np.c_[np.interp(t,d,l[:,0]),np.interp(t,d,l[:,1])]; z=hz(q); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>2 else np.zeros(len(z)); st=gr>8; S_+=st.sum()*2; P_+=(~st).sum()*2; dz+=np.abs(np.diff(z))[st[1:]].sum()
    return P_,S_,dz
for nm,ls in (('ruelles de niveau',along),('traverses',cross)):
    p,s,dz=prof(ls); print('%-18s %2d, %4.0f m : %.0f m a plat, %.0f m en escalier (denivele cumule %.0f m)'%(nm,len(ls),sum(np.hypot(*np.diff(np.array(l),axis=0).T).sum() for l in ls),p,s,dz))
pk,npk=ndi.label(free&~new_cut); wd=[];ar=[]
for i in range(1,npk+1):
    mm=pk==i
    if mm.sum()*4<150: continue
    wd.append(2*ndi.distance_transform_edt(mm).max()*2); ar.append(mm.sum()*4)
print('paquets: %d ; surface mediane %.0f m2 ; epaisseur maximale mediane %.0f m (quartiles %.0f / %.0f) ; total a batir %.1f ha -> environ %d maisons'%(len(ar),np.median(ar),np.median(wd),*np.percentile(wd,[25,75]),sum(ar)/1e4,round(sum(ar)/1e4*75)))
pickle.dump((second,along,cross),open('fin.pkl','wb'))
fig,ax=plt.subplots(figsize=(17,12.5),dpi=125); xs_=np.arange(513)*4.0
im=ax.imshow(H,extent=(-2,2050,-2,2050),origin='lower',cmap='terrain',vmin=165,vmax=265,alpha=0.7,zorder=0)
ax.contour(xs_,xs_,H,levels=np.arange(170,266,2),colors='#555',linewidths=0.3,zorder=1); c10=ax.contour(xs_,xs_,H,levels=np.arange(170,266,10),colors='k',linewidths=0.9,zorder=1); ax.clabel(c10,fmt='%d m',fontsize=8)
ax.imshow(np.ma.masked_where(~clean,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=1.6,alpha=0.55,zorder=2)
dd=ndi.distance_transform_edt(free&~new_cut)*2; ax.imshow(np.ma.masked_where(dd<=DEPTH,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='autumn',vmin=0,vmax=1.2,alpha=0.75,zorder=3)
COL={'rocher':('#e6e0d4','none',3),'objet':('#b5ab9a','none',3),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    fc,ec,z=COL[c]
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
def drawl(ls,wd_,col):
    for l in ls:
        l=np.array(l); d=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; t=np.arange(0,d[-1]+.01,2.0); q=np.c_[np.interp(t,d,l[:,0]),np.interp(t,d,l[:,1])]; z=hz(q); gr=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100 if len(z)>2 else np.zeros(len(z)); st=ndi.binary_closing(gr>8,iterations=2); i=0
        while i<len(q):
            j=i
            while j<len(q) and st[j]==st[i]: j+=1
            seg=q[max(i-1,0):j]
            if len(seg)>1:
                for p in polys(LineString(seg).buffer(wd_/2,cap_style=2)):
                    v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc='#f4f4f4' if st[i] else col,ec='#111' if st[i] else 'none',lw=0.7,hatch='|||||' if st[i] else None,zorder=8))
            i=j
drawl(second,7.0,'#1f6fd0'); drawl(along,4.0,'#d11a1a'); drawl(cross,4.0,'#8e24aa')
ax.legend(handles=[Patch(fc='#9a9a9a',label='grands axes : tes rues peintes'),Patch(fc='#1f6fd0',label='axes secondaires, 7 m'),Patch(fc='#d11a1a',label='ruelles de niveau (suivent la pente générale), 4 m'),Patch(fc='#8e24aa',label='traverses (dans la pente), 4 m'),Patch(fc='#f4f4f4',ec='k',hatch='|||||',label='tronçon en escalier (plus de 8 %)'),Patch(fc='#ff9a00',label='sol encore à plus de 10,6 m de toute rue : risque de cour en O')],loc='upper right',fontsize=10,framealpha=0.96)
ax.set_xlim(440,720); ax.set_ylim(1120,1310); ax.set_aspect('equal'); ax.set_xticks(range(440,721,20)); ax.set_yticks(range(1120,1311,20)); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)'); plt.colorbar(im,shrink=.6,label='altitude du terrain (m)')
ax.set_title('Sud de la rue du Sépulcre : paquets amincis à deux rangées de maisons, ruelles calées sur le relief. Proposition, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_ruelles_fines_et_relief.png',bbox_inches='tight')

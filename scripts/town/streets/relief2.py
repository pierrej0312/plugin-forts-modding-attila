import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.draw import polygon as skpoly
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch, Rectangle; from matplotlib.path import Path; import matplotlib.lines as ml
H=np.load(S+'H_jer_513.npy'); blocs=pickle.load(open('blocs.pkl','rb')); second,ruelles,_=pickle.load(open('axes.pkl','rb'))
def hz(p): p=np.atleast_2d(p); return map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def rast(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
def split(l,wd):
    l=np.array(l); d=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; t=np.arange(0,d[-1]+0.01,2.0); q=np.c_[np.interp(t,d,l[:,0]),np.interp(t,d,l[:,1])]; z=hz(q)
    g=np.abs(np.gradient(gaussian_filter(z,1.5),2.0))*100; st=ndi.binary_closing(g>8,iterations=2); out=[]; i=0
    while i<len(q):
        j=i
        while j<len(q) and st[j]==st[i]: j+=1
        a=max(i-1,0); out.append((bool(st[i]),q[a:j],z[a],z[j-1])); i=j
    return out
rows=[]; parts=[]
for nm,ls,wd in (('axe',second,7.0),('ruelle',ruelles,4.0)):
    for l in ls:
        for stair,q,z0,z1 in split(l,wd):
            L=np.hypot(*np.diff(q,axis=0).T).sum()
            if L<3: continue
            if stair and abs(z1-z0)<2: stair=False
            parts.append((nm,wd,stair,q,z0,z1,L)); rows.append((nm,stair,q[0],q[-1],L,z0,z1))
print('troncons:'); 
for nm,stair,a,b,L,z0,z1 in rows: print('  %-6s %-9s (%.0f;%.0f)->(%.0f;%.0f) %3.0f m  %.0f -> %.0f m%s'%(nm,'ESCALIER' if stair else 'plateau',a[0],a[1],b[0],b[1],L,z0,z1,('  denivele %.1f m = %.1f volees de ton escalier de 6,3 m ; pente %.0f %%'%(abs(z1-z0),abs(z1-z0)/6.3,abs(z1-z0)/L*100)) if stair else ''))
Ls=sum(r[4] for r in rows if r[1]); Lp=sum(r[4] for r in rows if not r[1]); print('total: %.0f m en plateau, %.0f m en escalier, denivele cumule des escaliers %.0f m'%(Lp,Ls,sum(abs(r[6]-r[5]) for r in rows if r[1])))
# packets and their relief
exec(open('axes2.py').read().split("# real lanes of the plan")[0].split("rng=np.random.default_rng(1212)")[1].replace("blocs=pickle.load(open('blocs.pkl','rb')); segs=pickle.load(open('segs.pkl','rb'))",""))
cut=np.zeros(clean.shape,bool)
for nm,wd,stair,q,z0,z1,L in parts: rast(LineString(q).buffer(wd/2,cap_style=2),cut)
pk,npk=ndi.label(free&~cut); gy,gx=np.gradient(gaussian_filter(H,0.8),4.0); SL=np.hypot(gx,gy)*100; packs=[]
for i in range(1,npk+1):
    mm=pk==i
    if mm.sum()*4<400: continue
    ys,xs=np.where(mm); P=np.c_[xs*2-256.0,ys*2-256.0]; z=hz(P); s=map_coordinates(SL,[P[:,1]/4,P[:,0]/4],order=1)
    lo,hi=np.percentile(z,[5,95]); flat=(s<5).mean(); packs.append((P.mean(0),mm.sum()*4,lo,hi,flat,np.median(s)))
print('paquets:')
for c,a,lo,hi,fl,ms in packs:
    drop=hi-lo; nt=max(1,int(round(drop/5.5))+ (0 if drop<2 else 0)); kind='plat : cour possible' if drop<2.5 else '%d terrasses de 5,5 m'%max(2,int(np.ceil(drop/5.5)))
    print('  (%.0f;%.0f) %5.0f m2  %.0f -> %.0f m  plat a %.0f %%  => %s'%(c[0],c[1],a,hi,lo,100*fl,kind))
pickle.dump((parts,packs),open('relief.pkl','wb'))
fig,ax=plt.subplots(figsize=(17,16.5),dpi=120); xs=np.arange(513)*4.0
im=ax.imshow(H,extent=(-2,2050,-2,2050),origin='lower',cmap='terrain',vmin=165,vmax=265,alpha=0.75,zorder=0)
ax.contour(xs,xs,H,levels=np.arange(170,266,2),colors='#444',linewidths=0.3,zorder=1); c10=ax.contour(xs,xs,H,levels=np.arange(170,266,10),colors='k',linewidths=1.0,zorder=1); ax.clabel(c10,fmt='%d m',fontsize=8)
pm=np.ma.masked_where(~clean,np.ones(clean.shape)); ax.imshow(pm,extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=1.6,alpha=0.55,zorder=2)
COL={'rocher':('#e6e0d4','none',3),'objet':('#b5ab9a','none',3),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k,c,g in blocs:
    fc,ec,z=COL[c]
    for p in polys(g):
        vv=list(p.exterior.coords); ax.add_patch(PathPatch(Path(vv,[Path.MOVETO]+[Path.LINETO]*(len(vv)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
for nm,wd,stair,q,z0,z1,L in parts:
    for p in polys(LineString(q).buffer(wd/2,cap_style=2)):
        vv=list(p.exterior.coords); ax.add_patch(PathPatch(Path(vv,[Path.MOVETO]+[Path.LINETO]*(len(vv)-2)+[Path.CLOSEPOLY]),fc='#f2f2f2' if stair else ('#1f6fd0' if nm=='axe' else '#d11a1a'),ec='#111' if stair else 'none',lw=1.0,hatch='|||||' if stair else None,zorder=8))
    if stair:
        m=q[len(q)//2]; ax.text(m[0],m[1]-9,'escalier %.0f m'%abs(z1-z0),fontsize=8.5,weight='bold',ha='center',zorder=10,bbox=dict(boxstyle='round,pad=0.15',fc='white',ec='k',lw=0.6))
for c,a,lo,hi,fl,ms in packs:
    drop=hi-lo
    if drop<2.5:
        ax.add_patch(Rectangle((c[0]-4,c[1]-4),8,8,fc='#fff7c2',ec='#8a6d00',lw=1.2,zorder=9)); ax.text(c[0],c[1]-9,'cour, %.0f m'%round((hi+lo)/2),fontsize=8,ha='center',zorder=10,color='#5a4700',weight='bold')
    else: ax.text(c[0],c[1],'%d terrasses\n%.0f → %.0f m'%(max(2,int(np.ceil(drop/5.5))),hi,lo),fontsize=7.5,ha='center',va='center',zorder=9,color='#222',bbox=dict(boxstyle='round,pad=0.12',fc='white',ec='none',alpha=0.6))
ax.legend(handles=[Patch(fc='#9a9a9a',label='grands axes : tes rues peintes'),Patch(fc='#1f6fd0',label='axe secondaire en plateau (moins de 8 % de pente), 7 m'),Patch(fc='#d11a1a',label='ruelle en plateau, 4 m'),Patch(fc='#f2f2f2',ec='k',hatch='|||||',label='tronçon en escalier (plus de 8 %)'),Patch(fc='#fff7c2',ec='#8a6d00',label='paquet plat : cour possible'),ml.Line2D([],[],c='k',lw=1,label='courbes de niveau, 2 m (fin) et 10 m (gras)')],loc='upper left',fontsize=10,framealpha=0.96)
ax.set_xlim(380,880); ax.set_ylim(1040,1530); ax.set_aspect('equal'); ax.set_xticks(range(400,881,40)); ax.set_yticks(range(1040,1531,40)); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)'); plt.colorbar(im,shrink=.6,label='altitude du terrain (m)')
ax.set_title('Quartier chrétien : petits axes lus sur ton relief. Plateaux, escaliers et cours. Proposition, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_axes_et_relief.png',bbox_inches='tight')

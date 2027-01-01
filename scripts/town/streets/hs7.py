import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from skimage.draw import polygon as skpoly
from shapely.ops import unary_union
from shapely.geometry import LineString, box, Point, Polygon
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
rng=np.random.default_rng(12)
blocs=pickle.load(open('blocs.pkl','rb'))
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
HS=unary_union([g for k,c,g in blocs if 'holy-sep' in k and g.centroid.x<850 and g.centroid.y>1150]).buffer(0.5).buffer(-0.5); HS=max(polys(HS),key=lambda p:p.area)
others=unary_union([g for k,c,g in blocs if 'holy-sep' not in k and c in('maison','marche','mur','monument','rempart','rocher')])
SINK=3.0
rocks=unary_union([g for k,c,g in blocs if c=='rocher' and g.intersects(box(740,1240,880,1350))])
real_sep=LineString([(614,1305),(665,1312),(754,1324)]); real_pat=LineString([(667,1311),(668,1224),(672,1157)])
sep=LineString([(600,1304),(665,1313),(840,1336.5)]).buffer(9,cap_style=2,join_style=1)        # 18 m wide, south edge on the real line, then north of your hill
pat=LineString([(661,1150),(661,1224),(660,1316)]).buffer(7,cap_style=2,join_style=1)                               # 14 m wide, east edge on the real line
streets=unary_union([sep,pat])
palace=Polygon([(668,1287-SINK),(668,1303.5),(716,1310),(716,1287-SINK)]).difference(streets)
rk_all=[g for k,c,g in blocs if c=='rocher' and g.intersects(box(740,1240,880,1350))]; rk_cut=[g for g in rk_all if g.intersects(sep.buffer(1.5))]; rocks=unary_union([g for g in rk_all if not g.intersects(sep.buffer(1.5))])
nblock=Polygon([(668,1287-SINK),(668,1340),(800,1340),(800,1287-SINK)]).difference(streets).difference(rocks.buffer(2.0))
nblock=max(polys(nblock),key=lambda p:p.area)
wrow=unary_union([box(666,1203,702,1287-SINK),box(668,1177.5,700,1205)]).difference(streets)
imp=LineString([(742,1314),(744,1300)]); impc=box(741,1294,747,1300); pl_w=box(668,1157,701,1177); lanes=unary_union([imp.buffer(1.5,cap_style=2),impc])
parvis_lane=LineString([(668,1157),(698,1157),(698,1171),(735,1172)])
region=unary_union([nblock.difference(palace),wrow]).difference(others.buffer(1.0)).difference(lanes)
core=HS.buffer(-(SINK+1.0))
x0,x1,y0,y1=600,870,1140,1365; W=x1-x0; Hh=y1-y0
def R(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly(y-y0,x-x0,m.shape); m[rr,cc]=True
FREE=np.zeros((Hh,W),bool); R(region,FREE); C=np.zeros((Hh,W),bool); R(core,C); FREE&=~C; CH=np.zeros((Hh,W),bool); R(HS,CH); occ=np.zeros_like(FREE); placed=[]
MODS=[('maison d angle 8 x 7,5',8,7.5,3),('maison toit plat 8 x 7',8,7,3),('maison atelier 8 x 10',8,10,2),('marchand 10,8 x 8,4',10.8,8.4,1.2),('marchand 14,6 x 9,5',14.6,9.5,0.6)]
pw=np.array([m[3] for m in MODS]); pw/=pw.sum()
def try_place(c,ang,j,tag):
    w,d=MODS[j][1],MODS[j][2]; g=affinity.rotate(box(c[0]-w/2,c[1]-d/2,c[0]+w/2,c[1]+d/2),ang,origin=tuple(c),use_radians=True); m=np.zeros_like(FREE); R(g,m); n=m.sum()
    if n<w*d*0.8 or (m&FREE).sum()<0.90*n or (m&occ).sum()>0.06*n: return None
    occ[m]=True; placed.append((j,g,tag,(m&CH).sum()/n)); return g
def along(q,nrm_fn,off,tag):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s=0.0; f=lambda t: np.array([np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])])
    while s<d[-1]-5:
        i=int(rng.choice(len(MODS),p=pw)); ok=False
        for j in [i,1,0]:
            w,dp=MODS[j][1],MODS[j][2]
            if s+w>d[-1]+1: continue
            a=f(s); b=f(min(s+w,d[-1])); t=b-a; L=np.hypot(*t)
            if L<w*0.85: continue
            t/=L; n=nrm_fn(t,(a+b)/2)
            if n is None: continue
            if try_place((a+b)/2+n*(off+dp/2),np.arctan2(t[1],t[0]),j,tag) is not None: s+=w; ok=True; break
        if not ok: s+=2.0
HSs=HS.simplify(3.0); ext=np.array(HSs.exterior.coords); ccw=HSs.exterior.is_ccw
def church_n(t,p):
    n=np.array([t[1],-t[0]]) if ccw else np.array([-t[1],t[0]])
    return n if ((n[1]>0.5 and p[1]>1270) or (n[0]<-0.3 and p[0]<706 and p[1]>1176)) else None
along(ext,church_n,-SINK,'contre l eglise')                                   # 1) backs sunk 3 m into the rear walls of the church
def front(poly,street):                                                       # 2) fronts on the moved streets
    for p in polys(poly):
        e=np.array(p.exterior.coords); cw=not p.exterior.is_ccw
        def n_in(t,pt):
            n=np.array([-t[1],t[0]])
            if street.distance(Point(pt+n*3))<street.distance(Point(pt-n*3)): n=-n
            return n if street.distance(Point(pt))<1.5 else None
        along(e,n_in,0.2,'sur la rue')
front(nblock.difference(palace),sep); front(wrow,pat); front(nblock.difference(palace),lanes); front(wrow,pl_w)
n1=len(placed); tried=np.zeros_like(FREE)
for it in range(300):                                                         # 3) inside rows, small courts left
    d=ndi.distance_transform_edt(FREE&~occ&~tried)
    if d.max()<=5.0: break
    r,c=np.unravel_index(np.argmax(d),d.shape); p=np.array([c+x0+0.5,r+y0+0.5]); ok=False
    for j in (int(rng.choice(len(MODS),p=pw)),1,0):
        for a in (0.0,np.pi/2):
            if try_place(p,a,j,'interieur') is not None: ok=True; break
        if ok: break
    if not ok: tried[max(r-2,0):r+3,max(c-2,0):c+3]=True
import collections; A_=box(701.3,1158.3,711.2,1175.2); print('module le plus proche de ton passage: %.1f m ; modules dans le couloir d acces: %d'%(min(g.distance(A_) for j,g,t,o in placed),sum(1 for j,g,t,o in placed if g.intersects(pl_w.buffer(-0.5)))))
sw=[1 for j,g,t,o in placed if 664<g.centroid.x<702 and 1158<g.centroid.y<1206]; print('zone sud-ouest (X 668-700, Y 1159-1205): %d modules'%len(sw))
print('modules:',len(placed),dict(collections.Counter(t for j,g,t,o in placed))); ov=[o for j,g,t,o in placed if o>0.02]; print('modules qui chevauchent l eglise: %d ; part de leur emprise dans l eglise: mediane %.0f %%, maxi %.0f %%'%(len(ov),100*np.median(ov),100*max(ov)))
left=FREE&~occ; lf,nl=ndi.label(ndi.binary_opening(left,iterations=2)); sz=np.bincount(lf.ravel())[1:]; sz=sz[sz>=16]; print('cours restantes: %d, mediane %.0f m2 ; sol couvert %.0f %%'%(len(sz),np.median(sz) if len(sz) else 0,100*occ.sum()/FREE.sum()))
# paint bookkeeping on your 2 m grid
def r2(g):
    m=np.zeros(clean.shape,bool)
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
    return m
S2=r2(streets); B2=r2(unary_union([nblock,wrow,palace]).difference(lanes).difference(pl_w)); print('peinture a ajouter: %.0f m2 ; peinture a retirer sous le nouveau bati: %.0f m2'%((S2&~clean).sum()*4,(B2&clean).sum()*4))
hit=lambda pk,idx: sum(1 for m in pk if Polygon(m[idx]).intersects(unary_union([streets,nblock,wrow,palace]))) 
st,co,md=pickle.load(open('mix.pkl','rb')); stn,con,mdn=pickle.load(open('nord2.pkl','rb')); print('modules des esquisses a retirer: %d au sud, %d au nord'%(hit(md,1),hit(mdn,1)))
print('rochers de la colline: %d ; a retirer ou reculer pour la rue: %d ; restants: %d ; modules sur des rochers restants: %d'%(len(rk_all),len(rk_cut),len(rk_all)-len(rk_cut),sum(1 for j,g,t,o in placed if g.intersects(rocks))))
pickle.dump([list(g.exterior.coords) for g in rk_cut],open('rk_cut.pkl','wb'))
print('profondeur de l ilot nord (mur nord de l eglise -> rue): %.0f m a X 720, %.0f m a X 750 ; palais %.0f x %.0f m'%(1304+(720-665)*12/89-1287,1304+(750-665)*12/89-1287,716-668,(1303.5+1310)/2-1287)); ex=unary_union([g for k,c,g in blocs if 'holy-sep' not in k and c in('maison','marche','mur')]); print('ruelle du parvis (4 m): %.0f m, dont %.0f m sur des batiments ou murs que tu as deja poses'%(parvis_lane.length,parvis_lane.intersection(ex).length))
pickle.dump(([(j,list(g.exterior.coords),t,o) for j,g,t,o in placed],list(sep.exterior.coords),list(pat.exterior.coords),list(palace.exterior.coords),list(imp.coords),list(parvis_lane.coords)),open('hs7.pkl','wb'))
fig,ax=plt.subplots(figsize=(15.5,12),dpi=120)
old=np.ma.masked_where(~clean,np.ones(clean.shape)); ax.imshow(old,extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=3.2,zorder=0)
rem=np.ma.masked_where(~(B2&clean),np.ones(clean.shape)); ax.imshow(rem,extent=(-256,2304,-256,2304),origin='lower',cmap='Reds',vmin=0,vmax=2.5,alpha=0.35,zorder=1)
for g_,fc in ((sep,'#5b8fd6'),(pat,'#5b8fd6')):
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc=fc,ec='#0b3d91',lw=1.2,alpha=0.55,zorder=2))
COL={'rocher':('#ece7dd','#ccc',3),'objet':('#b5ab9a','none',3),'mur':('#b9c3ce','#93a0ad',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    fc,ec,z=COL[c]
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
allnew=unary_union([streets,nblock,wrow,palace])
for pk,idx in ((md,1),(mdn,1)):
    for m in pk:
        cc=m[idx]; dead=Polygon(cc).intersects(allnew); ax.add_patch(PathPatch(Path(cc,[Path.MOVETO]+[Path.LINETO]*(len(cc)-2)+[Path.CLOSEPOLY]),fc='none' if dead else '#ead2c4',ec='#c00' if dead else '#a08878',lw=0.8 if dead else 0.3,ls='--' if dead else '-',zorder=5))
v=list(palace.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#1b5e20',ec='k',lw=1.4,zorder=8)); ax.add_patch(plt.Rectangle((682,1290),20,7,fc='#dfeedd',ec='k',lw=0.8,zorder=9)); ax.text(692,1300.5,'palais du Patriarche',ha='center',fontsize=7.5,color='w',weight='bold',zorder=10); ax.text(692,1293.5,'cour',ha='center',va='center',fontsize=7.5,zorder=10)
for g_ in polys(lanes):
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#fff3a6',ec='#8a6d00',lw=0.9,zorder=9))
for L_,c_ in ((real_sep,'#0b3d91'),(real_pat,'#0b3d91')):
    q=np.array(L_.coords); ax.plot(q[:,0],q[:,1],c=c_,lw=1.6,ls=':',zorder=11)
ax.add_patch(plt.Rectangle((668,1157),33,20,fc='#b7f0c0',ec='#0a7a2a',lw=1.8,alpha=0.75,zorder=6)); ax.annotate('',(700,1167),(670,1167),arrowprops=dict(arrowstyle='->',lw=2.5,color='#0a7a2a'),zorder=12); ax.text(684,1172,'accès dégagé\nvers ton passage',ha='center',va='center',fontsize=8.5,color='#064d1a',weight='bold',zorder=12)
ax.add_patch(plt.Rectangle((701.3,1158.3),9.9,16.9,fc='none',ec='#0a7a2a',lw=2.2,zorder=12)); ax.text(706,1153,'ton passage à arcades',ha='center',fontsize=8.5,color='#064d1a',weight='bold',zorder=12,bbox=dict(fc='white',ec='none',alpha=0.85,pad=1))
for g_ in rk_cut:
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='none',ec='#d40000',lw=1.6,hatch='xx',zorder=12))
ax.text(812,1300,'colline du Calvaire\n(réduite au nord)',ha='center',va='center',fontsize=9.5,weight='bold',zorder=12,bbox=dict(fc='white',ec='none',alpha=0.75,pad=1))
TC={'contre l eglise':'#2e8b57','sur la rue':'#d98b6a','interieur':'#e8b79b'}
for j,g,t,o in placed:
    v2=list(g.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=TC[t],ec='#222',lw=0.6,zorder=8))
ax.text(743,1186,'parvis',ha='center',fontsize=9,color='#5a1280',weight='bold',zorder=12,bbox=dict(fc='white',ec='none',alpha=0.8,pad=1))
ax.legend(handles=[Patch(fc='#b8b8b8',label='tes rues larges peintes aujourd\'hui'),Patch(fc='#5b8fd6',ec='#0b3d91',alpha=0.6,label='rues déplacées : rue du Sépulcre 18 m, rue du Patriarche 14 m'),ml.Line2D([],[],c='#0b3d91',lw=1.6,ls=':',label='tracé réel des deux rues'),Patch(fc='#fff3a6',ec='#8a6d00',label='impasse et cour'),Patch(fc='none',ec='#d40000',hatch='xx',label='rochers à retirer ou reculer'),Patch(fc='#e9b3b3',label='peinture à retirer sous le nouveau bâti'),Patch(fc='#1b5e20',ec='k',label='palais du Patriarche (gros bâtiment à cour, à créer)'),Patch(fc=TC['contre l eglise'],ec='k',label='modules enfoncés de 3 m dans l\'arrière de l\'église'),Patch(fc=TC['sur la rue'],ec='k',label='modules en façade sur les rues déplacées'),Patch(fc=TC['interieur'],ec='k',label='modules d\'intérieur d\'îlot'),Patch(fc='none',ec='#c00',ls='--',label='modules des esquisses précédentes à retirer')],loc='lower right',fontsize=9,framealpha=0.96)
ax.set_xlim(x0+10,x1); ax.set_ylim(1140,y1); ax.set_aspect('equal'); ax.set_xticks(range(x0,x1+1,20)); ax.set_yticks(range(1140,y1+1,20)); ax.grid(alpha=.2); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Saint-Sépulcre : palais réduit, rue du Sépulcre droite, colline réduite au nord. Esquisse, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/saint_sepulcre_habillage_fidele.png',bbox_inches='tight')

import sys,numpy as np,pickle,collections; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from skimage.draw import polygon as skpoly
from skimage.measure import approximate_polygon
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
rng=np.random.default_rng(1212)
blocs=pickle.load(open('blocs.pkl','rb')); segs=pickle.load(open('segs.pkl','rb'))
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def rast(g,m):
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
# quarter = inside your walls, west of the north-south axis, north of David street
fp=[(g.centroid.x,g.centroid.y) for k,c,g in blocs if c=='rempart' and g.centroid.x<825 and g.centroid.y>1068 and not (g.centroid.x>500 and g.centroid.y<1100)]
fp=np.array(fp); ang=np.arctan2(fp[:,1]-1150,fp[:,0]-700); o=np.argsort(-((ang-np.radians(-170))%(2*np.pi))); wall=fp[o]
quart=Polygon(list(map(tuple,wall))+[(832,1440),(830,1290),(812,1060),(690,1060),(560,1085)]).buffer(0)
ramp=unary_union([g for k,c,g in blocs if c=='rempart']).buffer(10)
keep=unary_union([g for k,c,g in blocs if c in('maison','marche','monument','mur')]).buffer(6.0)
Q=np.zeros(clean.shape,bool); rast(quart,Q); rast(Polygon([(725,1300),(832,1300),(832,1446),(770,1446),(725,1405)]),Q); Bm=np.zeros(clean.shape,bool); rast(keep,Bm); Rm=np.zeros(clean.shape,bool); rast(ramp,Rm)
free=Q&~Bm&~Rm&~clean; free=ndi.binary_opening(free,iterations=2); lab,nl=ndi.label(free)
dist=ndi.distance_transform_edt(~clean)*2

SEC=[[(528,1238),(575,1240),(620,1246),(668,1254)],[(787,1436),(790,1385),(784,1345),(780,1322)],[(487,1222),(520,1192),(540,1172),(553,1146)]]
RUE=[[(530,1312),(538,1270)],[(590,1282),(586,1243)],[(632,1246),(637,1206)],[(621,1199),(626,1151)],[(655,1370),(672,1324)],[(744,1398),(788,1392)],[(786,1360),(828,1366)],[(478,1171),(530,1184)]]
md=ndi.binary_dilation(free,iterations=3)
def trim(pl):
    pl=np.array(pl,float); q=[]
    for p0,p1 in zip(pl[:-1],pl[1:]):
        nn=max(2,int(np.hypot(*(p1-p0)))); q.append(np.c_[np.linspace(p0[0],p1[0],nn),np.linspace(p0[1],p1[1],nn)])
    q=np.vstack(q); r,c=cell(q); ok=md[r,c]; idx=np.where(ok)[0]
    return q[idx[0]:idx[-1]+1] if len(idx) else q[:0]
second=[trim(l) for l in SEC]; ruelles=[trim(l) for l in RUE]; real=[]
for nm,ls in (('axe secondaire',second),('ruelle',ruelles)):
    for l in ls:
        r,c=cell(l); print('  %-15s (%.0f;%.0f) -> (%.0f;%.0f)  %3.0f m, dont %.0f %% en terrain libre'%(nm,l[0,0],l[0,1],l[-1,0],l[-1,1],np.hypot(*np.diff(l,axis=0).T).sum(),100*md[r,c].mean()))
ln=lambda ls: sum(np.hypot(*np.diff(l,axis=0).T).sum() for l in ls)
print('axes secondaires: %d, %.0f m ; ruelles: %d, %.0f m ; ruelles du plan reel gardees: %d, %.0f m'%(len(second),ln(second),len(ruelles),ln(ruelles),len(real),ln(real)))
# packets left after cutting
cut=np.zeros(clean.shape,bool)
for ls,wd in ((second,7.0),(ruelles,4.0),(real,4.0)):
    for l in ls: rast(LineString(l).buffer(wd/2,cap_style=2),cut)
pk,npk=ndi.label(free&~cut); a=np.array([ (pk==i).sum()*4 for i in range(1,npk+1)]); a=a[a>300]
dims=[]
for i in range(1,npk+1):
    mm=pk==i
    if mm.sum()*4<=300: continue
    ys,xs=np.where(mm); PP=np.c_[xs*2.0,ys*2.0]; w2,_=np.linalg.eigh(np.cov((PP-PP.mean(0)).T)); dims.append(np.sqrt(12*w2))
dims=np.array(dims); print('paquets obtenus: %d ; surface mediane %.0f m2 ; dimensions medianes %.0f x %.0f m (tes paquets batis: 35 x 60 m)'%(len(a),np.median(a),np.median(dims[:,0]),np.median(dims[:,1])))
print('surface a batir restante %.1f ha -> environ %d maisons a ta densite (75 par hectare)'%(a.sum()/1e4,round(a.sum()/1e4*75)))
pickle.dump((second,ruelles,real),open('axes.pkl','wb'))
fig,ax=plt.subplots(figsize=(17,16.5),dpi=120); ext=(-256,2304,-256,2304)
ax.imshow(np.where(clean,1.,0.),extent=ext,origin='lower',cmap='Greys',vmin=0,vmax=2.6,zorder=0)
COL={'rocher':('#e6e0d4','none',1),'objet':('#b5ab9a','none',2),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k,c,g in blocs:
    fc,ec,z=COL[c]
    for p in polys(g):
        vv=list(p.exterior.coords); cc=[Path.MOVETO]+[Path.LINETO]*(len(vv)-2)+[Path.CLOSEPOLY]; ax.add_patch(PathPatch(Path(vv,cc),fc=fc,ec=ec,lw=0.3,zorder=z))
def draw(ls,wd,fc,z):
    for l in ls:
        for p in polys(LineString(l).buffer(wd/2,cap_style=2)):
            vv=list(p.exterior.coords); ax.add_patch(PathPatch(Path(vv,[Path.MOVETO]+[Path.LINETO]*(len(vv)-2)+[Path.CLOSEPOLY]),fc=fc,ec='none',zorder=z))
draw(second,7.0,'#1f6fd0',8); draw(ruelles,4.0,'#d11a1a',8)
def lab_(x,y,t,rot=0,fs=10): ax.text(x,y,t,rotation=rot,color='#222',fontsize=fs,weight='bold',ha='center',va='center',zorder=10,clip_on=True,bbox=dict(boxstyle='round,pad=0.2',fc='white',ec='#444',lw=0.7,alpha=0.88))
lab_(690,1240,'rue du Patriarche',90); lab_(560,1294,'rue du Sépulcre'); lab_(831,1385,'axe de la porte Saint-Étienne',90); lab_(545,1082,'rue de David',8); lab_(452,1170,'rue du rempart ouest',72,9); lab_(610,1352,'rue du rempart nord',31,9)
ax.legend(handles=[Patch(fc='#9e9e9e',label='grands axes : tes rues peintes (inchangées)'),Patch(fc='#1f6fd0',label='axes secondaires proposés, 7 m'),Patch(fc='#d11a1a',label='ruelles proposées, 4 m'),Patch(fc=COL['maison'][0],label='tes maisons (non touchées)'),Patch(fc=COL['monument'][0],label='églises, Saint-Sépulcre'),Patch(fc=COL['rempart'][0],label='remparts')],loc='upper left',fontsize=10,framealpha=0.96)
ax.set_xlim(380,880); ax.set_ylim(1040,1530); ax.set_aspect('equal'); ax.set_xticks(range(400,881,40)); ax.set_yticks(range(1040,1531,40)); ax.grid(alpha=.2); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.annotate('',(862,1522),(862,1488),arrowprops=dict(arrowstyle='->',lw=2)); ax.text(862,1524,'N',ha='center',weight='bold',fontsize=13,clip_on=True)
ax.set_title('Quartier chrétien : proposition de petits axes dans tes îlots vides. Largeurs dessinées à l\'échelle. Proposition, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_axes_proposes.png',bbox_inches='tight')

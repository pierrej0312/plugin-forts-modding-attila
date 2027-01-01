import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from shapely.ops import unary_union
from shapely.geometry import LineString, box, Point, Polygon
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
blocs=pickle.load(open('blocs.pkl','rb'))
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
wall=unary_union([g for k,c,g in blocs if 'display' in k or (c=='rempart' and g.centroid.y>1190 and g.centroid.x<840)])
real=LineString([(494,1287),(576,1298),(614,1305),(665,1312),(754,1324),(832,1335)])
straight=LineString([(470,1278),(600,1304),(665,1313),(840,1336.5)])
prop=LineString([(452,1262),(494,1281),(560,1290),(600,1293),(640,1305),(665,1313),(840,1336.5)])
def gap(L,X):
    col=LineString([(X,1150),(X,1560)]); w=col.intersection(wall); p=col.intersection(L)
    if w.is_empty or p.is_empty or p.geom_type!='Point': return None
    return w.bounds[1]-(p.y+9)
print('  X    mur   | ecart rue-rempart (m): trace reel | ligne droite | propose')
rows=[]
for X in range(480,701,20):
    g=[gap(L,X) for L in (real,straight,prop)]; col=LineString([(X,1150),(X,1560)]).intersection(wall); rows.append((X,col.bounds[1],g)); print('%4d  %5.0f  |  %s'%(X,col.bounds[1],'   |   '.join('%5.0f'%v if v is not None else '   - ' for v in g)))
def fit(d): return 'rien' if d<8 else '1 rangée adossée' if d<19 else '2 rangées + ruelle' if d<30 else '2 rangées, ruelle, cours' if d<45 else 'îlot complet'
fig,ax=plt.subplots(figsize=(16,10.5),dpi=120)
ax.imshow(np.where(clean,1.,0.),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=3.6,zorder=0)
COL={'rocher':('#ece7dd','#ccc',3),'mur':('#c5cdd6','#93a0ad',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    if c not in COL: continue
    fc,ec,z=COL[c]
    if 'display' in k_: fc='#6b4f8c'
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
sp=prop.buffer(9,cap_style=2,join_style=1); v=list(sp.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#5b8fd6',ec='#0b3d91',lw=1.2,alpha=0.6,zorder=4))
q=np.array(real.coords); ax.plot(q[:,0],q[:,1],c='#0b3d91',lw=2,ls=':',zorder=8); q=np.array(straight.coords); ax.plot(q[:,0],q[:,1],c='#c00',lw=1.6,ls='--',zorder=8)
for X,wy,g in rows:
    d=g[2]
    if d is None: continue
    y0_=wy-d; ax.annotate('',(X,wy),(X,y0_),arrowprops=dict(arrowstyle='<->',lw=1.5,color='#1b5e20' if d>=30 else '#b36b00' if d>=19 else '#c00'),zorder=9)
    ax.text(X+2,(wy+y0_)/2,'%.0f m\n%s'%(d,fit(d)),fontsize=7.5,va='center',zorder=10,bbox=dict(fc='white',ec='none',alpha=0.85,pad=0.8))
ax.legend(handles=[Patch(fc='#5b8fd6',ec='#0b3d91',alpha=0.6,label='rue du Sépulcre proposée à l\'ouest, 18 m'),ml.Line2D([],[],c='#0b3d91',lw=2,ls=':',label='tracé réel de la rue'),ml.Line2D([],[],c='#c00',lw=1.6,ls='--',label='prolongement en ligne droite (écarté)'),Patch(fc='#6b4f8c',label='rempart display'),Patch(fc='#b8b8b8',label='tes rues peintes aujourd\'hui'),ml.Line2D([],[],c='#1b5e20',lw=1.5,label='place entre la rue et le rempart, et ce qui y tient')],loc='upper left',fontsize=9.5,framealpha=0.96).set_zorder(20)
ax.set_xlim(420,720); ax.set_ylim(1225,1425); ax.set_aspect('equal'); ax.set_xticks(range(420,721,20)); ax.set_yticks(range(1240,1421,20)); ax.grid(alpha=.2); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Rue du Sépulcre à l\'ouest de l\'église : place laissée pour le décor contre le rempart nord. Esquisse, non testée en jeu.',fontsize=12)
plt.savefig('/mnt/user-data/outputs/rue_du_sepulcre_ouest_et_rempart.png',bbox_inches='tight')

import sys,numpy as np,pickle,json; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy import ndimage as ndi
from skimage.draw import polygon as skpoly
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
blocs=pickle.load(open('blocs.pkl','rb')); gaps=pickle.load(open('gaps.pkl','rb')); parts,packs=pickle.load(open('relief.pkl','rb'))
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
disp=[g for k,c,g in blocs if 'display' in k and 380<g.centroid.x<840 and 1190<g.centroid.y<1530]
wall=unary_union(disp); cen=sorted([(g.centroid.x,g.centroid.y) for g in disp])
south=[(832,1300),(690,1300),(545,1293),(480,1262),(432,1250)]
# zone = between the Sepulchre street and the display wall
P=np.array(cen); o=np.argsort(np.arctan2(P[:,1]-1150,P[:,0]-700))[::-1]; zone=Polygon(south+[tuple(p) for p in P[o]]+[(832,1470)]).buffer(0).difference(wall.buffer(1))
zone=max(polys(zone),key=lambda p:p.area); print('zone decor: %.1f ha'%(zone.area/1e4))
m=np.zeros(clean.shape,bool); x,y=np.array(zone.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
print('dont deja peint en rue large: %.1f ha (%.0f %%)'%((m&clean).sum()*4/1e4,100*(m&clean).sum()/m.sum()))
print('a ta densite (75 maisons par hectare, sol couvert a 64 %%): environ %d maisons de decor'%round(zone.area/1e4*75))
L=sum(20 for g in disp); print('longueur de rempart display a habiller: environ %d m (%d pieces de 20 m) -> environ %d maisons adossees (grand cote median 10,6 m)'%(L,len(disp),round(L/10.6)))
hot=[g for g in gaps if (5<g[2]<60) or g[3]>=4 or g[1]>=0.3]
print('jonctions a cacher en priorite:',len(hot))
for (mx,my),d,da,dz in hot: print('   (%.0f ; %.0f) angle %.0f deg -> coin ouvert d environ %.1f m cote exterieur ; marche %.1f m ; trou au sol %.1f m'%(mx,my,da,11.3*np.tan(np.radians(da)) if da<60 else 0,dz,d))
fig,ax=plt.subplots(figsize=(17,14),dpi=120)
ax.imshow(np.where(clean,1.,0.),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=3.2,zorder=0)
vv=list(zone.exterior.coords); ax.add_patch(PathPatch(Path(vv,[Path.MOVETO]+[Path.LINETO]*(len(vv)-2)+[Path.CLOSEPOLY]),fc='#f3c26b',ec='#a8660a',lw=1.5,alpha=0.45,hatch='//',zorder=2))
COL={'rocher':('#e6e0d4','none',3),'objet':('#b5ab9a','none',3),'mur':('#a9b6c4','#7f8fa0',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k,c,g in blocs:
    fc,ec,z=COL[c]
    if 'display' in k: fc='#7a5a9a'
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.3,zorder=z))
for nm,wd,stair,q,z0,z1,Lq in parts:
    if zone.buffer(4).contains(LineString(q).centroid): continue
    for p in polys(LineString(q).buffer(wd/2,cap_style=2)):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc='#f2f2f2' if stair else ('#1f6fd0' if nm=='axe' else '#d11a1a'),ec='#111' if stair else 'none',lw=0.8,hatch='|||||' if stair else None,zorder=8))
for (mx,my),d,da,dz in hot:
    ax.scatter([mx],[my],s=260,facecolors='none',edgecolors='#e60000',lw=2.2,zorder=10); t=('%.0f°'%da if 5<da<60 else '')+((' ' if 5<da<60 else '')+'↕%.0f m'%dz if dz>=4 else '')+(' trou' if d>=0.3 else '')
    ax.text(mx-8,my+10,t,fontsize=8.5,weight='bold',color='#a00000',ha='center',zorder=11,bbox=dict(boxstyle='round,pad=0.12',fc='white',ec='none',alpha=0.8))
ax.legend(handles=[Patch(fc='#f3c26b',ec='#a8660a',hatch='//',alpha=0.6,label='zone de décor non jouable (au nord de la rue du Sépulcre)'),Patch(fc='#7a5a9a',label='remparts display (fort sassanide)'),ml.Line2D([],[],marker='o',mfc='none',mec='#e60000',mew=2.2,ms=13,ls='',label='jonction à cacher : angle entre pièces, marche (↕) ou trou'),Patch(fc='#b0b0b0',label='tes rues peintes'),Patch(fc='#1f6fd0',label='axes secondaires gardés (sud)'),Patch(fc='#d11a1a',label='ruelles gardées (sud)')],loc='upper left',fontsize=10,framealpha=0.96)
ax.set_xlim(380,880); ax.set_ylim(1130,1530); ax.set_aspect('equal'); ax.set_xticks(range(400,881,40)); ax.set_yticks(range(1140,1531,40)); ax.grid(alpha=.2); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Nord du quartier chrétien : zone de décor et jonctions du rempart display à cacher',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_nord_decor.png',bbox_inches='tight')

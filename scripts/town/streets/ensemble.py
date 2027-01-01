import sys,numpy as np,pickle,csv,shutil; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy.ndimage import map_coordinates
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch; from matplotlib.path import Path; import matplotlib.lines as ml
blocs=pickle.load(open('blocs.pkl','rb')); H=np.load(S+'H_jer_513.npy'); hz=lambda x,y: float(map_coordinates(H,[[y/4],[x/4]],order=1,mode='nearest')[0])
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
SEP=[(452,1262),(494,1281),(560,1290),(600,1293),(640,1305),(665,1313),(840,1336.5)]
sepL=LineString(SEP).buffer(9,cap_style=2,join_style=1); patL=LineString([(661,1150),(661,1224),(660,1316)]).buffer(7,cap_style=2,join_style=1); new=unary_union([sepL,patL])
sst,sco,smd=pickle.load(open('mix7.pkl','rb')); nst,nco,nmd=pickle.load(open('nord5.pkl','rb')); hmd,_,_,pal,imp,_=pickle.load(open('hs7.pkl','rb')); rk=[Polygon(c) for c in pickle.load(open('rk_cut.pkl','rb'))]
hsU=unary_union([Polygon(c) for j,c,t,o in hmd]+[Polygon(pal),box(668,1157,701,1177)])
keepS=[m for m in smd if Polygon(m[1]).intersection(new).area<=0.1*Polygon(m[1]).area and not Polygon(m[1]).intersects(hsU)]; dropS=[m for m in smd if m not in keepS]
Sx=[p[0] for p in SEP]; Sy=[p[1] for p in SEP]; keepSt=[s for s in sst if LineString(s[2]).intersection(new).length<0.5*LineString(s[2]).length and np.array(s[2])[:,1].mean()<np.interp(np.array(s[2])[:,0].mean(),Sx,Sy)-9]
print('sud: %d modules gardes, %d retires ; voies gardees %d sur %d'%(len(keepS),len(dropS),len(keepSt),len(sst)))
tot=len(keepS)+len(hmd)+len(nmd); print('total: %d modules (sud %d, autour de l eglise %d, decor nord %d) + palais du Patriarche a creer'%(tot,len(keepS),len(hmd),len(nmd)))
yy,xx=np.mgrid[0:1280,0:1280]; X2=xx*2-256.0; Y2=yy*2-256.0; S_=np.array(SEP); south=np.interp(X2,S_[:,0],S_[:,1])
from skimage.draw import polygon as skpoly
def r2(g):
    m=np.zeros(clean.shape,bool)
    for p in polys(g):
        x,y=np.array(p.exterior.coords).T; rr,cc=skpoly((y+256)/2,(x+256)/2,m.shape); m[rr,cc]=True
    return m
N2=r2(new); win=(X2>395)&(X2<845)&(Y2>1120)&(Y2<1530)
XW=np.repeat(np.load('xw.npy')[:,None],1280,axis=1); oldN=clean&(Y2>south+9)&(X2<XW-1)&win; print('peinture: a ajouter pour les rues deplacees %.0f m2 ; a retirer au nord de la rue du Sepulcre %.0f m2 ; a retirer autour de l eglise %.0f m2'%((N2&~clean&win).sum()*4,oldN.sum()*4,(r2(hsU)&clean).sum()*4))
fig,ax=plt.subplots(figsize=(18,16),dpi=120)
oldS=clean&(X2>=520)&(X2<653)&(Y2>south-40)&(Y2<south-9); print('ancienne rue du Sepulcre a depeindre au sud de la nouvelle: %d m2'%(oldS.sum()*4)); keep_paint=clean&~oldN&~oldS&~r2(hsU); ax.imshow(np.ma.masked_where(~keep_paint,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=2.6,zorder=0)
_H=np.load(S+'H_jer_513.npy'); from scipy.ndimage import map_coordinates as _mc; _Z=_mc(_H,[Y2/4,X2/4],order=1,mode='nearest'); _gy,_gx=np.gradient(_Z,2.0); _st=(np.hypot(_gx,_gy)*100>30)&win&~keep_paint&~N2&(Y2<south-9)&(X2<653)&(X2>440)
ax.imshow(np.ma.masked_where(~_st,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='copper',vmin=0,vmax=1.6,alpha=0.45,zorder=0.5)
for g_ in polys(new):
    v=list(g_.exterior.coords); ax.add_patch(PathPatch(Path(v,[Path.MOVETO]+[Path.LINETO]*(len(v)-2)+[Path.CLOSEPOLY]),fc='#7fa6dd',ec='#0b3d91',lw=1.0,zorder=1))
COL={'rocher':('#ece7dd','#cfc8ba',3),'objet':('#b5ab9a','none',3),'mur':('#c5cdd6','#93a0ad',3),'marche':('#e0a030','#8a5a00',4),'maison':('#c9785a','#6e3a26',5),'monument':('#b8443a','#5c1a14',6),'rempart':('#3a3a3a','#000',7)}
for k_,c,g in blocs:
    fc,ec,z=COL[c]
    if 'display' in k_: fc='#6b4f8c'
    if c=='rocher' and any(g.intersection(r).area>0.9*g.area for r in rk): continue
    for p in polys(g):
        v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=fc,ec=ec,lw=0.25,zorder=z))
def lanes(st,cols):
    for k_,w_,q in st:
        for p in polys(LineString(q).buffer(w_/2,cap_style=2)):
            v2=list(p.exterior.coords); ax.add_patch(PathPatch(Path(v2,[Path.MOVETO]+[Path.LINETO]*(len(v2)-2)+[Path.CLOSEPOLY]),fc=cols.get(k_,'#d11a1a'),ec='none',zorder=6))
lanes(keepSt,{'axe':'#1f6fd0','reel':'#0aa39a','ruelle':'#d11a1a','impasse':'#8e24aa'}); lanes(nst,{'peinte':'#d11a1a','reel':'#0aa39a','impasse':'#8e24aa'}); lanes([('impasse',3.0,np.array(imp))],{'impasse':'#8e24aa'})
for c in list(sco)+list(nco): ax.add_patch(plt.Rectangle((c[0]-3,c[1]-3),6,6,fc='#fff3a6',ec='#8a6d00',lw=0.6,zorder=7))
def mods(lst,fc,idx=1):
    for m in lst:
        cc=m[idx]; ax.add_patch(PathPatch(Path(cc,[Path.MOVETO]+[Path.LINETO]*(len(cc)-2)+[Path.CLOSEPOLY]),fc=fc,ec='#3a1a10',lw=0.35,zorder=5.5))
mods(keepS,'#e2a37f'); mods(nmd,'#d9b08f'); mods(hmd,'#7fc79a'); ax.add_patch(PathPatch(Path(pal,[Path.MOVETO]+[Path.LINETO]*(len(pal)-2)+[Path.CLOSEPOLY]),fc='#1b5e20',ec='k',lw=1,zorder=6))
ax.add_patch(plt.Rectangle((668,1157),33,20,fc='#b7f0c0',ec='#0a7a2a',lw=1.2,alpha=0.8,zorder=4)); ax.add_patch(plt.Rectangle((449,1262),25,34,fc='#b7f0c0',ec='#0a7a2a',lw=1.2,alpha=0.8,zorder=4)); ax.add_patch(plt.Rectangle((417,1270),34,20,fc='none',ec='#0a7a2a',lw=2,zorder=12))
GD=np.load('gard.npy'); ax.imshow(np.ma.masked_where(~GD,np.ones(GD.shape)),extent=(395,850,1240,1530),origin='lower',cmap='Greens',vmin=0,vmax=1.5,alpha=0.8,zorder=3.5)
def T(x,y,t,rot=0,fs=10): ax.text(x,y,t,rotation=rot,ha='center',va='center',fontsize=fs,weight='bold',zorder=12,bbox=dict(fc='white',ec='#333',lw=0.5,alpha=0.88,pad=1.5))
T(560,1289,'rue du Sépulcre',6); T(661,1245,'rue du Patriarche',90,9); T(745,1245,'Saint-Sépulcre'); T(692,1297,'palais du\nPatriarche',0,7.5); T(812,1300,'colline du\nCalvaire',0,8.5); T(585,1392,'jardins et vergers\ncontre le rempart',31,9.5); T(461,1279,'accès\nescalier',0,7); T(560,1190,'îlots jouables du sud',0,10); T(832,1400,'axe de la porte\nSaint-Étienne',90,9); T(684,1167,'accès au\npassage',0,7.5)
_ar=pickle.load(open('arches7.pkl','rb'))
for _x,_y,_a,_z,_k in _ar:
    _dx,_dy=np.cos(np.radians(_a))*2.55,np.sin(np.radians(_a))*2.55; ax.plot([_x-_dx,_x+_dx],[_y-_dy,_y+_dy],color='k',lw=2.6,solid_capstyle='butt',zorder=30); ax.plot([_x-_dx,_x+_dx],[_y-_dy,_y+_dy],color='#ffe066',lw=1.0,solid_capstyle='butt',zorder=31)
import csv as _csv
with open('/mnt/user-data/outputs/rues_29dec/sud_arches.csv','w',newline='') as _f:
    _w=_csv.writer(_f,delimiter=';'); _w.writerow(['modele','TEd_X','TEd_Y','altitude_m','angle_de_la_portee_deg','voie']); [_w.writerow(['crusader_jerusalem_road_arcade-tiny','%.1f'%_x,'%.1f'%_y,'%.1f'%_z,'%.0f'%_a,_k]) for _x,_y,_a,_z,_k in _ar]
import matplotlib.lines as _ml
ax.legend(handles=[_ml.Line2D([],[],color='k',lw=2.6,label='arches de rue (ton modèle de 5,1 m)'),Patch(fc='#b98a5e',alpha=.6,label='talus du sud à plus de 30 % (plateaux, murs)'),Patch(fc='#b8b8b8',label='tes rues larges gardées telles quelles'),Patch(fc='#7fa6dd',ec='#0b3d91',label='rues larges déplacées (à repeindre)'),Patch(fc='#1f6fd0',label='axes secondaires, 7 m'),Patch(fc='#d11a1a',label='ruelles, 4 à 5 m'),Patch(fc='#0aa39a',label='ruelles du plan réel'),Patch(fc='#8e24aa',label='impasses, 3 m'),Patch(fc='#fff3a6',ec='#8a6d00',label='cours'),Patch(fc='#e2a37f',ec='#3a1a10',label='modules des îlots du sud'),Patch(fc='#7fc79a',ec='#3a1a10',label='modules autour du Saint-Sépulcre'),Patch(fc='#d9b08f',ec='#3a1a10',label='modules du décor nord'),Patch(fc='#1b5e20',label='palais du Patriarche (à créer)'),Patch(fc=COL['maison'][0],label='tes maisons déjà posées'),Patch(fc='#6b4f8c',label='rempart display'),Patch(fc='#5aa469',label='jardins et vergers'),Patch(fc='#b7f0c0',ec='#0a7a2a',label='accès à laisser libres')],loc='upper left',fontsize=10,framealpha=0.96)
ax.set_xlim(395,850); ax.set_ylim(1120,1530); ax.set_aspect('equal'); ax.set_xticks(range(400,851,25)); ax.set_yticks(range(1125,1531,25)); ax.tick_params(labelsize=7); ax.grid(alpha=.18); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Quartier chrétien : plan d\'ensemble des esquisses du 29 décembre. Rien n\'est testé en jeu.',fontsize=13)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_plan_d_ensemble.png',bbox_inches='tight')
# tables
O='/mnt/user-data/outputs/rues_29dec/'
MODS=[('maison d angle 8 x 7,5',8,7.5),('maison toit plat 8 x 7',8,7),('maison atelier 8 x 10',8,10),('marchand 10,8 x 8,4',10.8,8.4),('marchand 14,6 x 9,5',14.6,9.5),('marchand 15,4 x 13,4',15.4,13.4)]
with open(O+'ensemble_modules.csv','w',newline='') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['zone','type','role','centre_X','centre_Y','angle_facade_deg','largeur_m','profondeur_m','sol_m'])
    for zone,lst in (('sud',[(m[0],m[1],'') for m in keepS]),('saint-sepulcre',[(m[0],m[1],m[2]) for m in hmd]),('decor nord',[(m[0],m[1],m[2]) for m in nmd])):
        for j,co,t in lst:
            e=np.array(co)[:4]; c=e.mean(0); a=e[1]-e[0]; b=e[2]-e[1]; ax_=a if abs(np.hypot(*a)-MODS[j][1])<abs(np.hypot(*b)-MODS[j][1]) else b
            w.writerow([zone,MODS[j][0],t,round(c[0],1),round(c[1],1),round(np.degrees(np.arctan2(ax_[1],ax_[0]))%180,1),MODS[j][1],MODS[j][2],round(hz(c[0],c[1]),1)])
with open(O+'ensemble_rues.csv','w',newline='') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['zone','type','largeur_m','voie','point','TEd_X','TEd_Y','altitude_m'])
    allst=[('rues larges','rue du Sepulcre deplacee',18.0,np.array(SEP)),('rues larges','rue du Patriarche deplacee',14.0,np.array([(661,1150),(661,1224),(660,1316)]))]+[('sud',k,w_,np.array(q)) for k,w_,q in keepSt]+[('decor nord',k,w_,np.array(q)) for k,w_,q in nst]+[('saint-sepulcre','impasse',3.0,np.array(imp))]
    for i,(zn,k,w_,q) in enumerate(allst,1):
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.unique(np.r_[np.arange(0,d[-1],6.0),d[-1]])
        for j,s_ in enumerate(t,1):
            x=np.interp(s_,d,q[:,0]); y=np.interp(s_,d,q[:,1]); w.writerow([zn,k,w_,i,j,round(x,1),round(y,1),round(hz(x,y),1)])
print('talus sur la rue: ta peinture actuelle (Y 1296) X 570/590/610/630 ->',[round(hz(x,1296)) for x in (570,590,610,630)],'; rue deplacee ->',[round(hz(x,np.interp(x,Sx,Sy))) for x in (570,590,610,630)])
z=[hz(x,y) for x,y in [(452,1262),(494,1281),(560,1290),(600,1293),(640,1305),(665,1313),(700,1318),(750,1324),(800,1331),(840,1336)]]; print('altitudes le long de la rue du Sepulcre deplacee, d ouest en est:',[round(v) for v in z])
for p in ['quartier_chretien_plan_d_ensemble.png','quartier_chretien_nord_esquisse_decor.png']: shutil.copy('/mnt/user-data/outputs/'+p,O+p)
for p in ['nord3.py','ensemble.py']: shutil.copy(p,O+'scripts/'+p)

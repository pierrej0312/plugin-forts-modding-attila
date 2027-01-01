import sys,numpy as np,json,pickle,collections; sys.path.insert(0,'/tmp/rues'); from common import *
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity, STRtree
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from skimage.draw import polygon as skpoly
F=json.load(open(S+'footprints.json')); base={}
def shape(k):
    if k not in base:
        ps=[Polygon([(t[0],t[3]),(t[1],t[4]),(t[2],t[5])]) for t in F[k]['t']]; ps=[p.buffer(0.02) for p in ps if p.area>1e-4]
        base[k]=unary_union(ps).buffer(-0.02) if ps else None
    return base[k]
def place(b):
    g=shape(b[0]); a=np.radians(b[4]); c,s=np.cos(a),np.sin(a); return affinity.affine_transform(g,[c,s,-s,c,b[1],b[2]])
H=[b for b in B if 'house' in b[0] and 'fort' not in b[0]]; G=[place(b) for b in H]; n=len(G)
print('maisons posees sur toute la carte:',n,'; modeles differents:',len(set(b[0] for b in H)))
fam=collections.Counter(('hezekiah' if 'hezekiah' in b[0] else 'christian' if 'christian' in b[0] else 'dome' if 'dome_of' in b[0] else b[0].replace('crusader_jerusalem_','').rstrip('0123456789').rstrip('_')) for b in H); print('familles:',dict(fam))
A=np.array([g.area for g in G]); dims=[]
for g in G:
    r=g.minimum_rotated_rectangle; x,y=r.exterior.coords.xy; e=sorted([np.hypot(x[1]-x[0],y[1]-y[0]),np.hypot(x[2]-x[1],y[2]-y[1])]); dims.append(e)
dims=np.array(dims); hts=np.array([F[b[0]]['bbox'][4]-F[b[0]]['bbox'][1] for b in H])
q=lambda v:tuple(np.percentile(v,[10,25,50,75,90]))
print('emprise m2  p10 %.0f  q1 %.0f  med %.0f  q3 %.0f  p90 %.0f'%q(A)); print('petit cote m p10 %.1f q1 %.1f med %.1f q3 %.1f p90 %.1f'%q(dims[:,0])); print('grand cote m p10 %.1f q1 %.1f med %.1f q3 %.1f p90 %.1f'%q(dims[:,1])); print('hauteur de la collision m: p10 %.1f q1 %.1f med %.1f q3 %.1f p90 %.1f'%q(hts))
tree=STRtree(G); gap=[]; ov=[]
for i,g in enumerate(G):
    idx=[j for j in tree.query(g.buffer(40)) if j!=i]
    if not idx: gap.append(np.nan); ov.append(0); continue
    d=[g.distance(G[j]) for j in idx]; gap.append(min(d)); ov.append(max(g.intersection(G[j]).area for j in idx)/g.area)
gap=np.array(gap); ov=np.array(ov); ok=~np.isnan(gap)
print('ecart a la maison la plus proche: collees ou imbriquees (moins de 0,3 m) %.0f %% ; 0,3 a 2 m %.0f %% ; 2 a 6 m %.0f %% ; plus de 6 m %.0f %%'%tuple(100*np.mean(c) for c in (gap[ok]<0.3,(gap[ok]>=0.3)&(gap[ok]<2),(gap[ok]>=2)&(gap[ok]<6),gap[ok]>=6)))
print('maisons qui en chevauchent une autre sur plus de 10 %% de leur emprise: %.0f %% ; chevauchement median parmi elles %.0f %%'%(100*(ov>0.1).mean(),100*np.median(ov[ov>0.1])))
# clusters = built blocks
U=unary_union([g.buffer(1.5) for g in G]); cl=list(U.geoms) if U.geom_type=='MultiPolygon' else [U]; ct=STRtree(cl); memb=collections.defaultdict(list)
for i,g in enumerate(G):
    for j in ct.query(g.centroid):
        if cl[j].contains(g.centroid): memb[j].append(i); break
sz=np.array([len(v) for v in memb.values()]); print('paquets de maisons (ecart inferieur a 3 m): %d ; maisons par paquet: med %d, q3 %d, max %d ; maisons isolees %d'%(len(sz),np.median(sz),np.percentile(sz,75),sz.max(),(sz==1).sum()))
rows=[]
for j,v in memb.items():
    if len(v)<4: continue
    u=unary_union([G[i] for i in v]); r=u.minimum_rotated_rectangle; x,y=r.exterior.coords.xy; e=sorted([np.hypot(x[1]-x[0],y[1]-y[0]),np.hypot(x[2]-x[1],y[2]-y[1])])
    ang=np.array([H[i][4] for i in v])%90; ang=np.minimum((ang-np.median(ang))%90,90-(ang-np.median(ang))%90)
    rows.append((len(v),e[0],e[1],u.area/u.convex_hull.area,len(set(H[i][0] for i in v))/len(v),np.median(ang),(ang<5).mean()))
R=np.array(rows); print('paquets de 4 maisons et plus: %d'%len(R))
print('  largeur du paquet m: q1 %.0f med %.0f q3 %.0f ; longueur m: q1 %.0f med %.0f q3 %.0f'%(*np.percentile(R[:,1],[25,50,75]),*np.percentile(R[:,2],[25,50,75])))
print('  part du contour convexe occupee par les maisons: med %.0f %%'%(100*np.median(R[:,3]))); print('  modeles differents / maisons du paquet: med %.2f'%np.median(R[:,4])); print('  ecart d angle median entre maisons d un paquet: %.1f deg ; part des maisons a moins de 5 deg de l angle du paquet: %.0f %%'%(np.median(R[:,5]),100*np.median(R[:,6])))
pickle.dump((H,G),open('houses.pkl','wb'))
# passages: free space between obstacles, 0.5 m raster, in the walled city only where houses are close
OBS=[place(b) for b in B if ('house' in b[0] or 'church' in b[0] or 'holy-sep' in b[0] or 'simple-wall' in b[0] or 'platform_wall' in b[0] or 'high_fence' in b[0] or 'market_end' in b[0] or 'market_dome' in b[0]) and 'fort' not in b[0]]
x0,y0,x1,y1=380,650,1340,1600; r=0.5; Wd=int((x1-x0)/r); Hd=int((y1-y0)/r); occ=np.zeros((Hd,Wd),bool); hou=np.zeros((Hd,Wd),bool)
def rast(g,m):
    for p in ([g] if g.geom_type=='Polygon' else list(g.geoms)):
        xs,ys=np.array(p.exterior.coords).T; rr,cc=skpoly((ys-y0)/r,(xs-x0)/r,m.shape); m[rr,cc]=True
for g in OBS: rast(g,occ)
for g in G: rast(g,hou)
near=ndi.distance_transform_edt(~hou)*r<12; fr=~occ; dt=ndi.distance_transform_edt(fr)*r; sk=skeletonize(fr&near)&near; w=2*dt[sk]; w=w[(w>0.8)]
print('passages entre batiments et murs, a moins de 12 m d une maison (%.0f m d axe mesures):'%(len(w)*r*1.1))
for a,b_ in ((0,2),(2,4),(4,6),(6,10),(10,16),(16,99)): print('   %2d a %2d m : %.0f %%'%(a,b_,100*((w>=a)&(w<b_)).mean()))
print('   mediane %.1f m ; quartiles %.1f / %.1f'%(np.median(w),*np.percentile(w,[25,75])))
# courts: free pockets closed when gaps under 3 m are sealed
closed=ndi.binary_dilation(occ,iterations=3); lab,nl=ndi.label(~closed); big=np.bincount(lab.ravel()); out=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))
ca=[(big[i]*r*r) for i in range(1,nl+1) if i not in out and big[i]*r*r>=9]; ca=np.array(ca)
# pocket area is shrunk by the 1.5 m seal on every side; report as is
print('cours fermees (poches libres une fois bouches les passages de moins de 3 m): %d ; surface libre au centre med %.0f m2 (q1 %.0f, q3 %.0f)'%(len(ca),np.median(ca),*np.percentile(ca,[25,75])))
np.save('occ.npy',occ)

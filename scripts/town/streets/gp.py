import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
segs=pickle.load(open('segs.pkl','rb')); blocs=pickle.load(open('blocs.pkl','rb'))
disp=unary_union([g for k,c,g in blocs if 'display' in k]); gard=None
_,_,nmd=pickle.load(open('nord4.pkl','rb')); from shapely.geometry import Polygon
mods=unary_union([Polygon(c) for j,c,t in nmd])
for i in (65,71,87,93,96,98):
    g=warp(np.asarray(segs[i][0],float))
    ins=[disp.contains(Point(p)) for p in g]; d=[disp.distance(Point(p)) for p in g]; mm=[mods.distance(Point(p)) for p in g]
    print(i,'(%.0f;%.0f)->(%.0f;%.0f) %d pts ; dans l emprise du rempart display: %d %% ; distance au rempart min %.0f max %.0f m ; distance mini a un module nord %.0f m'%(*g[0],*g[-1],len(g),100*np.mean(ins),min(d),max(d),min(mm)))
# which side of the wall: sample free mask
free=np.load('free.npy') if True else None
print(free.shape)
for p in [(664,1416),(665,1408),(668,1406),(674,1400),(680,1395),(682,1390),(682,1386),(680,1375)]:
    r,c=cell(np.array([p],float)); print(p,'libre' if free[r[0],c[0]] else 'non libre','peint' if clean[r[0],c[0]] else '', 'rempart a %.0f m'%disp.distance(Point(p)))

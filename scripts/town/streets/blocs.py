import sys,numpy as np,json,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
F=json.load(open(S+'footprints.json')); base={}
def shape(k):
    if k not in base:
        ps=[]
        for t in F[k]['t']:
            p=Polygon([(t[0],t[3]),(t[1],t[4]),(t[2],t[5])])
            if p.area>1e-4: ps.append(p.buffer(0.02))
        base[k]=unary_union(ps).buffer(-0.02) if ps else None
    return base[k]
def cat(k):
    if 'fort' in k: return 'rempart'
    if 'arcade' in k or 'market' in k or 'colonnade' in k: return 'marche'
    if 'holy-sep' in k or 'church' in k or 'dome_of_the_rock' in k and 'house' not in k or 'minaret' in k: return 'monument'
    if 'house' in k: return 'maison'
    if 'market' in k or 'arcade' in k or 'colonnade' in k: return 'marche'
    if any(s in k for s in ('platform_','simple-wall','high_fence','lowfence','stairs','ruin_','road_')): return 'mur'
    if any(s in k for s in ('rock','cliff')): return 'rocher'
    return 'objet'
out=[]
for b in B:
    if not (300<b[1]<1000 and 880<b[2]<1640): continue
    g=shape(b[0])
    if g is None or g.is_empty: continue
    a=np.radians(b[4]); c,s=np.cos(a),np.sin(a)
    g2=affinity.affine_transform(g,[c,s,-s,c,b[1],b[2]])       # X = x cos a + z sin a + X0 ; Y = -x sin a + z cos a + Y0
    out.append((b[0],cat(b[0]),g2))
pickle.dump(out,open('blocs.pkl','wb')); import collections; print(len(out),collections.Counter(o[1] for o in out))
ar=collections.defaultdict(list)
for k,c,g in out: ar[c].append(g.area)
for c,v in ar.items(): print(c,'surface mediane %.0f m2'%np.median(v))

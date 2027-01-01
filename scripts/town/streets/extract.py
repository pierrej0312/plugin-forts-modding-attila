import sys,numpy as np; sys.path.insert(0,'/tmp/rues'); from common import *
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, remove_small_objects
from skimage.draw import polygon as skpoly
import networkx as nx
im=np.array(Image.open(S+'carte_quartiers.jpg').convert('L')).astype(float); K=4
poly=np.array([(262,632),(264,440),(421,306),(520,255),(600,225),(604,425),(632,628)],float)
mask=np.zeros(im.shape,bool); rr,cc=skpoly(poly[:,1],poly[:,0],im.shape); mask[rr,cc]=True
big=np.array(Image.fromarray(im.astype(np.uint8)).resize((im.shape[1]*K,im.shape[0]*K),Image.LANCZOS)).astype(float); mb=np.array(Image.fromarray(mask).resize((im.shape[1]*K,im.shape[0]*K),Image.NEAREST))
light=(ndi.gaussian_filter(big,1.2)>178)&mb; light=remove_small_objects(light,max_size=80); dt=ndi.distance_transform_edt(light)
sk=skeletonize(light)&(dt<9)
# graph of skeleton pixels -> branches between junctions/ends
ys,xs=np.where(sk); idx={(y,x):i for i,(y,x) in enumerate(zip(ys,xs))}; G=nx.Graph()
for (y,x),i in idx.items():
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if (dy or dx) and (y+dy,x+dx) in idx: G.add_edge(i,idx[(y+dy,x+dx)])
deg=dict(G.degree()); nodes=[n for n in G if deg[n]!=2]; H=G.copy(); H.remove_nodes_from([n for n in G if deg[n]>2])
segs=[]
for comp in nx.connected_components(H):
    if len(comp)<10: continue
    sub=H.subgraph(comp); ends=[n for n in sub if sub.degree(n)<=1]
    if len(ends)<2: continue
    path=nx.shortest_path(sub,ends[0],ends[1]); pts=np.array([(xs[i]/K,ys[i]/K) for i in path]); 
    touch=sum(1 for e in (ends[0],ends[1]) if any(deg[m]>2 for m in G.neighbors(e)))
    segs.append((pts,touch,float(np.median([dt[ys[i],xs[i]] for i in path]))/K*2))
print(len(segs),'troncons bruts')
pickle.dump(segs,open('/tmp/rues/segs.pkl','wb'))

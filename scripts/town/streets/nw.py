import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Point
from shapely.ops import unary_union
im=Image.open(S+'carte_quartiers.jpg').convert('RGB'); print(im.size)
segs=pickle.load(open('segs.pkl','rb')); blocs=pickle.load(open('blocs.pkl','rb'))
ram=unary_union([p for k,c,p in blocs if c=='rempart' and p.centroid.y>1290 and p.centroid.x<830])
sel=[]
for i,(pts,t,w) in enumerate(segs):
    g=warp(np.asarray(pts,float)); 
    if len(g)<4: continue
    d=np.array([ram.distance(Point(p)) for p in g[::3]]); m=(g[::3,0]>440)&(g[::3,0]<830)&(g[::3,1]>1290)
    if m.sum()>3 and (d[m]<22).mean()>0.6: sel.append(i); P=np.asarray(pts,float); print(i,'px (%.0f;%.0f)->(%.0f;%.0f) L=%d px ; TEd (%.0f;%.0f)->(%.0f;%.0f) ; distance mediane au rempart %.0f m ; largeur claire %.1f m'%(*P[0],*P[-1],len(P)/4,*g[0],*g[-1],np.median(d[m]),w*1.764 if w<20 else w))
allp=np.vstack([np.asarray(segs[i][0],float) for i in sel]); x0,x1,y0,y1=allp[:,0].min()-40,allp[:,0].max()+40,allp[:,1].min()-40,allp[:,1].max()+40
print('fenetre px',x0,x1,y0,y1)
fig,axs=plt.subplots(1,2,figsize=(22,11),dpi=100)
for ax,ov in zip(axs,(False,True)):
    ax.imshow(im); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0)
    if ov:
        for i,(pts,t,w) in enumerate(segs):
            P=np.asarray(pts,float); ax.plot(P[:,0],P[:,1],color='red' if i in sel else 'deepskyblue',lw=2.5 if i in sel else 1.2)
            if i in sel: ax.text(*P[len(P)//2],str(i),color='yellow',fontsize=11,weight='bold',bbox=dict(fc='k',pad=1))
    ax.set_title('plan seul' if not ov else 'squelette extrait: rouge = voies le long du rempart nord')
plt.savefig('nw.png',bbox_inches='tight')

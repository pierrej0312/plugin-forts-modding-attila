import pickle, numpy as np, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D=pickle.load(open('/tmp/audit_j.pkl','rb')); H=D['H']; OWN=D['OWN']; names=D['names']; X0,Z0,S=D['geo']; SEC=D['SEC']
cm=plt.get_cmap('tab20'); col={k:cm(i%20) for i,k in enumerate(names)}
def zone(name,x0,x1,z0,z1,ys=(8.0,),size=16):
    for y in ys:
        fig,ax=plt.subplots(figsize=(size,size*(z1-z0)/(x1-x0)))
        i0,i1=int((x0-X0)/S),int((x1-X0)/S); j0,j1=int((z0-Z0)/S),int((z1-Z0)/S)
        h=np.clip(H[j0:j1,i0:i1],13.5,17.5).copy(); h[H[j0:j1,i0:i1]<13.5]=np.nan
        ax.imshow(h,origin='lower',extent=(x0,x1,z0,z1),cmap='viridis',vmin=14.6,vmax=16.9,alpha=.55)
        for k in names:
            segs=[s for s in SEC.get((k,y),[]) if x0-2<s[0][0]<x1+2 and z0-2<s[0][1]<z1+2]
            if segs:
                ax.add_collection(LineCollection(segs,colors=[col[k]],linewidths=2.2)); m=np.mean([s[0] for s in segs],axis=0); ax.text(m[0],m[1],k,fontsize=13,weight='bold',color='k',bbox=dict(fc='w',alpha=.6,lw=0))
        ax.set_xlim(x0,x1); ax.set_ylim(z0,z1); ax.set_aspect('equal'); ax.grid(True,lw=.3); ax.set_title(f'{name}: section at {y} m (lines, one colour per building) over the height map (13.5..17.5 m; white = lower)')
        fig.savefig(f'/tmp/zone_{name}_{y}.png',dpi=60,bbox_inches='tight'); plt.close(fig)
Z=dict(A=(64,94,-22,12),B=(-12,26,-24,24),C=(-2,30,-100,-62),E=(0,24,-44,-14))
for n in sys.argv[1:]:
    nm,ys=n.split(':'); zone(nm,*Z[nm],ys=[float(t) for t in ys.split(',')])

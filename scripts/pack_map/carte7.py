import sys,os; sys.path.insert(0,os.path.expanduser('~')); from geo7 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
X0,X1,Z0,Z1=[float(a) for a in sys.argv[1:5]]; out=sys.argv[5]
fig,ax=plt.subplots(figsize=(13,13*(Z1-Z0)/(X1-X0)),dpi=110)
xs=np.arange(int(X0),int(X1)+1); zs=np.arange(int(Z0),int(Z1)+1); img=np.array([[H[1024-z,x] for x in xs] for z in zs])
ax.imshow(img,extent=(xs[0]-.5,xs[-1]+.5,zs[-1]+.5,zs[0]-.5),cmap='gray',alpha=.55,vmin=180,vmax=235)
for r in O['non_terrain_outlines.xml']: ax.add_patch(Polygon(r,closed=True,fc=(1,0,0,.22),ec='red',lw=.8))
for k,d in B:
    x,y,z=pos(d)
    if not (X0-15<x<X1+15 and Z0-15<z<Z1+15): continue
    kit=k.startswith('crusader_jerusalem_fort')
    for h in hards(k,d): ax.add_patch(Polygon([(p[0],p[2]) for p in h],closed=True,fc=(0,0,.8,.28) if kit else (.3,.3,.3,.35),ec='navy' if kit else '#444',lw=.8))
    if kit:
        for p,fl in plats(k,d): ax.add_patch(Polygon([(q[0],q[2]) for q in p],closed=True,fill=False,ec='green' if fl[1] else 'orange',lw=.5))
        if 'bridging' not in k and X0<x<X1 and Z0<z<Z1: ax.text(x,z,short(k),fontsize=6.5,ha='center')
ax.set_xlim(X0,X1); ax.set_ylim(Z1,Z0); ax.set_xlabel('x TEd'); ax.set_ylabel('z TEd'); ax.set_title('jerusalem_test7 : contours durs (bleu = kit, gris = autres), plateformes (vert = sol, orange = normales), rouge = zones interdites')
plt.tight_layout(); plt.savefig(out); print('ok',out)

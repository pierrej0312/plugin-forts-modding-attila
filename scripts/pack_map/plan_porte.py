import sys,os,re,math; sys.path.insert(0,os.path.expanduser('~')); import geo7 as G
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np
T=open(os.path.expanduser('~/mnt/assembly_kit/working_data/terrain/tiles/battle/assembly_kit/jerusalem/battlefield/building_list.xml'),encoding='utf-8',errors='replace').read()
B=[(m.group(1),dict(re.findall(r"(\w+)='([^']+)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",T)]
def mk(x,z,deg,y=230.0): 
    a=math.radians(deg)/2; return dict(position_x=str(x),position_y=str(y),position_z=str(z),orientation_i='0',orientation_j=str(math.sin(a)),orientation_k='0',orientation_w=str(math.cos(a)))
GW='crusader_jerusalem_fort_gateway'
# sens : ou va le -z local (face exterieure) et le +x local, pour 135 et -45
for deg in (135,-45,45):
    d=mk(0,0,deg); o=G.pt(d,(0,0,-10)); x=G.pt(d,(10,0,0)); print('rot',deg,'face exterieure (-z) vers tuile (%.1f ; %.1f)'%(o[0],o[2]),'| +x local vers (%.1f ; %.1f)'%(x[0],x[2]))
C=(238.80,492.71); P1=(247.83,483.24)
u=((P1[0]-C[0]),(P1[1]-C[1])); L=math.hypot(*u); u=(u[0]/L,u[1]/L); print('distance coin t6 -> bout du mur a escalier : %.1f m ; direction (%.3f ; %.3f)'%(L*2,u[0],u[1]))
out={}
a=(math.sqrt(.5),math.sqrt(.5)); n=(-math.sqrt(.5),math.sqrt(.5))
t6=[G.hards(k,d) for k,d in B if k.endswith('citadelle_t6')][0][0]; t6p=[(p[0],p[2]) for p in t6]
def gate(s):   # s = distance (m) du bout SO de la porte a la ligne de talus du mur a escalier
    t=(s-10)/2; px=P1[0]+a[0]*1.0+n[0]*t; pz=P1[1]+a[1]*1.0+n[1]*t; d=mk(px,pz,135); return d,[[(p[0],p[2]) for p in h] for h in G.hards(GW,d)]
def overlap(polys):
    c=0; 
    for h in polys:
        xs=[p[0] for p in h]; zs=[p[1] for p in h]
        for x in np.arange(min(xs),max(xs),0.1):
            for z in np.arange(min(zs),max(zs),0.1):
                if G.inside(x,z,h) and G.inside(x,z,t6p): c+=1
    return c*0.04   # m2 (0.1 tuile = 0.2 m)
for s in (20,21,22,23,24,25,26,26.2,27,28):
    d,pl=gate(s); print('bout SO a %.1f m du mur : centre porte (%.2f ; %.2f), recouvrement avec t6 %.1f m2'%(s,float(d['position_x']),float(d['position_z']),overlap(pl)))
if len(sys.argv)>1:
    s=float(sys.argv[1]); d,pl=gate(s)
    fig,ax=plt.subplots(figsize=(11,11),dpi=110); X0,X1,Z0,Z1=226,268,466,508
    xs=np.arange(X0,X1+1); zs=np.arange(Z0,Z1+1); img=np.array([[G.H[1024-z,x] for x in xs] for z in zs]); ax.imshow(img,extent=(X0-.5,X1+.5,Z1+.5,Z0-.5),cmap='gray',alpha=.5,vmin=195,vmax=235)
    for k,dd in B:
        x,y,z=G.pos(dd)
        if not (X0-15<x<X1+15 and Z0-15<z<Z1+15): continue
        kit=k.startswith('crusader_jerusalem_fort'); old=(k==GW and abs(x-255)<1 and abs(z-489)<1); jo=('angled_joiner' in k and abs(x-255)<1)
        for h in G.hards(k,dd): ax.add_patch(Polygon([(p[0],p[2]) for p in h],closed=True,fc=(1,.6,0,.35) if (old or jo) else ((0,0,.8,.25) if kit else (.3,.3,.3,.3)),ec='darkorange' if (old or jo) else ('navy' if kit else '#555'),lw=1))
        if kit and 'bridging' not in k and X0<x<X1 and Z0<z<Z1: ax.text(x,z,G.short(k),fontsize=7,ha='center')
    for h in pl: ax.add_patch(Polygon(h,closed=True,fc=(0,.7,0,.45),ec='green',lw=1.5))
    # bloc de coin : de la ligne de talus du mur (along 10) sur l epaisseur de la porte (z -2..10.5), longueur s-20
    c0=P1; e=(s-20)/2; w=12.5/2
    cor=[c0,(c0[0]+a[0]*w,c0[1]+a[1]*w),(c0[0]+a[0]*w+n[0]*e,c0[1]+a[1]*w+n[1]*e),(c0[0]+n[0]*e,c0[1]+n[1]*e)]
    ax.add_patch(Polygon(cor,closed=True,fc=(.8,0,.8,.45),ec='purple',lw=1.5))
    ax.text(float(d['position_x']),float(d['position_z']),'porte\ntournee',color='darkgreen',fontsize=9,ha='center',weight='bold'); ax.text(sum(p[0] for p in cor)/4,sum(p[1] for p in cor)/4,'coin',color='purple',fontsize=9,ha='center',weight='bold')
    ax.set_xlim(X0,X1); ax.set_ylim(Z1,Z0); ax.set_xlabel('x TEd'); ax.set_ylabel('z TEd'); ax.set_title('Proposition : porte tournee de +90 degres (vert), bloc de coin (violet) ; orange = porte et joiner actuels')
    plt.tight_layout(); plt.savefig(sys.argv[2]); print('ok', 'coin: longueur %.1f m x 12.5 m'%(s-20), [(round(p[0],2),round(p[1],2)) for p in cor])
    for xl in (-10,-5,0,5,10):
        for zl in (-6,0,10.5):
            p=G.pt(d,(xl,0,zl)); print('   terrain sous la porte x %d z %.1f : %+.1f m'%(xl,zl,G.terrain(p[0],p[2])-230))

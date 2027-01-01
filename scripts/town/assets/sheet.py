import pickle,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
M=pickle.load(open('mesh.pkl','rb')); names=sorted(k for k in M if M[k][1] is not None and len(M[k][1])>0)
def polys(pi):
    out=[];cur=[]
    for i in pi:
        if i<0: cur.append(-i-1); out.append(cur); cur=[]
        else: cur.append(i)
    return out
L=np.array([0.5,0.7,0.5]); L/=np.linalg.norm(L)
def draw(ax,w,pi,view):
    # view: 'f' front (x right, y up, look along -z) ; 'i' iso
    if view=='i':
        a=np.radians(35); b=np.radians(22); Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); Rx=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); p=w@Ry.T@Rx.T
    else: p=w
    P=[];C=[];Z=[]
    for f in polys(pi):
        if len(f)<3: continue
        q=p[f]; n=np.cross(q[1]-q[0],q[2]-q[0]); nn=np.linalg.norm(n)
        if nn<1e-9: continue
        sh=0.35+0.65*abs(n@L)/nn; P.append(q[:,:2]); C.append((0.85*sh,0.78*sh,0.62*sh)); Z.append(q[:,2].mean())
    o=np.argsort(Z); ax.add_collection(PolyCollection([P[i] for i in o],facecolors=[C[i] for i in o],edgecolors=(0,0,0,0.35),linewidths=0.25))
    mn=p[:,:2].min(0); mx=p[:,:2].max(0); c=(mn+mx)/2; r=max((mx-mn).max()/2*1.08,0.3); ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_aspect('equal'); ax.axis('off')
per=40
for s in range(0,len(names),per):
    part=names[s:s+per]; fig,axs=plt.subplots(8,10,figsize=(24,21),dpi=85)
    for k in range(40):
        a1=axs[(k//5),(k%5)*2]; a2=axs[(k//5),(k%5)*2+1]
        if k>=len(part): a1.axis('off'); a2.axis('off'); continue
        nm=part[k]; w,pi=M[nm]; draw(a1,w,pi,'f'); draw(a2,w,pi,'i'); sz=w.max(0)-w.min(0)
        a1.set_title('%d  %s'%(s+k+1,nm),fontsize=8,loc='left'); a2.set_title('L %.2f  H %.2f  P %.2f'%(sz[0],sz[1],sz[2]),fontsize=8,color='#1565c0')
    fig.suptitle('assets_christian_quarter.fbx — planche %d : vue de face et vue de trois quarts, dimensions en mètres (largeur, hauteur, profondeur)'%(s//per+1),fontsize=13)
    plt.tight_layout(rect=(0,0,1,0.975)); plt.savefig('/mnt/user-data/outputs/assets_christian_quarter/assets_christian_quarter_planche_%d.png'%(s//per+1)); plt.close()
print(len(names))

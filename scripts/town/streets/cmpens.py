exec(open('/tmp/rues/ensemble.py').read())
import matplotlib.lines as ml
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
segs=pickle.load(open('/tmp/rues/segs.pkl','rb'))
def dens(l,step=1.0):
    l=np.asarray(l,float); d=np.hypot(*np.diff(l,axis=0).T); s=np.r_[0,np.cumsum(d)]
    if s[-1]<step: return l
    t=np.arange(0,s[-1],step); return np.c_[np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1])]
RP=[]
for pts,t,w in segs:
    g=warp(np.asarray(pts,float)); ax.plot(g[:,0],g[:,1],color='k',lw=1.8,ls=(0,(4,2)),zorder=30)
    if len(g)>2: RP.append(dens(g))
RP=np.vstack(RP)
lanes=[np.asarray(s[2],float) for s in keepSt]+[np.asarray(s[2],float) for s in nst]+[np.asarray(imp,float)]
EP=np.vstack([dens(l) for l in lanes if len(l)>1])
wide=keep_paint|N2; r,c=cell(RP); sy=np.interp(RP[:,0],S_[:,0],S_[:,1]); xw=XW[r,c]
inq=(RP[:,0]>440)&(RP[:,0]<xw-1)&(RP[:,1]>1120)&(RP[:,1]<1530)
sect={'sud jouable':inq&(RP[:,1]<sy-9)&(RP[:,0]<653),'autour du Saint-Sepulcre':inq&(RP[:,1]<sy-9)&(RP[:,0]>=653)&(RP[:,0]<845),'decor nord':inq&(RP[:,1]>sy+9)}
onw=ndi.binary_dilation(wide,iterations=3)[r,c]; d=cKDTree(EP).query(RP)[0]
for k,m in sect.items():
    L=m.sum(); 
    if L==0: continue
    print('%s: %d m de rues reelles ; %d %% sur une rue large de l esquisse ; %d %% a moins de 10 m d une ruelle de l esquisse ; %d %% sans equivalent a 10 m'%(k,L,100*(onw&m).sum()/L,100*((~onw)&(d<10)&m).sum()/L,100*((~onw)&(d>=10)&m).sum()/L))
    mm=m&~onw&(d>=10); ax.scatter(RP[mm,0],RP[mm,1],s=14,color='#ffd000',edgecolor='k',lw=.2,zorder=31)
leg=ax.get_legend(); hh=list(leg.legend_handles)+[ml.Line2D([],[],color='k',lw=1.8,ls=(0,(4,2)),label='rues du plan réel (report approximatif)'),ml.Line2D([],[],marker='o',ls='',color='#ffd000',mec='k',label='rue réelle sans équivalent à 10 m')]
ax.legend(handles=hh,loc='upper left',fontsize=10,framealpha=0.96)
ax.set_title('Quartier chrétien : esquisses comparées aux rues du plan réel. Report par interprétation, rien n\'est testé en jeu.',fontsize=13)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_ensemble_compare_au_reel.png',bbox_inches='tight')

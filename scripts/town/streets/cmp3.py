import sys,numpy as np,pickle
src=open('mix3.py').read().split("# ---- 1 m working grid")[0]
exec(src)
segs=pickle.load(open('segs.pkl','rb')); st,co,pl=pickle.load(open('mix3.pkl','rb'))
zone=Q&(X2>=440)&(X2<653)&(Y2>1120)&(Y2<_yc-9)          # south blocks, wide streets included
print('zone sud: %.2f ha, dont rues larges peintes %.2f ha'%(zone.sum()*4/1e4,(zone&clean).sum()*4/1e4))
from scipy.spatial import cKDTree
def dens(l,step=1.0):
    l=np.asarray(l,float); d=np.hypot(*np.diff(l,axis=0).T); s=np.r_[0,np.cumsum(d)]
    if s[-1]<step: return l
    t=np.arange(0,s[-1],step); return np.c_[np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1])]
def inz(p): r,c=cell(p); return zone[r,c]
# real network, warped
RP=[]; RA=[]
for pts,touch,w in segs:
    g=dens(warp(np.asarray(pts,float)))
    if len(g)<3: continue
    k=inz(g); a=np.degrees(np.arctan2(*np.gradient(g,axis=0)[:,::-1].T))%180
    RP.append(g[k]); RA.append(a[k])
RP=np.vstack(RP); RA=np.concatenate(RA); Lr=len(RP)
r,c=cell(RP); onw=ndi.binary_dilation(clean|old,iterations=3)[r,c]
print('plan reel dans la zone: %d m de rues, %.0f m/ha ; dont %d m sur ou a moins de 6 m d une rue large, %d m de ruelles hors rues larges'%(Lr,Lr/(zone.sum()*4/1e4),onw.sum(),(~onw).sum()))
# esquisse lanes
EP=[];EA=[];EK=[]
for kind,w,p in st:
    g=dens(p); k=inz(g); a=np.degrees(np.arctan2(*np.gradient(g,axis=0)[:,::-1].T))%180
    EP.append(g[k]);EA.append(a[k]);EK+= [kind]*int(k.sum())
EP=np.vstack(EP);EA=np.concatenate(EA);EK=np.array(EK)
# wide street centrelines: skeleton of clean in zone
from skimage.morphology import skeletonize
sk=skeletonize(clean)&zone; Lw=sk.sum()*2*1.12
print('esquisse dans la zone: %d m de ruelles et axes (%s) + environ %d m de rues larges (squelette) = %.0f m/ha ; plan reel %.0f m/ha'%(len(EP),', '.join('%s %d'%(k,(EK==k).sum()) for k in sorted(set(EK))),Lw,(len(EP)+Lw)/(zone.sum()*4/1e4),Lr/(zone.sum()*4/1e4)))
# matching
yy_,xx_=np.nonzero(clean&ndi.binary_dilation(zone,iterations=5)); WP=np.c_[xx_*2-256.0+1,yy_*2-256.0+1]
allE=cKDTree(np.vstack([EP,WP])); tl=cKDTree(EP); tr=cKDTree(RP)
for D in (6,10):
    print('a %d m pres: %d %% du reel suivi par une voie de l esquisse (rue large ou ruelle) ; %d %% des ruelles reelles hors rues larges suivies par une ruelle de l esquisse ; %d %% des ruelles de l esquisse sur une rue reelle'%(D,100*(allE.query(RP)[0]<D).mean(),100*(tl.query(RP[~onw])[0]<D).mean() if (~onw).sum() else 0,100*(tr.query(EP)[0]<D).mean()))
def ori(a): 
    ew=((a<25)|(a>155)).mean(); ns=((a>65)&(a<115)).mean(); return 100*ew,100*ns,100*(1-ew-ns)
print('orientation reel hors rues larges: est-ouest %d %%, nord-sud %d %%, biais %d %%'%ori(RA[~onw])); print('orientation ruelles esquisse: est-ouest %d %%, nord-sud %d %%, biais %d %%'%ori(EA))
# distance to nearest street
def far(pts_mask_extra):
    m=np.zeros(clean.shape,bool); r,c=cell(pts_mask_extra); m[r,c]=True; d=ndi.distance_transform_edt(~(m|clean))*2; g=zone&~clean; return 100*(d[g]>10.6).mean(),100*(d[g]>20).mean(),np.percentile(d[g],90)
print('sol hors rues larges a plus de 10,6 m / 20 m d une voie ; 9e decile: reel %d %% / %d %% / %.0f m ; esquisse %d %% / %d %% / %.0f m'%(far(RP)+far(EP)))
# lane segments of the real plan not followed
miss=RP[~onw][tl.query(RP[~onw])[0]>=10]; lab=cKDTree(miss).query_ball_point(miss,3) if len(miss) else []
pickle.dump((RP,onw,EP,miss),open('cmp3.pkl','wb'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(15,12),dpi=110)
ax.imshow(np.ma.masked_where(~clean,np.ones(clean.shape)),extent=(-256,2304,-256,2304),origin='lower',cmap='Greys',vmin=0,vmax=2.6,zorder=0)
for j,cc in pl: ax.fill(*np.array(cc).T,fc='#e3b58f',ec='#8a5a3a',lw=.5,zorder=2)
COL={'axe':'#1f6fd0','reel':'#0aa39a','ruelle':'#d21a1a','impasse':'#8e24aa'}
for kind,w,p in st: p=np.array(p); ax.plot(p[:,0],p[:,1],color=COL.get(kind,'k'),lw=3 if kind!='axe' else 5,solid_capstyle='butt',zorder=3)
allR=[]
for pts,touch,w in segs:
    g=warp(np.asarray(pts,float)); ax.plot(g[:,0],g[:,1],color='k',lw=2.2,ls=(0,(4,2)),zorder=5)
ax.scatter(miss[:,0],miss[:,1],s=26,color='#ffd000',edgecolor='k',lw=.3,zorder=6)
import matplotlib.lines as ml
h=[ml.Line2D([],[],color='k',lw=2.2,ls=(0,(4,2)),label='rues du plan réel reportées sur ta carte'),ml.Line2D([],[],marker='o',ls='',color='#ffd000',mec='k',label='ruelle réelle sans équivalent à moins de 10 m dans l\'esquisse'),ml.Line2D([],[],color='#1f6fd0',lw=5,label='axes secondaires de l\'esquisse'),ml.Line2D([],[],color='#d21a1a',lw=3,label='ruelles de niveau'),ml.Line2D([],[],color='#0aa39a',lw=3,label='ruelle reprise du plan réel'),ml.Line2D([],[],color='#8e24aa',lw=3,label='impasses'),plt.Rectangle((0,0),1,1,fc='#bdbdbd',label='rues larges (les tiennes et les deux déplacées)'),plt.Rectangle((0,0),1,1,fc='#e3b58f',ec='#8a5a3a',label='modules de l\'esquisse')]
ax.legend(handles=h,loc='upper center',bbox_to_anchor=(0.5,-0.05),ncol=3,fontsize=9)
ax.set_xlim(430,680); ax.set_ylim(1110,1320); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.set_xlabel('TEd X (m)'); ax.set_ylabel('TEd Y (m)')
ax.set_title('Îlots du sud : esquisse comparée aux rues du plan réel (report par interprétation, non testé en jeu)',fontsize=12)
plt.savefig('/mnt/user-data/outputs/quartier_chretien_sud_compare_au_reel.png',bbox_inches='tight')

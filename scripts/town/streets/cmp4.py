import sys,numpy as np,pickle
src=open('mix3.py').read().split("# ---- 1 m working grid")[0]
exec(src)
from scipy.spatial import cKDTree
RP,onw,EP,miss=pickle.load(open('cmp3.pkl','rb')); st,co,pl=pickle.load(open('mix3.pkl','rb'))
zone=Q&(X2>=440)&(X2<653)&(Y2>1120)&(Y2<_yc-9)
r,c=cell(RP); oldb=ndi.binary_dilation(old,iterations=3)[r,c]; wide=ndi.binary_dilation(clean,iterations=3)[r,c]
lane=~wide&~oldb; ha=zone.sum()*4/1e4; hb=(zone&~clean).sum()*4/1e4
print('reel dans la zone: %d m ; sur rue large actuelle %d m ; sur l ancienne rue du Sepulcre peinte %d m ; ruelles %d m'%(len(RP),(wide&~oldb).sum(),oldb.sum(),lane.sum()))
print('ruelles par hectare de terrain hors rues larges (%.2f ha): reel %.0f m/ha ; esquisse %.0f m/ha'%(hb,lane.sum()/hb,len(EP)/hb))
tl=cKDTree(EP); tr=cKDTree(RP[lane])
for D in (6,10): print('a %d m: %d %% des ruelles reelles suivies par une ruelle de l esquisse ; %d %% des ruelles de l esquisse sur une ruelle reelle'%(D,100*(tl.query(RP[lane])[0]<D).mean(),100*(tr.query(EP)[0]<D).mean()))
def far(P):
    m=np.zeros(clean.shape,bool); r,c=cell(P); m[r,c]=True; d=ndi.distance_transform_edt(~(m|clean))*2; g=zone&~clean; return 100*(d[g]>10.6).mean(),100*(d[g]>20).mean(),np.percentile(d[g],90)
print('sol a plus de 10,6 m / 20 m d une voie ; 9e decile: reel %d %% / %d %% / %.0f m ; esquisse %d %% / %d %% / %.0f m'%(far(RP[lane])+far(EP)))
# block size: connected components of ground cut by lanes
def blocks(P):
    m=np.zeros(clean.shape,bool); r,c=cell(P); m[r,c]=True; g=zone&~clean&~ndi.binary_dilation(m,iterations=1); l,n=ndi.label(g); a=np.array([ (l==i).sum()*4 for i in range(1,n+1)]); a=a[a>150]; return len(a),np.median(a),a.max()
print('paquets entre voies (plus de 150 m2): reel %d, mediane %d m2, max %d m2 ; esquisse %d, mediane %d m2, max %d m2'%(blocks(RP[lane])+blocks(EP)))

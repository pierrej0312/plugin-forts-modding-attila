import sys,numpy as np,pickle
src=open('mix7.py').read().split("# ---- your future modules")[0]
exec(src)
st,co,pl=pickle.load(open('mix7.pkl','rb')); from shapely.geometry import Polygon
U=unary_union([Polygon(c) for j,c in pl]); import collections; C=collections.Counter(); bare=[]
build=FREE&~cut
for k,w,q in st:
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if d[-1]<4: continue
    t=np.arange(0,d[-1],1.0); P=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    s=np.abs(np.gradient(gaussian_filter1d(hz(P),1.5),1.0))*100>8
    for p,n,isst in zip(P,N,s):
        if not isst: continue
        for sg in (1,-1):
            if U.intersects(LineString([p+sg*n*(w/2),p+sg*n*(w/2+3.0)])): C['maison']+=1; continue
            # why not: sample a 8x7 footprint centre at w/2+0.2+3.5
            c=p+sg*n*(w/2+3.7); xi,yi=int(c[0]-x0),int(c[1]-y0)
            if not(0<=xi<W and 0<=yi<Hh): C['hors fenetre']+=1; continue
            g=box(c[0]-4,c[1]-3.5,c[0]+4,c[1]+3.5); m=np.zeros_like(FREE); R(g,m)
            if (m&~FREE).sum()>0.07*m.sum(): C['hors terrain a batir (rue large peinte, batiment pose, rempart)']+=1
            elif (m&cut&FREE).sum()>0.07*m.sum(): C['autre voie ou cour de l esquisse']+=1
            elif np.ptp(Z[m])>11: C['denivele de plus de 11 m']+=1
            else: C['place libre, non remplie']+=1; bare.append((round(c[0]),round(c[1])))
for k,v in C.most_common(): print('COTE %d m : %s'%(v,k))
print(sorted(set(bare))[:40])

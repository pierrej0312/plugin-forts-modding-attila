import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from scipy.ndimage import map_coordinates, gaussian_filter1d
H=np.load(S+'H_jer_513.npy'); hz=lambda p: map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
for f in ('mix6.pkl','mix7.pkl'):
    st,co,pl=pickle.load(open(f,'rb')); U=unary_union([Polygon(c) for j,c in pl]); tot=one=two=pnt=0
    for k,w,q in st:
        q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if d[-1]<4: continue
        t=np.arange(0,d[-1],1.0); P=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
        s=np.abs(np.gradient(gaussian_filter1d(hz(P),1.5),1.0))*100>8
        for p,n,isst in zip(P,N,s):
            if not isst: continue
            a=[U.intersects(LineString([p+sg*n*(w/2),p+sg*n*(w/2+3.0)])) for sg in (1,-1)]
            pa=[]
            for sg in (1,-1):
                r,c=cell(np.array([p+sg*n*(w/2+2.0)])); pa.append(bool(clean[r[0],c[0]]))
            tot+=1; two+=all(a); one+=(sum(a)==1); pnt+=(sum(a)==1 and any(pa))
    print(f,'modules',len(pl),'; escaliers %d m : maisons des deux cotes %d m, d un seul cote %d m (dont %d m ou l autre cote est une de tes rues peintes), aucun cote %d m'%(tot,two,one,pnt,tot-two-one))

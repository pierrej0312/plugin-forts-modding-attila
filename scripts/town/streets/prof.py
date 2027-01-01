import sys,numpy as np,pickle; sys.path.insert(0,'/tmp/rues'); from common import *
from scipy.ndimage import map_coordinates
H=np.load(S+'H_jer_513.npy'); segs=pickle.load(open('segs.pkl','rb')); second,_,_=pickle.load(open('fin.pkl','rb'))
def hz(p): p=np.atleast_2d(p); return map_coordinates(H,[p[:,1]/4,p[:,0]/4],order=1,mode='nearest')
def dens(l,step=2.0):
    l=np.asarray(l,float); d=np.hypot(*np.diff(l,axis=0).T); s=np.r_[0,np.cumsum(d)]; t=np.arange(0,s[-1]+.01,step); return np.c_[np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1])]
def prof(name,q):
    q=dens(q); z=hz(q); L=(len(q)-1)*2; sl=np.abs(np.diff(z))/2*100
    print('%s: %d m, de (%.0f;%.0f) a (%.0f;%.0f), altitude %.0f -> %.0f, min %.0f max %.0f ; pente mediane %.0f %%, max %.0f %% ; %d m a plus de 8 %%, %d m a plus de 30 %%'%(name,L,*q[0],*q[-1],z[0],z[-1],z.min(),z.max(),np.median(sl),sl.max(),(sl>8).sum()*2,(sl>30).sum()*2))
    return q
for i,l in enumerate(second): print(i,np.round(np.array(l)[[0,len(l)//2,-1]]).tolist()); prof(' axe actuel %d'%i,l)
for i,(pts,t,w) in enumerate(segs):
    g=warp(np.asarray(pts,float)); 
    if len(g)<8: continue
    c=g.mean(0)
    if 590<c[0]<670 and 1215<c[1]<1250 or 605<c[0]<640 and 1110<c[1]<1185:
        print(i,'L=%d'%np.hypot(*np.diff(g,axis=0).T).sum(),np.round(g[[0,len(g)//2,-1]]).tolist()); prof(' reel %d'%i,g[::4])
print('---')
g=warp(np.asarray(segs[192][0],float)); g=g[g[:,0]<=661]; prof('reel 192 dans la zone',g[::4])
prof('ancien axe, partie ouest',[(528,1238),(599,1243)]); prof('ancien axe, partie est',[(599,1243),(668,1254)])
for y in (1250,1240,1230,1222): print('Y',y,' '.join('%d'%hz([(x,y)])[0] for x in range(520,665,10)))
print('X  ',' '.join('%d'%x for x in range(520,665,10)))
g2=warp(np.asarray(segs[238][0],float)); print(np.round(g2[::12]).tolist())
second,_,_=pickle.load(open('fin.pkl','rb')); st,co,pl=pickle.load(open('mix3.pkl','rb'))
for k,w,p in st:
    p=np.array(p); 
    if k in('ruelle','reel'): print(k,np.round(p[[0,len(p)//2,-1]]).tolist())

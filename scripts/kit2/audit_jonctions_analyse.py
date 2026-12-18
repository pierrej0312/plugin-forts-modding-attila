import pickle, numpy as np, collections, sys
D=pickle.load(open('/tmp/audit_j.pkl','rb')); H=D['H']; OWN=D['OWN']; names=D['names']; X0,Z0,S=D['geo']
NZ,NX=H.shape
# steps between owners at walkway level
st=collections.defaultdict(list)
for ax in (0,1):
    a=H if ax else H; 
    if ax==1: h1,h2,o1,o2=H[:,:-1],H[:,1:],OWN[:,:-1],OWN[:,1:]
    else: h1,h2,o1,o2=H[:-1,:],H[1:,:],OWN[:-1,:],OWN[1:,:]
    m=(o1!=o2)&(o1>=0)&(o2>=0)&(h1>14.5)&(h1<15.7)&(h2>14.5)&(h2<15.7)&(np.abs(h1-h2)>=0.04)
    for j,i in zip(*np.nonzero(m)):
        k=tuple(sorted((names[o1[j,i]],names[o2[j,i]]))); st[k].append((round(float(h1[j,i]),2),round(float(h2[j,i]),2),X0+i*S,Z0+j*S))
print('== STEPS between two buildings at walkway level (14.5..15.7 m), cells of 0.15 m')
for k,v in sorted(st.items(),key=lambda t:-len(t[1])):
    c=collections.Counter((min(a,b),max(a,b)) for a,b,_,_ in v).most_common(3); xs=[p[2] for p in v]; zs=[p[3] for p in v]
    print(k,len(v),'cells =',round(len(v)*S,1),'m | levels',c,'| x',round(min(xs),1),round(max(xs),1),'z',round(min(zs),1),round(max(zs),1))
# gaps: low cells between two high cells of different owners within R cells
R=8; gp=collections.defaultdict(list); high=(H>=14.0)
for ax in (0,1):
    for j,i in zip(*np.nonzero(~high)):
        if H[j,i]>=14: continue
        if ax==1:
            l=[(i-d) for d in range(1,R+1) if i-d>=0 and high[j,i-d]]; r=[(i+d) for d in range(1,R+1) if i+d<NX and high[j,i+d]]
            if l and r:
                a,b=OWN[j,l[0]],OWN[j,r[0]]
                if a!=b: gp[tuple(sorted((names[a],names[b])))].append((X0+i*S,Z0+j*S,float(H[j,i]),(r[0]-l[0]-1)*S))
        else:
            l=[(j-d) for d in range(1,R+1) if j-d>=0 and high[j-d,i]]; r=[(j+d) for d in range(1,R+1) if j+d<NZ and high[j+d,i]]
            if l and r:
                a,b=OWN[l[0],i],OWN[r[0],i]
                if a!=b: gp[tuple(sorted((names[a],names[b])))].append((X0+i*S,Z0+j*S,float(H[j,i]),(r[0]-l[0]-1)*S))
print('== GAPS: cells lower than 14 m between two buildings less than 1.2 m apart')
for k,v in sorted(gp.items(),key=lambda t:-len(t[1])):
    xs=[p[0] for p in v]; zs=[p[1] for p in v]; hs=[p[2] for p in v]; ws=[p[3] for p in v]
    print(k,len(v),'cells | x',round(min(xs),1),round(max(xs),1),'z',round(min(zs),1),round(max(zs),1),'| bottom',round(min(hs),1),round(float(np.median(hs)),1),'| width',round(min(ws),2),round(max(ws),2))

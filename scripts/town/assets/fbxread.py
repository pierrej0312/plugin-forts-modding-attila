import struct,zlib,sys,numpy as np,json,math,collections
f=open('/mnt/user-data/uploads/attila modding/assets_christian_quarter.fbx','rb').read()
assert f[:20]==b'Kaydara FBX Binary  ', f[:20]
ver=struct.unpack('<I',f[23:27])[0]; print('FBX',ver)
W=8 if ver>=7500 else 4; F='<Q' if W==8 else '<I'
def prop(p):
    t=f[p:p+1]; p+=1
    if t in b'YCIFDL':
        n={b'Y':2,b'C':1,b'I':4,b'F':4,b'D':8,b'L':8}[t]; v=struct.unpack({b'Y':'<h',b'C':'<b',b'I':'<i',b'F':'<f',b'D':'<d',b'L':'<q'}[t],f[p:p+n])[0]; return v,p+n
    if t in b'fdlib':
        n,enc,cl=struct.unpack('<III',f[p:p+12]); p+=12; raw=f[p:p+cl]; p+=cl
        if enc: raw=zlib.decompress(raw)
        return np.frombuffer(raw,dtype={b'f':'<f4',b'd':'<f8',b'l':'<i8',b'i':'<i4',b'b':'i1'}[t]),p
    if t in b'SR':
        n=struct.unpack('<I',f[p:p+4])[0]; p+=4; v=f[p:p+n]; return (v.decode('utf8','replace') if t==b'S' else v),p+n
    raise Exception(t)
def node(p):
    end=struct.unpack(F,f[p:p+W])[0]; np_=struct.unpack(F,f[p+W:p+2*W])[0]; nl=f[p+3*W]; name=f[p+3*W+1:p+3*W+1+nl].decode(); q=p+3*W+1+nl
    if end==0: return None,p+3*W+1
    ps=[]
    for _ in range(np_): v,q=prop(q); ps.append(v)
    ch=[]
    while q<end:
        c,q2=node(q)
        if c is None: q=q2; break
        ch.append(c); q=q2
    return (name,ps,ch),end
p=27; top=[]
while p<len(f)-200:
    n,p=node(p)
    if n is None: break
    top.append(n)
T={n[0]:n for n in top}; print([n[0] for n in top])
objs=T['Objects'][2]; models={}; geos={}
for name,ps,ch in objs:
    if name=='Model':
        d=dict(T=(0,0,0),R=(0,0,0),S=(1,1,1))
        for c in ch:
            if c[0]=='Properties70':
                for pp in c[2]:
                    k=pp[1][0]
                    if k=='Lcl Translation': d['T']=pp[1][4:7]
                    if k=='Lcl Rotation': d['R']=pp[1][4:7]
                    if k=='Lcl Scaling': d['S']=pp[1][4:7]
        models[ps[0]]=(ps[1].split('\x00')[0],ps[2],d)
    if name=='Geometry':
        v=None; n=0; pi=None
        for c in ch:
            if c[0]=='Vertices': v=np.array(c[1][0]).reshape(-1,3)
            if c[0]=='PolygonVertexIndex': pi=np.array(c[1][0]); n=int((pi<0).sum())
        geos[ps[0]]=(v,n,pi)
par={}; g2m={}
for name,ps,ch in T['Connections'][2]:
    if ps[0]=='OO':
        if ps[1] in geos: g2m[ps[2]]=ps[1]
        elif ps[1] in models: par[ps[1]]=ps[2]
gs=[c for c in T.get('GlobalSettings',(0,0,[]))[2] if c[0]=='Properties70']
unit=1.0
for pp in (gs[0][2] if gs else []):
    if pp[1][0] in('UnitScaleFactor','UpAxis','FrontAxis','CoordAxis'): print(pp[1][0],pp[1][4]); 
    if pp[1][0]=='UnitScaleFactor': unit=pp[1][4]
def mat(d):
    rx,ry,rz=[math.radians(a) for a in d['R']]; cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    M=np.eye(4); M[:3,:3]=(Rz@Ry@Rx)@np.diag(d['S']); M[:3,3]=d['T']; return M
def world(mid):
    M=mat(models[mid][2]); p=par.get(mid,0)
    return world(p)@M if p in models else M
out=[]; MESH={}
for mid,(nm,typ,d) in models.items():
    if mid not in g2m: out.append((nm,typ,None)); continue
    v,nf,pi=geos[g2m[mid]]; Mw=world(mid); w=(np.c_[v,np.ones(len(v))]@Mw.T)[:,:3]*unit/100.0
    MESH[nm]=(w,pi)
    out.append((nm,typ,dict(parent=models[par[mid]][0] if par.get(mid) in models else '',faces=nf,verts=len(v),mn=w.min(0).round(2).tolist(),mx=w.max(0).round(2).tolist(),size=(w.max(0)-w.min(0)).round(2).tolist())))
json.dump(out,open('assets.json','w'),ensure_ascii=False)
print(len(models),'modeles ;',sum(1 for o in out if o[2]),'avec maillage ;',sum(o[2]['faces'] for o in out if o[2]),'faces')
print(collections.Counter(o[1] for o in out)); 

import pickle; pickle.dump(MESH,open('mesh.pkl','wb'))

import pickle,numpy as np,sys,math
from shapely.geometry import Polygon, box, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
M=pickle.load(open('/tmp/fbx/mesh.pkl','rb'))
W,D,T=8.0,7.15,0.6; L1,L2,L3=4.10,7.50,10.90
STONE=(0.85,0.78,0.64); STONE_A=(0.80,0.80,0.77); WOOD=(0.54,0.36,0.18); DARK=(0.16,0.14,0.12); CLOTH=(0.93,0.91,0.86); VOL=(0.72,0.72,0.72); ROOF=(0.78,0.74,0.66)
def polys(pi):
    out=[];cur=[]
    for i in pi:
        if i<0: cur.append(-i-1); out.append(cur); cur=[]
        else: cur.append(i)
    return out
TRI=[];COL=[]
def add_tris(v,faces,col):
    for f in faces:
        for i in range(1,len(f)-1): TRI.append((v[f[0]],v[f[i]],v[f[i+1]])); COL.append(col)
def norm(name,ref=None,ymin=None,sx=1.0):
    w,pi=M[name]; v=w.copy(); v[:,0]-=(v[:,0].min()+v[:,0].max())/2; v[:,0]*=sx; v[:,2]-=v[:,2].min()
    if ref is not None: v[:,2]-=ref
    if ymin is not None: v[:,1]+=ymin-v[:,1].min()
    return v,polys(pi)
def to_face(v,face,u):
    o=np.empty_like(v); o[:,1]=v[:,1]
    if face=='F': o[:,0]=u+v[:,0]; o[:,2]=v[:,2]
    if face=='R': o[:,0]=W+v[:,2]; o[:,2]=-(u+v[:,0])
    if face=='B': o[:,0]=(W-u)-v[:,0]; o[:,2]=-D-v[:,2]
    if face=='L': o[:,0]=-v[:,2]; o[:,2]=-D+u+v[:,0]
    return o
def place(name,face,u,col,ref=None,ymin=None,sx=1.0):
    v,f=norm(name,ref,ymin,sx); add_tris(to_face(v,face,u),f,col); return v
def quad(p,col): TRI.append((p[0],p[1],p[2])); COL.append(col); TRI.append((p[0],p[2],p[3])); COL.append(col)
def boxv(x0,x1,y0,y1,z0,z1,col):
    P=lambda x,y,z: np.array([x,y,z],float)
    for a in ([P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1)],[P(x0,y0,z0),P(x1,y0,z0),P(x1,y1,z0),P(x0,y1,z0)],[P(x0,y0,z0),P(x0,y0,z1),P(x0,y1,z1),P(x0,y1,z0)],[P(x1,y0,z0),P(x1,y0,z1),P(x1,y1,z1),P(x1,y1,z0)],[P(x0,y1,z0),P(x1,y1,z0),P(x1,y1,z1),P(x0,y1,z1)],[P(x0,y0,z0),P(x1,y0,z0),P(x1,y0,z1),P(x0,y0,z1)]): quad(a,col)
def opening(name,zfront):      # shape of the void inside an arch asset, in its own (x centred, y) frame
    w,pi=M[name]; v=w.copy(); v[:,0]-=(v[:,0].min()+v[:,0].max())/2; zf=v[:,2].max(); P=[]
    for f in polys(pi):
        q=v[f]
        if len(f)>=3 and abs(q[:,2].mean()-(v[:,2].min()+zfront))<0.06 and np.ptp(q[:,2])<0.05:
            g=Polygon(q[:,:2])
            if g.is_valid and g.area>1e-4: P.append(g.buffer(0.004))
    ring=unary_union(P); bb=box(*ring.bounds); rest=bb.difference(ring); cx=0; best=None
    for g in (rest.geoms if hasattr(rest,'geoms') else [rest]):
        if g.geom_type=='Polygon' and (best is None or g.area>best.area) and abs(g.centroid.x)<0.3: best=g
    return best.buffer(0.01), ring.bounds
def wall(face,length,holes,col,y1=L3):
    g=box(0,0,length,y1)
    for h in holes: g=g.difference(h)
    ys=sorted(set([0,y1]+[round(y,3) for h in holes for y in ([c[1] for c in h.exterior.coords])]))
    for a,b in zip(ys[:-1],ys[1:]):
        if b-a<1e-4: continue
        s=g.intersection(box(-1,a,length+1,b))
        for p in (s.geoms if hasattr(s,'geoms') else [s]):
            if p.geom_type!='Polygon' or p.area<1e-5: continue
            c=np.array(p.exterior.coords[:-1]); v=np.c_[c[:,0]-0.0,c[:,1],np.zeros(len(c))]; v2=v.copy(); v2[:,0]=v[:,0]   # local: x along the face from its left end
            vv=np.c_[v2[:,0],v2[:,1],v2[:,2]]; o=to_face(vv,face,0.0) if face in('F',) else None
            if face=='F': o=np.c_[vv[:,0],vv[:,1],vv[:,2]]
            if face=='R': o=np.c_[np.full(len(vv),W),vv[:,1],-vv[:,0]]
            if face=='B': o=np.c_[W-vv[:,0],vv[:,1],np.full(len(vv),-D)]
            if face=='L': o=np.c_[np.zeros(len(vv)),vv[:,1],-D+vv[:,0]]
            add_tris(o,[list(range(len(o)))],col)
from shapely import affinity
def build(acre):
    global TRI,COL; TRI=[];COL=[]; ST=STONE_A if acre else STONE
    DX=0.85+1.63; AXF=0.85+3.26+1.495; AXR=0.90+1.495
    op,bnd=opening('Cylinder.018',0.78); y0a=M['Cylinder.018'][0][:,1].min()
    opF=affinity.translate(op,AXF,0); opR=affinity.translate(op,AXR,0)
    hF=[opF, box(DX-1.63,0,DX+1.63,3.40), box(DX-1.63,L1,DX+1.63,L1+3.44), box(AXF-0.9,L1+0.6,AXF+0.9,L1+2.98), box(DX-0.5,L2+1.0,DX+0.5,L2+2.4)]
    hR=[opR]
    if acre:
        opA,_=opening('Cylinder.019',0.91); ya=M['Cylinder.019'][0][:,1].min(); yb=(L3-0.25-2.69)
        opA=affinity.translate(opA,D/2,yb-ya); xa0,_,xa1,_=opA.bounds; hR.append(unary_union([opA,box(xa0,L2+0.15,xa1,yb+0.6)]).buffer(0.005))
    wall('F',W,hF,ST); wall('R',D,hR,ST); wall('B',W,[box(0.6,0,1.5,2.2),box(1.7,L1,2.7,L1+2.2),box(4.4,L2+0.9,5.7,L2+2.5)],ST); wall('L',D,[box(3.4,L1+1.0,4.2,L1+2.1),box(5.0,L2+1.2,5.6,L2+2.1)],ST)
    quad([np.array(p,float) for p in ((0,L3,0),(W,L3,0),(W,L3,-D),(0,L3,-D))],ROOF)
    boxv(0.7,W-0.7,0.0,L3-0.1,-D+0.7,-0.7,DARK)                                   # dark inside, seen through the openings
    # ---- your assets
    place('door 2.012','F',DX,ST,ref=0.22)
    v,f=norm('Cylinder.018',ref=0.74); add_tris(to_face(v,'F',AXF),f,ST); add_tris(to_face(v,'R',AXR),f,ST)
    place('wall basic.032','F',DX,ST,ref=REF32,ymin=L1)
    place('Cube.427','F',DX,WOOD,ref=0.0,ymin=L1-0.25)
    place('Plane.035','F',AXF,ST,ref=0.70,ymin=L1+0.5)
    place('Plane.043','F',DX,ST,ref=0.85,ymin=L2+0.9)
    if not acre:
        place('Cube.652','R',D/2,WOOD,ref=0.0,ymin=L3-5.44); place('Cube.681','R',1.06,CLOTH,ref=-0.1,ymin=L3-0.2-3.42)
        for face,L in (('F',W),('R',D),('B',W),('L',D)):
            for k in (0,1): place('Cube.603' if k==0 else 'Cube.604',face,L*(0.25+0.5*k),ST,ref=0.53-0.05,ymin=L3-0.05,sx=(L/2)/4.86)
    else:
        place('Cylinder.019','R',D/2,ST,ref=0.87,ymin=L3-0.25-2.69); place('Cube.436','R',D/2,ST,ref=0.44,ymin=L2+0.15); place('Cube.681','R',D/2,CLOTH,ref=-0.1,ymin=L2-0.05-3.42+0.2)
        boxv(W-1.5,W-1.45,L2+0.15,L3-0.3,-D/2-2.4,-D/2+2.4,(0.45,0.43,0.40)); 
        for face,L in (('F',W),('R',D),('B',W),('L',D)):
            for k in (0,1): place('Cube.433',face,L*(0.25+0.5*k),ST,ref=0.61-0.05,ymin=L3-0.05,sx=(L/2)/4.63)
    # ---- volumes with no asset yet (grey)
    boxv(0.6,3.0,L3,L3+3.2,-D+0.6,-D+3.0,VOL)                                      # roof edicule
    for x in (1.5,6.5):
        for z in (-0.8,-3.8): boxv(x-0.09,x+0.09,L3,L3+3.0,z-0.09,z+0.09,WOOD)
    boxv(1.3,6.7,L3+2.9,L3+3.05,-4.0,-0.6,WOOD)
    n=20
    for i in range(n-1): boxv(W-0.1-(i+1)*0.26,W-0.1-i*0.26,0,(i+1)*0.205,-D-1.0,-D,VOL)   # rear stair, 20 risers
    boxv(W-0.1-19*0.26-1.2,W-0.1-19*0.26,0,L1,-D-1.0,-D,VOL)
    return np.array(TRI),np.array(COL)
# reference plane of the arched-door panel: largest +z face
def autoref(name):
    w,pi=M[name]; import collections; A=collections.Counter(); z0=w[:,2].min()
    for f in polys(pi):
        q=w[f]; n=np.zeros(3)
        for i in range(1,len(q)-1): n+=np.cross(q[i]-q[0],q[i+1]-q[0])/2
        a=np.linalg.norm(n)
        if a>1e-6 and n[2]/a>0.9: A[round(float(q[:,2].mean()-z0),2)]+=a
    return A.most_common(1)[0][0]
REF32=autoref('wall basic.032'); print('plan de reference du panneau wall basic.032 :',REF32)
def render(T3,C,yaw,pitch,size=1500,ppm=None,cx=None):
    a=math.radians(yaw); b=math.radians(pitch); Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); Rx=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]); R=Rx@Ry
    P=T3@R.T; mn=P.reshape(-1,3).min(0); mx=P.reshape(-1,3).max(0); s=(size-80)/max(mx[0]-mn[0],mx[1]-mn[1]); Wp=int((mx[0]-mn[0])*s)+80; Hp=int((mx[1]-mn[1])*s)+80
    X=(P[:,:,0]-mn[0])*s+40; Y=Hp-((P[:,:,1]-mn[1])*s+40); Z=P[:,:,2]
    zb=np.full((Hp,Wp),-1e9); img=np.ones((Hp,Wp,3)); nb=np.zeros((Hp,Wp,3)); Lg=np.array([0.35,0.55,0.75]); Lg/=np.linalg.norm(Lg)
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nl=np.linalg.norm(N,axis=1); ok=nl>1e-9; N[ok]/=nl[ok][:,None]
    for i in np.nonzero(ok)[0]:
        x=X[i]; y=Y[i]; x0=max(int(math.floor(x.min())),0); x1=min(int(math.ceil(x.max()))+1,Wp); y0=max(int(math.floor(y.min())),0); y1=min(int(math.ceil(y.max()))+1,Hp)
        if x1<=x0 or y1<=y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+0.5,np.arange(y0,y1)+0.5); d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d)<1e-9: continue
        w0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; w1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; w2=1-w0-w1
        m=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)
        if not m.any(): continue
        z=w0*Z[i,0]+w1*Z[i,1]+w2*Z[i,2]; sub=zb[y0:y1,x0:x1]; m&=z>sub+1e-4
        if not m.any(): continue
        sub[m]=z[m]; n=N[i] if N[i][2]>0 else -N[i]; sh=0.42+0.58*max(0.0,float(n@Lg)); img[y0:y1,x0:x1][m]=np.array(C[i])*sh; nb[y0:y1,x0:x1][m]=n
    e=np.zeros((Hp,Wp),bool)
    for ax in (0,1):
        dz=np.abs(np.diff(zb,axis=ax)); dn=(np.diff(nb,axis=ax)**2).sum(2); ed=(dz>0.12)|(dn>0.15)
        if ax==0: e[1:,:]|=ed
        else: e[:,1:]|=ed
    e&=zb>-1e8; img[e]*=0.45
    return Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
out=[]
for acre in (False,True):
    T3,C=build(acre); print('acre' if acre else 'jerusalem','triangles',len(T3))
    a=render(T3,C,-38,18); b=render(T3,C,142,18); out.append((a,b))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26); fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for (a,b),nm,ti in zip(out,('jerusalem','acre'),('CHR-Z01-03 assemblée avec tes assets — version Jérusalem','CHR-Z01-03 assemblée avec tes assets — variante Acre')):
    Wt=a.size[0]+b.size[0]+60; Ht=max(a.size[1],b.size[1])+150; S=Image.new('RGB',(Wt,Ht),'white'); S.paste(a,(20,90)); S.paste(b,(a.size[0]+40,90)); d=ImageDraw.Draw(S)
    d.text((20,15),ti,fill='black',font=font); d.text((20,52),'Vue avant et côté droit (rue 1, rue 2)',fill=(60,60,60),font=fs); d.text((a.size[0]+40,52),'Vue arrière et côté gauche (cour)',fill=(60,60,60),font=fs)
    d.text((20,Ht-52),'Sans textures. Pierre et bois : couleurs d\'essai. En gris : volumes sans asset (édicule, escalier arrière). Parapets étirés en largeur pour tomber juste. Rien n\'est testé.',fill=(60,60,60),font=fs)
    S.save('/mnt/user-data/outputs/maison_toit_plat/CHR-Z01-03_assemblee_%s.png'%nm)

import numpy as np, json, collections, cv2
H=np.load('H.npy'); O=np.load('O.npy'); J=json.load(open('H.json')); names=J['names']; S=J['S']; ny,nx=H.shape
ground=(H<1.0); n,lab=cv2.connectedComponents(ground.astype(np.uint8),connectivity=4)
border=set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]); ext=np.isin(lab,list(border))&ground; cour=ground&~ext
k3=np.ones((3,3),np.uint8); edge=(cv2.dilate(cour.astype(np.uint8),k3)>0)&(H>=3.0)
Rb=int(2.5/S); Rs=int(0.6/S); yy,xx=np.mgrid[-Rb:Rb+1,-Rb:Rb+1]; disc=(yy**2+xx**2)<=Rb*Rb; small=(yy**2+xx**2)<=Rs*Rs
res=collections.defaultdict(collections.Counter); pts=[]
for j,i in zip(*np.nonzero(edge)):
    if j<Rb or i<Rb or j>=ny-Rb or i>=nx-Rb: continue
    w=H[j-Rb:j+Rb+1,i-Rb:i+Rb+1]; h=H[j,i]; ok=disc&(w>=3)&(w<=h+0.5)&(w>=h-2.6)
    if ok.sum()<20: continue
    plat=float(np.percentile(w[ok],20)); ok2=small&(w>=3)&(w<=h+3.0)&(w>=h-2.6); top=float(w[ok2].max()); rise=top-plat
    # is there, in the disc, structure clearly BELOW (stairs / lower terrace) : then edge of a stair
    cls='sans rebord' if rise<0.12 else 'rebord (moins de 0,6 m)' if rise<0.6 else 'parapet, garde-corps ou mur'
    b=names[O[j,i]]; res[b][cls]+=1; pts.append((j,i,cls,b,plat,rise))
# length : count edge cells along the contour ~ cells * S / 1.2 (8-connectivity band of about 1.2 cell)
F=S/1.25
print('%-12s %10s %10s %10s'%('batiment','sans','rebord','parapet'))
tot=collections.Counter()
for b in sorted(res):
    r=res[b]; print('%-12s %9.1f m %9.1f m %9.1f m'%(b,r['sans rebord']*F,r['rebord (moins de 0,6 m)']*F,r['parapet, garde-corps ou mur']*F)); tot.update(r)
print('TOTAL',{k:round(v*F,1) for k,v in tot.items()})
M=np.zeros((ny,nx),np.uint8)
for j,i,c,b,plat,rise in pts:
    if c=='sans rebord': M[j,i]=1
n2,l2,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(M,np.ones((3,3),np.uint8)),connectivity=8)
for c in range(1,n2):
    cells=[(j,i,b,plat) for j,i,cl,b,plat,rise in pts if cl=='sans rebord' and l2[j,i]==c]
    L=len(cells)*F
    if L<0.3: continue
    bs=collections.Counter(b for _,_,b,_ in cells).most_common(2); pl=np.median([p for *_,p in cells])
    x=J['x0']+(np.mean([i for _,i,_,_ in cells])+.5)*S; y=J['y0']+(np.mean([j for j,_,_,_ in cells])+.5)*S
    print('TROU %.1f m | %s | niveau %.1f m | monde x %.1f z %.1f | scene X %.1f Y %.1f'%(L,bs,pl,-x,-y,x,y))
img=np.zeros((ny,nx,3),np.uint8); hh=np.clip((H+2)/36,0,1); img[:]=(hh*200)[:,:,None]; img[cour]=(70,90,60); img[ext]=(40,40,40)
col={'sans rebord':(0,0,255),'rebord (moins de 0,6 m)':(0,220,0),'parapet, garde-corps ou mur':(255,160,0)}
for j,i,c,b,plat,rise in pts: cv2.circle(img,(i,j),2,col[c],-1)
img=cv2.flip(img,0); cv2.imwrite('rebord_carte.png',img)

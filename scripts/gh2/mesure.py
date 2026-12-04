import numpy as np, sys
from PIL import Image
m=np.asarray(Image.open('/root/w/geo/gh2/'+sys.argv[1]).convert('L')).astype(float)
b=np.load('/root/w/geo/gh2/bakes.npz'); P=b['P']; N=b['N']
ext=(N[...,1]>0.9)&(np.abs(P[...,1]-0.1)<0.03)        # face exterieure du mur (Y = 0,1)
for nom,sel in (('mur de l aile  |x| 12..18',(np.abs(P[...,0])>12)&(np.abs(P[...,0])<18)),('bout (piece01 bas + piece03/04)  |x| 18..20',(np.abs(P[...,0])>18)&(np.abs(P[...,0])<20))):
    for z0,z1 in ((3,8),(8,11),(11,14.7)):
        k=ext&sel&(P[...,2]>z0)&(P[...,2]<z1)
        print(nom,'z',z0,z1,'texels',int(k.sum()),'masque moyen',round(float(m[k].mean()),1) if k.sum() else None)

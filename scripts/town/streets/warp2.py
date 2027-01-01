import numpy as np,pickle
ANC=[((421,306),(810,1510),'porte de Damas (Saint-Étienne)'),((445,347),(832,1440),'fourche axe nord-sud / rue de la Vallée'),((447,463),(830,1290),'axe nord-sud x rue du Sépulcre'),((350,483),(690,1290),'rue du Patriarche x rue du Sépulcre'),((357,627),(690,1060),'rue du Patriarche x rue de David'),((455,627),(808,1060),'rue de David x marchés'),((260,634),(482,1075),'porte de Jaffa (porte de David)'),((264,439),(427,1305),'angle nord-ouest du rempart'),((367,516),(745,1225),'rotonde du Saint-Sépulcre'),((252,500),(440,1240),'rue du Sépulcre, bout ouest'),((683,545),(1173,1127),'Dôme du Rocher'),((283,668),(535,1000),'citadelle'),((530,447),(960,1330),'rue de la Vallée x Via Dolorosa')]
src=np.array([a[0] for a in ANC],float); dst=np.array([a[1] for a in ANC],float)
pickle.dump((src,dst,5.0),open('/tmp/rues/tps.pkl','wb'))
aff=np.linalg.lstsq(np.c_[src,np.ones(len(src))],dst,rcond=None)[0]; r=np.hypot(*((np.c_[src,np.ones(len(src))]@aff)-dst).T)
print('ecart de chaque repere a une simple mise a l echelle (m):'); [print('  %-45s %5.0f'%(a[2],x)) for a,x in zip(ANC,r)]
print('echelle: %.2f m/px est-ouest, %.2f m/px nord-sud -> rapport %.2f'%(np.hypot(*aff[0]),np.hypot(*aff[1]),np.hypot(*aff[0])/np.hypot(*aff[1])))

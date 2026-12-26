# 26 dec 2026 : essai. Elargit a 10,54 m (x = +-5,27, comme gateway) le passage entre les contours durs devant les vantaux
# de gatehouse et gate_damascus. Modeles, ligne d'accostage, collisions, plateformes inchanges.
import os,sys,hashlib
sys.path.insert(0,os.path.expanduser('~')); import cs2rw
h=os.path.expanduser('~'); WM=h+'/mnt/attila modding/working_models/'; OUT=WM+'_TEST_portes_couloir_26dec/'
W=5.27; ZB=-0.1
def widen(P):
    # P : liste de (x,z). Remplace l'arete x=+-4.5 entre zfront et z>0 : le sommet (s*4.5, zf) devient (s*W,zf),(s*W,ZB),(s*4.5,ZB)
    n=len(P); out=[]; done=False
    for i,(x,z) in enumerate(P):
        if abs(abs(x)-4.5)<1e-3 and z<ZB-0.5:
            s=1 if x>0 else -1; prv=P[i-1]; nxt=P[(i+1)%n]
            a=[(s*W,z),(s*W,ZB),(s*4.5,ZB)]
            # garder le sens du contour : si le voisin precedent est le sommet interieur (x=+-4.5, z>0), on arrive par l'axe -> ordre inverse
            if abs(abs(prv[0])-4.5)<1e-3 and prv[1]>ZB: a=a[::-1]
            out+=a; done=True
        else: out.append((x,z))
    assert done; return out
for k in ('crusader_jerusalem_fort_gatehouse','crusader_jerusalem_fort_gate_damascus'):
    src=WM+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k); b=open(src,'rb').read(); t=cs2rw.read(b); assert cs2rw.write(t)==b
    d=t['pieces'][0]['destructs'][0]; assert d['name'].endswith('piece01_destruct01')
    n5=0
    for l in d['lines']:
        if l['type']==5:
            y=l['verts'][0][1]; P=widen([(v[0],v[2]) for v in l['verts']]); print(k[24:],'hard',[(round(a,2),round(c,2)) for a,c in P]); l['verts']=[[a,y,c] for a,c in P]; n5+=1
    ng=0
    for i,g in enumerate(d['nogo']):
        fl={f for _,f in g}
        if fl=={2}:
            P=widen([(xy[0],xy[1]) for xy,_ in g]); d['nogo'][i]=[([a,c],2) for a,c in P]; ng+=1
    assert n5==2 and ng==2,(n5,ng)
    o=cs2rw.write(t); t2=cs2rw.read(o); assert cs2rw.write(t2)==o
    os.makedirs(OUT+k,exist_ok=True); p=OUT+k+'/'+k+'_tech.cs2.parsed'; open(p,'wb').write(o)
    print('   ',len(b),'->',len(o),'bytes | md5',hashlib.md5(o).hexdigest())

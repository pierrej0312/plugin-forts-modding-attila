# Turn 1283 - PC (device shell, cd "$HOME"; python3 - <<'E'), verbatim.
# New destroyed state (destruct03 of piece01) of citadelle_m6b in final_mod: the breach ramp becomes ONE normal platform flags [0,0,0]
# (the 5 corners of the old platform with y >= -0.1), with a hard outline + nogo under the ramp; file also written to working_models/<k>/compiles.
import sys,os,shutil,math; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); k='crusader_jerusalem_fort_citadelle_m6b'; p=W+'final_mod/RigidModels/Buildings/'+k+'/'+k+'_tech.cs2.parsed'
bk=W+'_to_delete/rangement_2026-12-15/remplaces_23dec_m6b_breche/'; os.makedirs(bk,exist_ok=True); shutil.copyfile(p,bk+k+'_tech.cs2.parsed')
t=cs2rw.read(open(p,'rb').read()); d=t['pieces'][0]['destructs'][2]; assert d['name'].endswith('destruct03')
old=d['platforms']['polys'][0]['verts']; zf=old[0][2]; print('pied z',zf)
V=[[-6.3,0.0,zf],[-9.6,15.0,9.0],[-2.7,15.0,9.0],[9.6,15.0,9.0],[6.3,0.0,zf]]
# valeurs exactes reprises de l ancienne plateforme
V=[list(v) for v in old if not (v[1]<-0.1)]; assert len(V)==5,V
dz=9.0-zf; n=[0.0,dz,-15.0]; l=math.hypot(dz,15.0); n=[0.0,dz/l,-15.0/l]
a=V[0]; assert all(abs(sum(n[i]*(v[i]-a[i]) for i in range(3)))<1e-3 for v in V)
d['platforms']['polys']=[dict(normal=n,verts=V,flags=[0,0,0])]
xf=6.3; ring=[[xf,0.0,9.0],[-xf,0.0,9.0],[-xf,0.0,zf],[xf,0.0,zf]]
base=d['name']; d['lines']=[dict(name=base+'_hard01',verts=ring,type=5)]; d['nogo']=[[([v[0],v[2]],2) for v in ring]]
b=cs2rw.write(t); open(p,'wb').write(b); open(W+k+'/compiles/'+k+'_tech.cs2.parsed','wb').write(b)
r=cs2rw.read(b)['pieces'][0]['destructs'][2]
print('etat detruit :',[(q['flags'],[round(c,3) for c in q['normal']],[(round(v[0],2),round(v[1],2),round(v[2],3)) for v in q['verts']]) for q in r['platforms']['polys']])
print('contour',[(l['name'],[(round(v[0],2),round(v[2],3)) for v in l['verts']]) for l in r['lines']],'nogo',r['nogo'])
print('pente %.1f deg'%math.degrees(math.atan2(15.0,dz)))
# controle : les deux autres etats inchanges
o=cs2rw.read(open(bk+k+'_tech.cs2.parsed','rb').read()); nw=cs2rw.read(b)
print('etats 1 et 2 et pieces 02/03 inchanges:',all(o['pieces'][i]['destructs'][j]==nw['pieces'][i]['destructs'][j] for i in range(len(o['pieces'])) for j in range(len(o['pieces'][i]['destructs'])) if not (i==0 and j==2)))

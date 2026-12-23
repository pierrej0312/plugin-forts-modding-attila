# Turn 1277 - PC (device shell, cd "$HOME"; python3 - <<'E'), verbatim.
# Corrects the installed tech of citadelle_e1 (corner added to the hard outline and nogo at the foot, point added on the top edge of the platform)
# and citadelle_e2 (outline notch replaced by the two ends of the foot edge), in final_mod, then copied to working_models/<key>/compiles.
# Needs geo7 (reads the compiled map and the kit's building_list.xml) and cs2rw from the session home.
import sys,os,re,math,shutil; sys.path.insert(0,os.path.expanduser('~')); import geo7 as G, cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); F=W+'final_mod/RigidModels/Buildings/'
T=open(os.path.expanduser('~/mnt/assembly_kit/working_data/terrain/tiles/battle/assembly_kit/jerusalem/battlefield/building_list.xml'),encoding='utf-8',errors='replace').read()
B=[(m.group(1),dict(re.findall(r"(\w+)='([^']+)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",T)]
old={k:d for k,d in G.B}
def inv(d,w):
    q=[float(d['orientation_'+c]) for c in 'ijkw']; px,py,pz=G.pos(d); r=((w[0]-px)*2,w[1]-py,-(w[2]-pz)*2); return G.rot([-q[0],-q[1],-q[2],q[3]],r)
E1='crusader_jerusalem_fort_citadelle_e1'; E2='crusader_jerusalem_fort_citadelle_e2'; BA='crusader_jerusalem_fort_citadelle_bastion'
dn={k:d for k,d in B}
for k in (E1,E2,BA): print(k[-10:],'position actuelle',G.pos(dn[k]),'| identique a test7:',G.pos(dn[k])==G.pos(old[k]))
# sommets du bastion sur le bord haut de e1, dans le repere de e1
pts=sorted(set((round(v[0],4),round(v[1],4),round(v[2],4)) for p,fl in [(pp,ff) for pp,ff in G.plats(BA,dn[BA])] for v in [inv(dn[E1],q) for q in p] if abs(v[0]-10.32)<0.05 and -0.5<v[2]<9))
print('sommets du bastion sur x=10.32 (repere e1):',pts)
bk=W+'_to_delete/rangement_2026-12-15/remplaces_23dec_escaliers_e1_e2/'; os.makedirs(bk,exist_ok=True)
def near(a,b,t=0.02): return abs(a-b)<t
# ---- e1
p=F+E1+'/'+E1+'_tech.cs2.parsed'; shutil.copyfile(p,bk+E1+'_tech.cs2.parsed'); t=cs2rw.read(open(p,'rb').read()); d=t['pieces'][0]['destructs'][0]
q=d['platforms']['polys'][0]; V=q['verts']; foot=[v for v in V if abs(v[1])<1e-3]; top=[v for v in V if abs(v[1]-15)<1e-3]
zf=max(v[2] for v in foot); xf=foot[0][0]; print('e1 pied x %.4f z max %.4f ; haut %s'%(xf,zf,[[round(c,4) for c in v] for v in top]))
L=[l for l in d['lines'] if l['type']==5][0]; O=L['verts']; i=[n for n,v in enumerate(O) if near(v[0],xf) and v[2]>zf+0.1][0]
O.insert(i,[xf,0.0,zf]) if near(O[i-1][0],xf) and near(O[i-1][2],0,0.05) else O.insert(i+1,[xf,0.0,zf])
ng=d['nogo'][0]; j=[n for n,(c,ty) in enumerate(ng) if near(c[0],xf) and c[1]>zf+0.1][0]
ng.insert(j,([xf,zf],ng[j][1])) if near(ng[j-1][0][0],xf) and near(ng[j-1][0][1],0,0.05) else ng.insert(j+1,([xf,zf],ng[j][1]))
mid=[pt for pt in pts if 0.5<pt[2]<zf-0.5]; assert len(mid)==1,mid; zm=mid[0][2]; xt=top[0][0]
k0=[n for n,v in enumerate(V) if abs(v[1]-15)<1e-3 and near(v[2],zf)][0]; k1=[n for n,v in enumerate(V) if abs(v[1]-15)<1e-3 and near(v[2],0,0.05)][0]
assert (k0+1)%len(V)==k1 or (k1+1)%len(V)==k0,(k0,k1); V.insert(max(k0,k1) if abs(k0-k1)==1 else len(V),[xt,15.0,zm])
open(p,'wb').write(cs2rw.write(t)); shutil.copyfile(p,W+E1+'/compiles/'+E1+'_tech.cs2.parsed')
r=cs2rw.read(open(p,'rb').read())['pieces'][0]['destructs'][0]; print('e1 contour',[(round(v[0],2),round(v[2],2)) for v in [l for l in r['lines'] if l['type']==5][0]['verts']]); print('e1 plateforme',[(round(v[0],2),round(v[1],2),round(v[2],2)) for v in r['platforms']['polys'][0]['verts']],'nogo',[(round(c[0],2),round(c[1],2)) for c,ty in r['nogo'][0]])
# ---- e2
p=F+E2+'/'+E2+'_tech.cs2.parsed'; shutil.copyfile(p,bk+E2+'_tech.cs2.parsed'); t=cs2rw.read(open(p,'rb').read()); d=t['pieces'][0]['destructs'][0]
V=d['platforms']['polys'][0]['verts']; foot=[v for v in V if abs(v[1])<1e-3]; xf=foot[0][0]; z0=min(v[2] for v in foot); z1=max(v[2] for v in foot); print('e2 pied x %.4f z %.4f..%.4f'%(xf,z0,z1))
L=[l for l in d['lines'] if l['type']==5][0]; O=L['verts']; a=[n for n,v in enumerate(O) if near(v[0],9.25) and near(v[2],1.01)][0]; b=[n for n,v in enumerate(O) if near(v[0],8.7) and near(v[2],1.01)][0]; assert b==a+1
O[a]=[xf,0.0,z1]; O[b]=[xf,0.0,z0]
ng=d['nogo'][0]; a=[n for n,(c,ty) in enumerate(ng) if near(c[0],9.25) and near(c[1],1.01)][0]; b=[n for n,(c,ty) in enumerate(ng) if near(c[0],8.7) and near(c[1],1.01)][0]; ng[a]=([xf,z1],ng[a][1]); ng[b]=([xf,z0],ng[b][1])
open(p,'wb').write(cs2rw.write(t)); shutil.copyfile(p,W+E2+'/compiles/'+E2+'_tech.cs2.parsed')
r=cs2rw.read(open(p,'rb').read())['pieces'][0]['destructs'][0]; print('e2 contour',[(round(v[0],2),round(v[2],2)) for v in [l for l in r['lines'] if l['type']==5][0]['verts']],'nogo',[(round(c[0],2),round(c[1],2)) for c,ty in r['nogo'][0]])

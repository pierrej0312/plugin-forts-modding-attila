# gate_elbow TEST: stair lane moved clear of the neighbours' hard band (z 10.5) : lane z 10.5..14.6 (4.1 m). Model unchanged.
import os,sys,hashlib,math; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
K='crusader_jerusalem_fort_gate_elbow'; ZA,ZB,ZO=10.5,14.6,14.9
src=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(K,K))
dst=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_coude_couloir_4m_28dec'); os.makedirs(dst,exist_ok=True)
b=open(src,'rb').read(); t=cs2rw.read(b); assert cs2rw.write(t)==b
d=t['pieces'][0]['destructs'][0]; P=d['platforms']['polys']
def near(a,b2): return abs(a-b2)<1e-3
n=0
for i,q in enumerate(P):
    for v in q['verts']:
        if i>=2 and near(v[2],9.3): v[2]=ZA; n+=1
        elif i>=2 and near(v[2],14.3): v[2]=ZB; n+=1
print('platform vertices moved',n)
def fix(L,get,mk):
    out=[]
    for p in L:
        x,z=get(p)
        if near(x,-9.7) and near(z,14.3): out.append(mk(p,-9.7,ZA)); out.append(mk(p,-9.7,ZB)); continue
        if near(z,14.6): out.append(mk(p,x,ZO)); continue
        out.append(p)
    return out
h=d['lines'][0]; h['verts']=fix(h['verts'],lambda p:(p[0],p[2]),lambda p,x,z:[x,p[1],z])
d['nogo']=[fix(g,lambda p:(p[0][0],p[0][1]),lambda p,x,z:([x,z],p[1])) for g in d['nogo']]
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out; d2=t2['pieces'][0]['destructs'][0]; P2=d2['platforms']['polys']
def E(q): v=q['verts']; return [(tuple(round(c,3) for c in v[a]),tuple(round(c,3) for c in v[(a+1)%len(v)])) for a in range(len(v))]
ch=[2,3]+list(range(4,len(P2)))
for a,c in zip(ch,ch[1:]): assert sum(1 for e in E(P2[a]) for f in E(P2[c]) if e==(f[1],f[0]))==1,(a,c)
assert sum(1 for e in E(P2[0]) for f in E(P2[2]) if e==(f[1],f[0]))==1
hv=[(round(v[0],2),round(v[2],2)) for v in d2['lines'][0]['verts']]; foot=[e for e in E(P2[-1]) if e[0][1]==0 and e[1][1]==0][0]; fa,fb=(round(foot[0][0],2),round(foot[0][2],2)),(round(foot[1][0],2),round(foot[1][2],2))
print('hard outline',hv); print('no-go identical to the hard outline:',[(round(p[0][0],2),round(p[0][1],2)) for p in d2['nogo'][0]]==hv)
print('landing',[(round(v[0],2),round(v[2],2)) for v in P2[2]['verts']])
print('chain walkway -> landing -> 6 slices: shared edges ok | foot edge',fa,fb,'width %.1f m'%abs(fa[1]-fb[1]),'| between consecutive outline corners:',any({hv[a],hv[(a+1)%len(hv)]}=={fa,fb} for a in range(len(hv))))
for q in P2[3:]:
    v=q['verts']; ux=[v[1][i]-v[0][i] for i in range(3)]; uy=[v[2][i]-v[1][i] for i in range(3)]; nn=[ux[1]*uy[2]-ux[2]*uy[1],ux[2]*uy[0]-ux[0]*uy[2],ux[0]*uy[1]-ux[1]*uy[0]]; L=math.sqrt(sum(c*c for c in nn)); nn=[c/L for c in nn]
    assert abs(abs(sum(a*c for a,c in zip(nn,q['normal'])))-1)<1e-4
print('slice normals still match; ef lines',len(d2['eflines']),'ground_ad',[(round(v[0],2),round(v[2],2)) for v in d2['lines'][1]['verts']])
o=os.path.join(dst,K+'_tech.cs2.parsed'); open(o,'wb').write(out); print('written',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8],'| installed stays',hashlib.md5(b).hexdigest()[:8])

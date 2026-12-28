# gate_elbow TEST: the foot of the stair exactly at the end of the piece (x -10), hard outline without the 0.3 m notch, like the kit stair walls and citadel e1. Model unchanged.
import os,sys,hashlib,math; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
K='crusader_jerusalem_fort_gate_elbow'
src=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(K,K))
dst=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_coude_pied_au_bout_28dec'); os.makedirs(dst,exist_ok=True)
b=open(src,'rb').read(); t=cs2rw.read(b); d=t['pieces'][0]['destructs'][0]; P=d['platforms']['polys']
near=lambda a,c: abs(a-c)<1e-3
bot=[q for q in P if min(v[1] for v in q['verts'])<1e-3 and max(v[1] for v in q['verts'])>1]; assert len(bot)==1; q=bot[0]; n=0
for v in q['verts']:
    if near(v[0],-9.7) and near(v[1],0): v[0]=-10.0; n+=1
assert n==2
v=q['verts']; u=[v[1][i]-v[0][i] for i in range(3)]; w=[v[2][i]-v[1][i] for i in range(3)]; nn=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]; L=math.sqrt(sum(c*c for c in nn)); nn=[c/L for c in nn]
if nn[1]<0: nn=[-c for c in nn]
q['normal']=nn
def fix(L_,get,mk):
    out=[]
    for p in L_:
        x,z=get(p)
        if near(x,-10.0) and near(z,9.3): continue                      # the corner of the notch on the end face goes
        if near(x,-9.7) and near(z,9.3): continue
        if near(x,-9.7): out.append(mk(p,-10.0,z)); continue
        out.append(p)
    return out
h=d['lines'][0]; h['verts']=fix(h['verts'],lambda p:(p[0],p[2]),lambda p,x,z:[x,p[1],z])
d['nogo']=[fix(g,lambda p:(p[0][0],p[0][1]),lambda p,x,z:([x,z],p[1])) for g in d['nogo']]
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out; d2=t2['pieces'][0]['destructs'][0]; P2=d2['platforms']['polys']
hv=[(round(a[0],2),round(a[2],2)) for a in d2['lines'][0]['verts']]
def E(q_): v_=q_['verts']; return [(tuple(round(c,3) for c in v_[a]),tuple(round(c,3) for c in v_[(a+1)%len(v_)])) for a in range(len(v_))]
foot=[e for q_ in P2 for e in E(q_) if e[0][1]==0 and e[1][1]==0][0]; fa,fb=(foot[0][0],foot[0][2]),(foot[1][0],foot[1][2])
ch=[2,3]+list(range(4,len(P2)))
for a,c in zip(ch,ch[1:]): assert sum(1 for e in E(P2[a]) for f in E(P2[c]) if e==(f[1],f[0]))==1
bq=[q_ for q_ in P2 if min(v_[1] for v_ in q_['verts'])==0 and max(v_[1] for v_ in q_['verts'])>1][0]; xs=[v_[0] for v_ in bq['verts']]
print('hard outline',hv); print('no-go identical:',[(round(p[0][0],2),round(p[0][1],2)) for p in d2['nogo'][0]]==hv)
print('foot edge',fa,fb,'| between two consecutive outline corners:',any({hv[a],hv[(a+1)%len(hv)]}=={fa,fb} for a in range(len(hv))),'| outline vertex at (-10 ; 10.5), the neighbour corner:',(-10.0,10.5) in hv)
print('bottom slice: x %.1f..%.1f, rise 2.5 m, slope %.1f deg (others 38.9) | chain of shared edges ok | ef lines %d | ground_ad kept: %s'%(min(xs),max(xs),math.degrees(math.atan(2.5/(max(xs)-min(xs)))),len(d2['eflines']),any(l['type']==26 for l in d2['lines'])))
o=os.path.join(dst,K+'_tech.cs2.parsed'); open(o,'wb').write(out); print('written',len(b),'->',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8],'| installed stays',hashlib.md5(b).hexdigest()[:8])

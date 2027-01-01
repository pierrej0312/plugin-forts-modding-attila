# gate_elbow: cut the single flight platform (18.6 m, 0 -> 15 m) into N polygons, like the kit stair walls that units climb.
import os,sys,copy,collections,hashlib,json; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
N=int(os.environ.get('N','6'))
K='crusader_jerusalem_fort_gate_elbow'
src=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(K,K))
dst=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_coude_volee_decoupee_28dec'); os.makedirs(dst,exist_ok=True)
b=open(src,'rb').read(); t=cs2rw.read(b); assert cs2rw.write(t)==b,'round trip'
d=t['pieces'][0]['destructs'][0]; P=d['platforms']['polys']
fi=[i for i,q in enumerate(P) if max(v[1] for v in q['verts'])-min(v[1] for v in q['verts'])>1]; assert len(fi)==1,fi
i=fi[0]; q=P[i]; vs=q['verts']
x0=min(v[0] for v in vs); x1=max(v[0] for v in vs); z0=min(v[2] for v in vs); z1=max(v[2] for v in vs)
ylo=min(v[1] for v in vs); yhi=max(v[1] for v in vs)
xlo=[v[0] for v in vs if abs(v[1]-ylo)<1e-4][0]; xhi=[v[0] for v in vs if abs(v[1]-yhi)<1e-4][0]   # foot x, top x
def area2(v): return sum(v[a][0]*v[(a+1)%len(v)][2]-v[(a+1)%len(v)][0]*v[a][2] for a in range(len(v)))
sgn=1 if area2(vs)>0 else -1
print('flight: index',i,'of',len(P),'| foot x %.3f (y %.2f) top x %.3f (y %.2f) | z %.2f..%.2f | winding %+d | flags %s | normal %s'%(xlo,ylo,xhi,yhi,z0,z1,sgn,q['flags'],[round(c,4) for c in q['normal']]))
print('ef lines by parent:',sorted(collections.Counter(e['parent'] for e in d['eflines']).items()),'| on the flight:',sum(1 for e in d['eflines'] if min(e['start'][1],e['end'][1])<yhi-0.3))
new=[]
for s in range(N):                      # s = 0 is the top slice (keeps index i, next to the landing)
    a=xhi+(xlo-xhi)*s/N; c=xhi+(xlo-xhi)*(s+1)/N; ya=yhi+(ylo-yhi)*s/N; yc=yhi+(ylo-yhi)*(s+1)/N
    v=[[a,ya,z0],[a,ya,z1],[c,yc,z1],[c,yc,z0]]
    if (1 if area2(v)>0 else -1)!=sgn: v=v[::-1]
    new.append({'normal':list(q['normal']),'verts':v,'flags':list(q['flags'])})
P[i]=new[0]; P.extend(new[1:])
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out
P2=t2['pieces'][0]['destructs'][0]['platforms']['polys']
# checks: chain of shared edges landing -> slices -> foot, slopes, foot on the hard outline
def E(q): v=q['verts']; return [(tuple(round(c,3) for c in v[a]),tuple(round(c,3) for c in v[(a+1)%len(v)])) for a in range(len(v))]
ch=[i]+list(range(len(P2)-N+1,len(P2)))
for a,b2 in zip(ch,ch[1:]): assert sum(1 for e in E(P2[a]) for f in E(P2[b2]) if e==(f[1],f[0]))==1,(a,b2)
top=[e for e in E(P2[i]) if all(abs(p[1]-yhi)<1e-3 for p in e)][0]
land=[j for j,qq in enumerate(P2) if j not in ch and any(f==(top[1],top[0]) for f in E(qq))]
hard=[l for l in d['lines'] if l['type']==5][0]['verts']; hv=[(round(a[0],3),round(a[2],3)) for a in hard]
foot=[e for e in E(P2[ch[-1]]) if all(abs(p[1]-ylo)<1e-3 for p in e)][0]; fa,fb=(foot[0][0],foot[0][2]),(foot[1][0],foot[1][2])
cons=any({hv[a],hv[(a+1)%len(hv)]}=={fa,fb} for a in range(len(hv)))
import math
print('slices',N,'each %.2f m long, %.2f m high, slope %.1f deg, width %.2f m'%(abs(xlo-xhi)/N,(yhi-ylo)/N,math.degrees(math.atan((yhi-ylo)/abs(xlo-xhi))),z1-z0))
print('platforms',len(P),'->',len(P2),'| slices share 1 edge each in reverse order: yes | top slice joined to platform',land,'| foot edge',fa,fb,'between two consecutive hard-outline corners:',cons)
print('other platforms unchanged:',all(P2[j]==cs2rw.read(b)['pieces'][0]['destructs'][0]['platforms']['polys'][j] for j in range(len(P2)-N+1) if j!=i))
o=os.path.join(dst,K+'_tech.cs2.parsed'); open(o,'wb').write(out)
print('written',o.split('mnt/')[1],len(b),'->',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8],'(installed: %s)'%hashlib.md5(b).hexdigest()[:8])

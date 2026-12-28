# gate_damascus TEST: the passage platforms of piece01 (x 26..28) no longer overlap the platforms of the joint pieces piece03/piece04 on z 2..3.
# Before: piece01 passage z 2..7, piece03/04 z 0.5..3 (overlap z 2..3, an edge at x +-28 owned by two polygons). After: piece01 passage z 3..7, sharing the edge z = 3 with piece03/04,
# like the kit gateway, gatehouse and tower (joint piece z 0.5..3, main walkway from z 3). Model, outlines (already at +-28), pipes, gates and EF lines unchanged.
import os,sys,hashlib; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
K='crusader_jerusalem_fort_gate_damascus'
src=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(K,K))
dst=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_porte_damas_passage_28dec'); os.makedirs(dst,exist_ok=True)
b=open(src,'rb').read(); t=cs2rw.read(b); P=t['pieces'][0]['destructs'][0]['platforms']['polys']; n=0
for q in P:
    xs=[abs(v[0]) for v in q['verts']]
    if min(xs)>25.9 and max(xs)<28.1:
        q['verts']=[v for v in q['verts'] if abs(v[2]-2.0)>1e-3]; n+=1; assert len(q['verts'])==4 and sorted({round(v[2],2) for v in q['verts']})==[3.0,7.0]
assert n==2
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out
def E(q): v=q['verts']; return [((round(v[i][0],3),round(v[i][2],3)),(round(v[(i+1)%len(v)][0],3),round(v[(i+1)%len(v)][2],3))) for i in range(len(v))]
allp=[(p['name'],i,q) for p in t2['pieces'] for i,q in enumerate(p['destructs'][0]['platforms']['polys'])]
print('platforms:',[(nm,i,[(round(v[0],1),round(v[2],1)) for v in q['verts']]) for nm,i,q in allp if max(abs(v[0]) for v in q['verts'])>25.9])
j=[]
for a in range(len(allp)):
    for c in range(a+1,len(allp)):
        s=sum(1 for e in E(allp[a][2]) for f in E(allp[c][2]) if e==(f[1],f[0]))
        if s: j.append((allp[a][0],allp[a][1],allp[c][0],allp[c][1],s))
print('shared edges inside the gate:',j)
ends={}
for nm,i,q in allp:
    for e in E(q):
        if abs(e[0][0])==28.0 and abs(e[1][0])==28.0: ends.setdefault((e[0][0],tuple(sorted((e[0][1],e[1][1])))),[]).append(nm)
print('edges on x = +-28 and their owner:',sorted(ends.items()))
d=t2['pieces'][0]['destructs'][0]
def ins(x,z,vs):
    c=False
    for i in range(len(vs)):
        a,b_=vs[i],vs[(i+1)%len(vs)]
        if (a[2]>z)!=(b_[2]>z) and x<(b_[0]-a[0])*(z-a[2])/(b_[2]-a[2])+a[0]: c=not c
    return c
bad=0
for p in t2['pieces']:
    dd=p['destructs'][0]; pl=dd['platforms']['polys']
    for e in dd['eflines']:
        for pt_ in (e['start'],e['end']):
            if not ins(pt_[0],pt_[2],pl[e['parent']]['verts']): bad+=1
    for pp in dd['pipes']:
        pass
print('EF points outside their platform:',bad,'| pipes',len(d['pipes']),'exits (x,z):',sorted({(round(v[0],1),round(v[2],1)) for pp in d['pipes'] for v in pp['verts'] if v[1]>14})[:12])
o=os.path.join(dst,K+'_tech.cs2.parsed'); open(o,'wb').write(out); print('written',len(b),'->',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8])

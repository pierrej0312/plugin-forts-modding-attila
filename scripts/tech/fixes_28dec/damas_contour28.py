# gate_damascus TEST: hard outlines and no-go end at x +-28.0 (the tower faces and the end of the gate's own walkway) instead of +-28.6,
# so that the gate and its two link pieces share their outline corners exactly at the walkway joint, like two kit walls. Model unchanged.
import os,sys,hashlib; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
K='crusader_jerusalem_fort_gate_damascus'
src=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(K,K))
dst=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_porte_damas_contour_28_28dec'); os.makedirs(dst,exist_ok=True)
b=open(src,'rb').read(); t=cs2rw.read(b); assert cs2rw.write(t)==b; n=0
for p in t['pieces']:
    for d in p['destructs']:
        for l in d['lines']:
            if l['type']==5:
                for v in l['verts']:
                    if abs(abs(v[0])-28.6)<1e-3: v[0]=28.0 if v[0]>0 else -28.0; n+=1
        for g in d['nogo']:
            for q in g:
                if abs(abs(q[0][0])-28.6)<1e-3: q[0][0]=28.0 if q[0][0]>0 else -28.0; n+=1
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out
d=t2['pieces'][0]['destructs'][0]; H=[[(round(v[0],2),round(v[2],2)) for v in l['verts']] for l in d['lines'] if l['type']==5]
print('values moved',n); print('hard outlines',H); print('no-go identical:',[[(round(q[0][0],2),round(q[0][1],2)) for q in g] for g in d['nogo']]==H)
print('corners at the joints:',[c for h in H for c in h if abs(c[0])==28.0])
ch=[k for p,p2 in zip(cs2rw.read(b)['pieces'],t2['pieces']) for da,db in zip(p['destructs'],p2['destructs']) for k in da if da[k]!=db[k]]; print('parts changed:',sorted(set(ch)))
o=os.path.join(dst,K+'_tech.cs2.parsed'); open(o,'wb').write(out); print('written',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8],'| installed',hashlib.md5(b).hexdigest()[:8])

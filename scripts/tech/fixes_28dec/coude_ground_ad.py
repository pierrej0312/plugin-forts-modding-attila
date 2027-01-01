# gate_elbow test tech: add the ground_ad line (type 26) along the wall axis, like the kit corner (hard face + 7 m).
import os,sys,hashlib; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
K='crusader_jerusalem_fort_gate_elbow'
f=os.path.expanduser('~/mnt/attila modding/working_models/_TEST_coude_volee_decoupee_28dec/%s_tech.cs2.parsed'%K)
b=open(f,'rb').read(); t=cs2rw.read(b); d=t['pieces'][0]['destructs'][0]
assert not [l for l in d['lines'] if l['type']==26]
hard=[l for l in d['lines'] if l['type']==5][0]['verts']
zout=min(v[2] for v in hard if v[0]<0); xs=sorted({round(v[0],3) for v in hard if v[2]<zout-0.5}); xout=xs[0]; zend=min(v[2] for v in hard)
z=zout+7.0; x=xout+7.0
d['lines'].append({'name':'piece01_destruct01_ground_ad','verts':[[-10.0,0.0,z],[x,0.0,z],[x,0.0,zend]],'type':26})
out=cs2rw.write(t); t2=cs2rw.read(out); assert cs2rw.write(t2)==out
d2=t2['pieces'][0]['destructs'][0]; open(f,'wb').write(out)
def inside(px,pz,poly):
    c=False
    for i in range(len(poly)):
        a,b2=poly[i],poly[(i+1)%len(poly)]
        if (a[2]>pz)!=(b2[2]>pz) and px<(b2[0]-a[0])*(pz-a[2])/(b2[2]-a[2])+a[0]: c=not c
    return c
l=d2['lines'][-1]; print('outer faces: z %.2f (branch 1), x %.2f (branch 2), end z %.2f'%(zout,xout,zend))
print('ground_ad',[(round(v[0],2),round(v[2],2)) for v in l['verts']],'| lines now',[(q['type'],len(q['verts'])) for q in d2['lines']],'| platforms',len(d2['platforms']['polys']),'| ef lines',len(d2['eflines']))
print('middle of each segment inside the hard outline:',[inside((l['verts'][i][0]+l['verts'][i+1][0])/2,(l['verts'][i][2]+l['verts'][i+1][2])/2,hard) for i in range(2)],'| stair lane z 9.3..14.3 not crossed:',max(v[2] for v in l['verts'])<9.3)
print(len(b),'->',len(out),'bytes md5',hashlib.md5(out).hexdigest()[:8])

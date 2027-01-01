import os,sys,math,collections
sys.path.insert(0,os.path.expanduser('~')); from geo12 import *
def rotd(d): return math.degrees(2*math.atan2(float(d['orientation_j']),float(d['orientation_w'])))%360
HB=[]
for i,(k,d) in enumerate(B):
    hs=hards(k,d)
    for p in hs:
        if len(p)>=3:
            xs=[q[0] for q in p]; zs=[q[2] for q in p]; HB.append((i,k,[(q[0],q[2]) for q in p],(min(xs),max(xs),min(zs),max(zs))))
print('hard outlines',len(HB))
def inpoly(x,z,p): return inside(x,z,p)
def at(x,z,skip):
    r=[]
    for i,k,p,bb in HB:
        if i==skip or not(bb[0]<=x<=bb[1] and bb[2]<=z<=bb[3]): continue
        if inpoly(x,z,p): r.append(short(k))
    for fn,tag in (('non_terrain_outlines.xml','NOGO'),('terrain_outlines.xml','slope'),('go_outlines.xml','go')):
        for p in O[fn]:
            if len(p)>=3 and inpoly(x,z,p): r.append(tag); break
    return r
for i,(k,d) in enumerate(B):
    if not k.startswith('crusader_jerusalem_fort') or not any(t in k for t in ('gate','_p1')): continue
    x0,y0,z0=pos(d); print('== %s TEd (%.0f ; %.0f) rot %.0f base %.1f'%(short(k),2*x0,2*(1024-z0),rotd(d),y0))
    for side,sg in (('outside',-1),('inside',1)):
        row=[]
        for dist in range(2,62,4):
            for off in (-3,0,3):
                p=pt(d,(off,0,sg*dist)); r=at(p[0],p[2],i); h=terrain(p[0],p[2])
                if off==0: hc=h
                if r and not (r==['go']): row.append('%dm%+d:%s'%(dist,off,'+'.join(sorted(set(r)))))
            row.append('%dm h%+.1f'%(dist,hc-y0)) if dist in (2,10,22,38,58) else None
        print('   %-7s %s'%(side,' | '.join(row)[:900]))

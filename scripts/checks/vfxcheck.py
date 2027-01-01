import os,sys,collections
sys.path.insert(0,os.path.expanduser('~')); import collcheck as C, cs2rw
from packidx import entries
D=C.D
def check(t):
    out=[]
    for p in t['pieces']:
        for d in p['destructs']:
            nf=len(d['collision']['faces']); g=d.get('gates') or []
            n1=len(g[0]['c1']['faces']) if g else 0; n2=len(g[0]['c2']['faces']) if g else 0
            for key,lim in (('vfx_att',nf if nf else n1),('vfx2_att',n2 if g else nf)):
                L=d.get(key) or []
                if len(L)!=len(d.get(key[:-4]) or []): out.append((d['name'],key,'lists %d for %d emitters'%(len(L),len(d.get(key[:-4]) or []))))
                for gi,l in enumerate(L):
                    bad=[x for x in l if x>=lim]
                    if bad: out.append((d['name'],key,'emitter %d: %d of %d face numbers >= %d faces (max %d, e.g. %s)'%(gi,len(bad),len(l),lim,max(l),bad[:4])))
    return out
if __name__=='__main__':
    need={k.lower() for k in C.onmap}; seen=set(); nb=0
    for pk in sorted(os.listdir(D)):
        if not pk.lower().endswith('.pack'): continue
        try: E=entries(D+pk)
        except Exception: continue
        f=None
        for n,s,o in E:
            nl=n.lower()
            if nl.endswith('_tech.cs2.parsed'):
                k=nl.split('\\')[-1][:-16]
                allk=len(sys.argv)>1
                if (k in need or (allk and pk.startswith('crusader'))):
                    f=f or open(D+pk,'rb'); f.seek(o)
                    try: t=cs2rw.read(f.read(s))
                    except Exception: continue
                    seen.add(k); r=check(t)
                    if r:
                        nb+=1; print('%s  [%s]  x%d on map'%(k,pk,C.onmap.get(k,0)) )
                        for x in r[:6]: print('      ',x[0][-22:],x[1],x[2])
    print('techs checked',len(seen),'| with a fire list pointing outside the collision mesh:',nb)

# 22 dec 2026 (11 h) : convention corrigee. Espace tuile : x = pos_x + r.x/2, y = pos_y + r.y, z = pos_z - r.z/2 (z de la tuile inverse par rapport au repere du modele).
# Preuve : 51 paires de batiments du kit jointes par leurs plateformes avec cette convention, 27 avec l'ancienne (z non inverse).
import os,sys,re,pickle,math,numpy as np; sys.path.insert(0,os.path.expanduser('~')); import techdump as T
O,TX=pickle.load(open(os.path.expanduser('~/j24.pkl'),'rb')); H=np.load(os.path.expanduser('~/H24.npy'))
B=[(m.group(1),dict(re.findall(r"(\w+)='([^']+)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",TX)]
def rot(q,v):
    i,j,k,w=q; x,y,z=v; tx=2*(j*z-k*y); ty=2*(k*x-i*z); tz=2*(i*y-j*x); return (x+w*tx+(j*tz-k*ty), y+w*ty+(k*tx-i*tz), z+w*tz+(i*ty-j*tx))
def pt(d,l):
    q=[float(d['orientation_'+c]) for c in 'ijkw']; r=rot(q,l); return (float(d['position_x'])+r[0]/2, float(d['position_y'])+r[1], float(d['position_z'])-r[2]/2)
def pos(d): return float(d['position_x']),float(d['position_y']),float(d['position_z'])
_C={}
def tech(k):
    k=k.lower()
    if k not in _C:
        _C[k]=None
        if k in T.IDX:
            try: _C[k]=T.load(k)
            except Exception: pass
    return _C[k]
def d0(k):
    t=tech(k); return [p['destructs'][0] for p in t['pieces']] if t else []
def hards(k,d): return [[pt(d,(v[0],0,v[2])) for v in l['verts']] for dd in d0(k) for l in dd['lines'] if l['type']==5]
def plats(k,d): return [([pt(d,v) for v in q['verts']],q['flags']) for dd in d0(k) for q in dd['platforms']['polys']]
def inside(x,z,poly):
    c=False
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]
        if (a[-1]>z)!=(b[-1]>z) and x<(b[0]-a[0])*(z-a[-1])/(b[-1]-a[-1])+a[0]: c=not c
    return c
def terrain(x,z):
    r=1024-z; c=x; r0=min(max(int(math.floor(r)),0),1023); c0=min(max(int(math.floor(c)),0),1023); fr=r-r0; fc=c-c0
    return float(H[r0,c0]*(1-fr)*(1-fc)+H[r0,c0+1]*(1-fr)*fc+H[r0+1,c0]*fr*(1-fc)+H[r0+1,c0+1]*fr*fc)
def short(k): return k.replace('crusader_jerusalem_fort_citadelle_','c_').replace('crusader_jerusalem_fort_','').replace('crusader_','')

# Free width for engines on each bridge of a compiled tile: flat relief at deck level and gap between the terrain outlines, across the deck (29 Dec 2026).
# usage: python3 pontmes.py <battlefield folder> [key substring, default bridge_stone]
import os,re,sys,math,numpy as np
sys.path.insert(0,os.path.expanduser('~')); import chmf
BF=sys.argv[1].rstrip('/')+'/'; SUB=sys.argv[2] if len(sys.argv)>2 else 'bridge_stone'
H,_=chmf.decode(open(BF+'hf_height_map.data','rb').read())
def h(x,z):
    r=1024-z; i=int(math.floor(x)); j=int(math.floor(r)); fx=x-i; fz=r-j
    if not (0<=i<1024 and 0<=j<1024): return float('nan')
    return H[j,i]*(1-fx)*(1-fz)+H[j,i+1]*fx*(1-fz)+H[j+1,i]*(1-fx)*fz+H[j+1,i+1]*fx*fz
def outl(fn):
    t=open(BF+fn).read(); return [[(float(a),float(b)) for a,b in re.findall(r"<position x='([^']+)' y='([^']+)'/>",o)] for o in re.findall(r'<OUTLINE>(.*?)</OUTLINE>',t,re.S)]
TO=outl('terrain_outlines.xml'); GO=outl('go_outlines.xml')
def inside(p,poly):
    x,y=p; c=False
    for i in range(len(poly)):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%len(poly)]
        if (y1>y)!=(y2>y) and x<x1+(x2-x1)*(y-y1)/(y2-y1): c=not c
    return c
def steep(p): return any(inside(p,o) for o in TO)
t=open(BF+'building_list.xml',encoding='utf-8',errors='replace').read()
for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",t):
    k=m.group(1)
    if SUB not in k: continue
    d=dict(re.findall(r"(\w+)='([^']*)'",m.group(2))); px,py,pz=(float(d['position_'+c]) for c in 'xyz'); yaw=2*math.atan2(float(d['orientation_j']),float(d['orientation_w']))
    hl=7.365 if '_half' in k else 14.73; rise=0.0
    for a,v in (('ramp_12',math.tan(math.radians(12))),('ramp_15',math.tan(math.radians(15)))):
        if a in k: rise=v
    best=None
    for sgn in (1,-1):
        def W(lx,lz,sgn=sgn):
            rx=lx*math.cos(yaw)+sgn*lz*math.sin(yaw); rz=-sgn*lx*math.sin(yaw)+lz*math.cos(yaw); return (px+rx/2, pz-rz/2)
        ok=sum(1 for s in (-0.6,-0.3,0,0.3,0.6) if abs(h(*W(0,s*hl))-(py+14.5+rise*(s*hl+hl)))<0.6)
        if best is None or ok>best[0]: best=(ok,W)
    ok,W=best; rows=[]
    for s in (-0.8,-0.4,0,0.4,0.8):
        lz=s*hl; deck=py+14.5+rise*(lz+hl); a=b=0.0
        while a>-30 and abs(h(*W(a-0.5,lz))-deck)<0.6: a-=0.5
        while b<30 and abs(h(*W(b+0.5,lz))-deck)<0.6: b+=0.5
        c=e=0.0
        if steep(W(0,lz)): c=e=float('nan')
        else:
            while c>-40 and not steep(W(c-0.5,lz)): c-=0.5
            while e<40 and not steep(W(e+0.5,lz)): e+=0.5
        rows.append((b-a, e-c, any(inside(W(0,lz),o) for o in GO)))
    print('%-34s TEd X %7.1f Y %7.1f h %6.2f rot %6.1f | deck on relief %d/5 | flat width m %s | gap between terrain outlines m %s | go zone on axis %s'%(k.replace('crusader_jerusalem_fort_',''),2*px,2*(1024-pz),py,math.degrees(yaw)%360,ok,[round(r[0]) for r in rows],['%.0f'%r[1] for r in rows],''.join('y' if r[2] else 'n' for r in rows)))

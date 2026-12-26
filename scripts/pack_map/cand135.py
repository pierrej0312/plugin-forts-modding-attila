import os,re,math,sys,techdump as T
t=open(os.path.expanduser('~/mnt/assembly_kit/working_data/terrain/tiles/battle/assembly_kit/jerusalem/battlefield/building_list.xml'),'rb').read().decode('latin-1')
B=[(m.group(1),dict(re.findall(r"(\w+)='([^']+)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",t)]
def rot(q,v):
    i,j,k,w=q; x,y,z=v; tx=2*(j*z-k*y); ty=2*(k*x-i*z); tz=2*(i*y-j*x); return (x+w*tx+(j*tz-k*ty), y+w*ty+(k*tx-i*tz), z+w*tz+(i*ty-j*tx))
def ted(d,l):   # TEd metres (X, Y)
    q=[float(d['orientation_'+c]) for c in 'ijkw']; r=rot(q,l); return (2*float(d['position_x'])+r[0], 2*(1024-float(d['position_z']))+r[2])
def outl(k,d):
    try: tt=T.load(k.lower())
    except Exception: return []
    return [[ted(d,(v[0],0,v[2])) for v in l['verts']] for p in tt['pieces'] for l in p['destructs'][0]['lines'] if l['type']==5]
def place(P,X,Y,deg):
    a=math.radians(deg); return [(X+x*math.cos(a)+z*math.sin(a), Y+(-x*math.sin(a)+z*math.cos(a))) for x,z in P]
N=[]
for k,d in B:
    X,Y=2*float(d['position_x']),2*(1024-float(d['position_z']))
    if math.hypot(X-490,Y-1075)<70 and 'gate_elbow' not in k and not (k.endswith('fort_gateway')):
        for P in outl(k,d):
            if len(P)>=3: N.append((k.replace('crusader_jerusalem_fort_','').replace('citadelle_','c_'),P))
print('voisins avec contour',sorted({n for n,_ in N}))
def segd(p,a,b):
    ax,ay=a;bx,by=b;px,py=p;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L));return math.hypot(px-ax-t*dx,py-ay-t*dy)
def inside(p,P):
    c=False
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
def dist(P,Q):
    if any(inside(p,Q) for p in P) or any(inside(q,P) for q in Q): return 0.0
    return min(min(segd(p,Q[i],Q[(i+1)%len(Q)]) for p in P for i in range(len(Q))), min(segd(q,P[i],P[(i+1)%len(P)]) for q in Q for i in range(len(P))))
GO=[[(v[0],v[2]) for v in l['verts']] for p in T.load('crusader_jerusalem_fort_gateway')['pieces'] for l in p['destructs'][0]['lines'] if l['type']==5]
print('contours de la porte (modele):',[[ (round(x,2),round(z,2)) for x,z in P] for P in GO])

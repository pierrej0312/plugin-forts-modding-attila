import bpy,sys,os
a,b=sys.argv[sys.argv.index('--')+1:][:2]
def load(f):
    bpy.ops.wm.open_mainfile(filepath=f); R={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        R[o.name]=(len(o.data.vertices),[tuple(round(c,5) for c in v.co) for v in o.data.vertices],{l.name:[tuple(round(c,5) for c in d.uv) for d in l.data] for l in o.data.uv_layers})
    return R
A=load(a); B=load(b); ok=True
for n in sorted(set(A)|set(B)):
    if n not in A or n not in B: print('OBJET',n,'present', n in A, n in B); ok=False; continue
    if A[n][1]!=B[n][1]: print('GEOMETRIE differente',n); ok=False
    for l in A[n][2]:
        if A[n][2][l]!=B[n][2].get(l): 
            x=A[n][2][l]; y=B[n][2].get(l) or []
            print('UV differentes',n,l,'loops',len(x),len(y),'ecart max',max((abs(p[0]-q[0])+abs(p[1]-q[1]) for p,q in zip(x,y)),default=-1)); ok=False
print('IDENTIQUE' if ok else 'DIFFERENT', os.path.basename(b)); os._exit(0)

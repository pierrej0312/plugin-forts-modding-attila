# CS2 brut (export 3ds Max) : lecture/ecriture du maillage (type 7), autres blocs gardes tels quels. Port de wce_formats/src/cas2.rs.
import struct
class R:
    def __init__(s,b,p=0): s.b=b; s.p=p
    def u32(s): v=struct.unpack_from('<I',s.b,s.p)[0]; s.p+=4; return v
    def f32(s): v=struct.unpack_from('<f',s.b,s.p)[0]; s.p+=4; return v
    def fl(s,n): v=list(struct.unpack_from('<%df'%n,s.b,s.p)); s.p+=4*n; return v
    def st(s): n=struct.unpack_from('<H',s.b,s.p)[0]; s.p+=2; v=s.b[s.p:s.p+2*n].decode('utf-16le'); s.p+=2*n; return v
    def li(s,f): return [f() for _ in range(s.u32())]
def track(r):
    if r.u32()==0: return None
    t=r.u32(); a=r.u32(); b=r.f32(); keys=r.li(r.f32); w={8:1,0:1,3:3}.get(t,4)
    if t in (8,):
        vals=r.li(lambda:[r.u32()])
    else: vals=r.li(lambda:r.fl(w))
    return dict(t=t,a=a,b=b,keys=keys,vals=vals)
def meta(r):
    S=r.li(lambda:(r.st(),r.li(r.st))); T=[]
    for t in (8,0,3,9): T.append(r.li(lambda:(r.st(),track(r))))
    return dict(strings=S,tracks=T)
def mesh(r,v):
    m=dict(name=r.st(),s2=r.st(),s3=r.st(),u=r.u32())
    m['meta']=meta(r) if v>=1.04 else None
    m['prop']=None
    if v>=1.13:
        if r.u32()!=0:
            t=r.u32(); assert t==11; m['prop']=dict(a=r.u32(),b=r.f32(),l=r.li(r.f32),boxes=r.li(lambda:r.fl(6)))
    m['l1']=r.li(r.u32); m['l2']=r.li(r.u32)
    def vert():
        p=r.fl(3); n=r.fl(3); c=r.fl(4); uv=r.li(lambda:r.fl(3))
        if v>=1.03: assert r.u32()==0
        return (p,n,c,uv)
    m['verts']=r.li(vert); m['groups']=r.li(lambda:(r.li(lambda:[r.u32(),r.u32(),r.u32()]),r.u32())); m['tail']=r.u32(); return m
def parse(b):
    assert b[:4]==b'\x01\x32\x53\x43'; p=4; out=dict(version=None,chunks=[])
    while p+8<=len(b):
        size,kind=struct.unpack_from('<II',b,p); raw=b[p:p+size]; c=dict(kind=kind,raw=raw)
        if kind==0: out['version']=struct.unpack_from('<f',b,p+8)[0]
        if kind==7:
            r=R(b,p+8); c['mesh']=mesh(r,out['version']); c['ok']=(r.p==p+size)
        out['chunks'].append(c); p+=size
    out['rest']=b[p:]; return out
class Wr:
    def __init__(s): s.o=bytearray()
    def u32(s,v): s.o+=struct.pack('<I',v)
    def f32(s,v): s.o+=struct.pack('<f',v)
    def fl(s,v): s.o+=struct.pack('<%df'%len(v),*v)
    def st(s,v): e=v.encode('utf-16le'); s.o+=struct.pack('<H',len(e)//2)+e
def w_track(w,t):
    if t is None: w.u32(0); return
    w.u32(1); w.u32(t['t']); w.u32(t['a']); w.f32(t['b']); w.u32(len(t['keys'])); w.fl(t['keys']); w.u32(len(t['vals']))
    for v in t['vals']:
        if t['t']==8: w.u32(v[0])
        else: w.fl(v)
def w_meta(w,m):
    w.u32(len(m['strings']))
    for k,l in m['strings']:
        w.st(k); w.u32(len(l))
        for x in l: w.st(x)
    for T in m['tracks']:
        w.u32(len(T))
        for k,t in T: w.st(k); w_track(w,t)
def w_mesh(m,v):
    w=Wr(); w.st(m['name']); w.st(m['s2']); w.st(m['s3']); w.u32(m['u'])
    if v>=1.04: w_meta(w,m['meta'])
    if v>=1.13:
        if m['prop'] is None: w.u32(0)
        else:
            p=m['prop']; w.u32(1); w.u32(11); w.u32(p['a']); w.f32(p['b']); w.u32(len(p['l'])); w.fl(p['l']); w.u32(len(p['boxes']))
            for b in p['boxes']: w.fl(b)
    for l in (m['l1'],m['l2']):
        w.u32(len(l))
        for x in l: w.u32(x)
    w.u32(len(m['verts']))
    for p,n,c,uv in m['verts']:
        w.fl(p); w.fl(n); w.fl(c); w.u32(len(uv))
        for u in uv: w.fl(u)
        if v>=1.03: w.u32(0)
    w.u32(len(m['groups']))
    for faces,mat in m['groups']:
        w.u32(len(faces))
        for f in faces: w.u32(f[0]); w.u32(f[1]); w.u32(f[2])
        w.u32(mat)
    w.u32(m['tail']); return struct.pack('<II',len(w.o)+8,7)+bytes(w.o)
def build(d):
    out=bytearray(b'\x01\x32\x53\x43')
    for c in d['chunks']: out+= w_mesh(c['mesh'],d['version']) if c['kind']==7 else c['raw']
    return bytes(out)+d['rest']

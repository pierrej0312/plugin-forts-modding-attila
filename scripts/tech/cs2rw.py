# Lecture / ecriture complete d'un .cs2.parsed (v13 Attila ; v11 lu aussi sans les VFX).
# Ordre des champs verifie sur eastern_fort_straight_tech (voir docs/15). Faces de collision gardees brutes (81 octets).
import struct
class R:
    def __init__(s,b): s.b=b; s.p=0
    def u32(s): v=struct.unpack_from('<I',s.b,s.p)[0]; s.p+=4; return v
    def u16(s): v=struct.unpack_from('<H',s.b,s.p)[0]; s.p+=2; return v
    def u8(s): v=s.b[s.p]; s.p+=1; return v
    def f(s,n): v=list(struct.unpack_from('<%df'%n,s.b,s.p)); s.p+=4*n; return v
    def raw(s,n): v=s.b[s.p:s.p+n]; s.p+=n; return v
    def us(s): n=s.u16(); v=s.b[s.p:s.p+2*n].decode('utf-16le'); s.p+=2*n; return v
class W:
    def __init__(s): s.o=bytearray()
    def u32(s,v): s.o+=struct.pack('<I',v)
    def u16(s,v): s.o+=struct.pack('<H',v)
    def u8(s,v): s.o+=bytes([v])
    def f(s,v): s.o+=struct.pack('<%df'%len(v),*v)
    def raw(s,v): s.o+=v
    def us(s,v): e=v.encode('utf-16le'); s.u16(len(e)//2); s.o+=e
# --- elements
def r_node(r): return {'name':r.us(),'m':r.f(16)}
def w_node(w,x): w.us(x['name']); w.f(x['m'])
def r_coll(r):
    d={'name':r.us(),'node_index':r.u32(),'u2':r.u32()}; nv=r.u32(); d['verts']=[r.f(3) for _ in range(nv)]
    nf=r.u32(); d['faces']=[r.raw(81) for _ in range(nf)]; return d
def w_coll(w,d):
    w.us(d['name']); w.u32(d['node_index']); w.u32(d['u2']); w.u32(len(d['verts']))
    for v in d['verts']: w.f(v)
    w.u32(len(d['faces']))
    for fc in d['faces']: w.raw(fc)
def face81(verts_idx, face_id, extra=None):
    # Construit une face au format observe : u32 id, u8 0, 3 x u32 sommets, puis 64 octets (aretes ; contenu a reproduire, voir make_faces)
    raise NotImplementedError
def r_line(r):
    d={'name':r.us()}; nv=r.u32(); d['verts']=[r.f(3) for _ in range(nv)]; d['type']=r.u32(); return d
def w_line(w,d):
    w.us(d['name']); w.u32(len(d['verts']))
    for v in d['verts']: w.f(v)
    w.u32(d['type'])
def r_nogo(r): n=r.u32(); return [(r.f(2),r.u32()) for _ in range(n)]
def w_nogo(w,d):
    w.u32(len(d))
    for xy,t in d: w.f(xy); w.u32(t)
def r_platforms(r):
    n=r.u32(); polys=[]
    for _ in range(n):
        nrm=r.f(3); nv=r.u32(); v=[r.f(3) for _ in range(nv)]; fl=[r.u8(),r.u8(),r.u8()]
        polys.append({'normal':nrm,'verts':v,'flags':fl})
    return {'polys':polys,'parent':r.u32()}
def w_platforms(w,d):
    w.u32(len(d['polys']))
    for p in d['polys']:
        w.f(p['normal']); w.u32(len(p['verts']))
        for v in p['verts']: w.f(v)
        for x in p['flags']: w.u8(x)
    w.u32(d['parent'])
def r_soft(r): return {'name':r.us(),'m':r.f(16),'id':r.u16(),'r':r.f(1),'h':r.f(1)}
def w_soft(w,d): w.us(d['name']); w.f(d['m']); w.u16(d['id']); w.f(d['r']); w.f(d['h'])
def r_fref(r): return {'key':r.us(),'file':r.us(),'m':r.f(16),'u':r.u16()}
def w_fref(w,d): w.us(d['key']); w.us(d['file']); w.f(d['m']); w.u16(d['u'])
def r_efl(r): return {'name':r.us(),'action':r.u32(),'start':r.f(3),'end':r.f(3),'dir':r.f(3),'parent':r.u32()}
def w_efl(w,d): w.us(d['name']); w.u32(d['action']); w.f(d['start']); w.f(d['end']); w.f(d['dir']); w.u32(d['parent'])
def r_att(r): n=r.u32(); return [r.u16() for _ in range(n)]
def w_att(w,d):
    w.u32(len(d))
    for x in d: w.u16(x)
LIST=lambda rf: (lambda r: [rf(r) for _ in range(r.u32())])
def WLIST(wf):
    def g(w,L):
        w.u32(len(L))
        for x in L: wf(w,x)
    return g
def r_special(r): return (r_coll(r),r_coll(r))
def w_special(w,x): w_coll(w,x[0]); w_coll(w,x[1])
# Ordre des champs d'un niveau de destruction : celui de rpfm_lib (cs2_parsed/versions/v13.rs, dans WCE), verifie a l'octet.
def r_gate(r): return {"c1": r_coll(r), "c2": r_coll(r), "uk1": r.u32(), "uk2": r.u32()}
def w_gate(w, g): w_coll(w, g["c1"]); w_coll(w, g["c2"]); w.u32(g["uk1"]); w.u32(g["uk2"])
def r_dline(r): return {"name": r.us(), "start": r.f(2), "end": r.f(2), "dir": r.f(2)}
def w_dline(w, x): w.us(x["name"]); w.f(x["start"]); w.f(x["end"]); w.f(x["dir"])
VFX=[('vfx',r_node,w_node),('vfx2',r_node,w_node),('vfx_att',r_att,w_att),('vfx2_att',r_att,w_att)]
def r_destruct(r,ver):
    d={'name':r.us(),'index':r.u32(),'collision':r_coll(r)}
    d['windows']=r.u32(); d['doors']=r.u32()                 # compteurs (i32)
    d['gates']=LIST(r_gate)(r)                               # collisions de porte (ouverte / fermee ?)
    d['lines']=LIST(r_line)(r)                               # contours : hard, ground_ad...
    d['pipes']=LIST(r_line)(r)
    d['nogo']=LIST(r_nogo)(r)                                # "orange thingies"
    d['platforms']=r_platforms(r); d['bbox']=r.f(6)          # platforms['parent'] = uk_2 de rpfm
    d['cannons']=r.u32()                                     # compteur
    d['arrow_emitters']=LIST(r_node)(r)
    d['docking']=r.u32()                                     # docking_points (compteur)
    d['soft']=LIST(r_soft)(r)
    d['vfx_emitters']=LIST(r_node)(r)
    d['file_refs']=LIST(r_fref)(r); d['eflines']=LIST(r_efl)(r)
    d['docking_lines']=LIST(r_dline)(r)
    if ver>=13:
        for k,rf,_ in VFX: d[k]=LIST(rf)(r)
    return d
def w_destruct(w,d,ver):
    w.us(d['name']); w.u32(d['index']); w_coll(w,d['collision'])
    w.u32(d['windows']); w.u32(d['doors']); WLIST(w_gate)(w,d['gates'])
    WLIST(w_line)(w,d['lines']); WLIST(w_line)(w,d['pipes']); WLIST(w_nogo)(w,d['nogo'])
    w_platforms(w,d['platforms']); w.f(d['bbox']); w.u32(d['cannons'])
    WLIST(w_node)(w,d['arrow_emitters']); w.u32(d['docking']); WLIST(w_soft)(w,d['soft'])
    WLIST(w_node)(w,d['vfx_emitters']); WLIST(w_fref)(w,d['file_refs']); WLIST(w_efl)(w,d['eflines'])
    WLIST(w_dline)(w,d['docking_lines'])
    if ver>=13:
        for k,_,wf in VFX: WLIST(wf)(w,d[k])
def read(b):
    r=R(b); d={'version':r.u32(),'bbox':r.f(6),'flag':r_node(r),'reserved':r.u32(),'pieces':[]}
    for _ in range(r.u32()):
        pc={'name':r.us(),'placement':r_node(r),'parent':r.u32()}
        pc['destructs']=[r_destruct(r,d['version']) for _ in range(r.u32())]
        pc['reserved']=r.u32(); d['pieces'].append(pc)
    assert r.p==len(b), ('reste', len(b)-r.p)
    return d
def write(d):
    w=W(); w.u32(d['version']); w.f(d['bbox']); w_node(w,d['flag']); w.u32(d['reserved']); w.u32(len(d['pieces']))
    for pc in d['pieces']:
        w.us(pc['name']); w_node(w,pc['placement']); w.u32(pc['parent']); w.u32(len(pc['destructs']))
        for de in pc['destructs']: w_destruct(w,de,d['version'])
        w.u32(pc['reserved'])
    return bytes(w.o)

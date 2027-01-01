import struct, json, os
SPEC=json.load(open(os.path.expanduser('~/spec_db.json')))
class R:
    def __init__(s,b): s.b=b; s.i=0
    def take(s,n): v=s.b[s.i:s.i+n]; assert len(v)==n; s.i+=n; return v
    def u8(s): return s.take(1)[0]
    def u16(s): return struct.unpack('<H',s.take(2))[0]
    def i32(s): return struct.unpack('<i',s.take(4))[0]
    def u32(s): return struct.unpack('<I',s.take(4))[0]
    def f32(s): return struct.unpack('<f',s.take(4))[0]
def rd(r,ty):
    if isinstance(ty,list):
        n=r.u32(); return [[rd(r,t) for _,t in ty[1]] for _ in range(n)]
    if ty=='StringU8': n=r.u16(); return r.take(n).decode('utf8')
    if ty=='StringU16': n=r.u16(); return r.take(2*n).decode('utf-16-le')
    if ty=='OptionalStringU8':
        f=r.u8(); assert f in (0,1); return rd(r,'StringU8') if f else None
    if ty=='Boolean': v=r.u8(); assert v in (0,1); return bool(v)
    if ty=='I32': return r.i32()
    if ty=='F32': return r.f32()
    raise ValueError(ty)
def wr(ty,v):
    if isinstance(ty,list): return struct.pack('<I',len(v))+b''.join(wr(t,x) for (_,t),x in zip(ty[1],row) for row in [r] ) if False else struct.pack('<I',len(v))+b''.join(b''.join(wr(t,x) for (_,t),x in zip(ty[1],row)) for row in v)
    if ty=='StringU8': e=v.encode('utf8'); return struct.pack('<H',len(e))+e
    if ty=='StringU16': return struct.pack('<H',len(v))+v.encode('utf-16-le')
    if ty=='OptionalStringU8': return b'\0' if v is None else b'\1'+wr('StringU8',v)
    if ty=='Boolean': return bytes([1 if v else 0])
    if ty=='I32': return struct.pack('<i',v)
    if ty=='F32': return struct.pack('<f',v)
    raise ValueError(ty)
def parse(b, table):
    r=R(b); head=b''
    if b[:4]==b'\xfd\xfe\xfc\xff':
        r.take(4); n=r.u16(); r.take(2*n)
    ver=0
    if r.b[r.i:r.i+4]==b'\xfc\xfd\xfe\xff': r.take(4); ver=r.i32()
    r.u8(); nrows=r.u32(); head=b[:r.i-4]
    fields=SPEC[table][str(ver)]
    rows=[[rd(r,t) for _,t in fields] for _ in range(nrows)]
    assert r.i==len(b), ('reste', len(b)-r.i)
    return head, ver, fields, rows
def build(head, fields, rows):
    return head+struct.pack('<I',len(rows))+b''.join(b''.join(wr(t,v) for (_,t),v in zip(fields,row)) for row in rows)

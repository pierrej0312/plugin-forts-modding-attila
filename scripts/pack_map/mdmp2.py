# full or mini dump reader with mmap (26 Dec 2026)
import struct,sys,os,mmap,bisect
class Dump:
    def __init__(s,p):
        s.f=open(p,'rb'); s.b=b=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ); assert b[:4]==b'MDMP'
        n,dr=struct.unpack_from('<II',b,8); s.streams={}
        for i in range(n):
            t,sz,rva=struct.unpack_from('<III',b,dr+12*i)
            if t: s.streams[t]=(sz,rva)
        s.mods=[]; sz,rva=s.streams[4]; c=struct.unpack_from('<I',b,rva)[0]
        for i in range(c):
            o=rva+4+108*i; base,size,chk,ts,nrva=struct.unpack_from('<QIIII',b,o); ln=struct.unpack_from('<I',b,nrva)[0]; s.mods.append((base,size,b[nrva+4:nrva+4+ln].decode('utf-16-le'),ts))
        s.mods.sort(); s.mem=[]
        if 5 in s.streams:
            sz,rva=s.streams[5]; c=struct.unpack_from('<I',b,rva)[0]
            for i in range(c): st,ms,mr=struct.unpack_from('<QII',b,rva+4+16*i); s.mem.append((st,ms,mr))
        if 9 in s.streams:
            sz,rva=s.streams[9]; c,base=struct.unpack_from('<QQ',b,rva); o=base
            for i in range(c): st,ms=struct.unpack_from('<QQ',b,rva+16+16*i); s.mem.append((st,ms,o)); o+=ms
        s.mem.sort(); s.starts=[m[0] for m in s.mem]
        sz,rva=s.streams[6]; s.tid=struct.unpack_from('<I',b,rva)[0]; s.code,s.fl,_,s.addr,s.np=struct.unpack_from('<IIQQI',b,rva+8); s.params=struct.unpack_from('<%dQ'%s.np,b,rva+8+32)
        csz,crva=struct.unpack_from('<II',b,rva+8+152); R=struct.unpack_from('<12I',b,crva+156); s.reg=dict(zip('edi esi ebx edx ecx eax ebp eip cs eflags esp ss'.split(),R))
    def read(s,a,n):
        i=bisect.bisect_right(s.starts,a)-1
        if i<0: return None
        st,ms,o=s.mem[i]
        if a>=st+ms: return None
        m=min(n,st+ms-a); return s.b[o+a-st:o+a-st+m]
    def u32(s,a):
        d=s.read(a,4); return struct.unpack('<I',d)[0] if d and len(d)==4 else None
    def mod(s,a):
        for base,size,name,ts in s.mods:
            if base<=a<base+size: return name.split('\\')[-1],a-base
        return None
    def cstr(s,a,n=120):
        d=s.read(a,n)
        if not d: return None
        e=d.find(b'\0'); d=d[:e if e>=0 else n]
        return d.decode('latin1') if len(d)>=4 and all(32<=c<127 for c in d) else None

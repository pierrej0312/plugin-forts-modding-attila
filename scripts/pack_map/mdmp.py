import struct,sys,os,bisect
class Dump:
    def __init__(s,p):
        s.b=b=open(p,'rb').read(); assert b[:4]==b'MDMP'
        n,dr=struct.unpack_from('<II',b,8); s.streams={}
        for i in range(n):
            t,sz,rva=struct.unpack_from('<III',b,dr+12*i); s.streams[t]=(sz,rva)
        s.mods=[]
        sz,rva=s.streams[4]; c=struct.unpack_from('<I',b,rva)[0]
        for i in range(c):
            o=rva+4+108*i; base,size,chk,ts,nrva=struct.unpack_from('<QIIII',b,o); ln=struct.unpack_from('<I',b,nrva)[0]
            s.mods.append((base,size,b[nrva+4:nrva+4+ln].decode('utf-16-le'),ts))
        s.mods.sort(); s.mem=[]
        if 5 in s.streams:
            sz,rva=s.streams[5]; c=struct.unpack_from('<I',b,rva)[0]
            for i in range(c):
                st,ms,mr=struct.unpack_from('<QII',b,rva+4+16*i); s.mem.append((st,ms,mr))
        if 9 in s.streams:
            sz,rva=s.streams[9]; c,base=struct.unpack_from('<QQ',b,rva); o=base
            for i in range(c):
                st,ms=struct.unpack_from('<QQ',b,rva+16+16*i); s.mem.append((st,ms,o)); o+=ms
        s.mem.sort()
        sz,rva=s.streams[6]; s.tid=struct.unpack_from('<I',b,rva)[0]; s.code,s.fl,_,s.addr,s.np=struct.unpack_from('<IIQQI',b,rva+8); s.params=struct.unpack_from('<%dQ'%s.np,b,rva+8+32)
        csz,crva=struct.unpack_from('<II',b,rva+8+152); R=struct.unpack_from('<12I',b,crva+156); s.reg=dict(zip('edi esi ebx edx ecx eax ebp eip cs eflags esp ss'.split(),R))
    def read(s,a,n):
        for st,ms,o in s.mem:
            if st<=a<st+ms:
                m=min(n,st+ms-a); return s.b[o+a-st:o+a-st+m]
        return None
    def u32(s,a):
        d=s.read(a,4); return struct.unpack('<I',d)[0] if d and len(d)==4 else None
    def mod(s,a):
        for base,size,name,ts in s.mods:
            if base<=a<base+size: return name.split('\\')[-1],a-base
        return None
if __name__=='__main__':
    d=Dump(sys.argv[1]); print('exception %08x at %08x params %s thread %d'%(d.code,d.addr,[hex(x) for x in d.params],d.tid)); print('fault in',d.mod(d.addr)); print({k:hex(v) for k,v in d.reg.items()})
    print('modules',len(d.mods),'memory ranges',len(d.mem))
    esp=d.reg['esp']; out=[]
    for i in range(0,6000):
        v=d.u32(esp+4*i)
        if v is None: break
        m=d.mod(v)
        if m and m[0].lower() in('empire.retail.dll','attila.exe'): out.append((4*i,m[0],m[1]))
    print('stack words pointing into the game code:',len(out))
    for o,n,r in out[:60]: print('   esp+%04x %s+0x%x'%(o,n,r))

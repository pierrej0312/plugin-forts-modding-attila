from minidump.minidumpfile import MinidumpFile
import struct,re,sys
def run(f,depth=0x1800):
    m=MinidumpFile.parse(f); rec=m.exception.exception_records[0]; e=rec.ExceptionRecord
    d=open(f,'rb'); d.seek(rec.ThreadContext.Rva); ctx=d.read(rec.ThreadContext.DataSize)
    R=dict(zip(('Edi','Esi','Ebx','Edx','Ecx','Eax','Ebp','Eip','Cs','Fl','Esp'),struct.unpack('<11I',ctx[0x9c:0x9c+44])))
    mods=[(md.baseaddress,md.size,md.name.split('\\')[-1]) for md in m.modules.modules]
    def w(x):
        for b,s,n in mods:
            if b<=x<b+s: return '%s+%x'%(n,x-b)
    r=m.get_reader()
    print('==',f,str(e.ExceptionCode).split('.')[-1],w(e.ExceptionAddress),[hex(x) for x in e.ExceptionInformation[:e.NumberParameters]])
    print('  ',{k:hex(v) for k,v in R.items() if k not in('Cs','Fl')})
    st=r.read(R['Esp'],depth); out=[]; S=[]
    for i in range(0,len(st)-3,4):
        v=struct.unpack('<I',st[i:i+4])[0]; x=w(v)
        if x and x.lower().startswith(('empire.retail.dll','attila.exe')) and 0x1000<=int(x.split('+')[1],16)<0x1aefb58: out.append(x.split('+')[1])
        if v>0x10000:
            try:
                b=r.read(v,200)
                mm=re.match(rb'[ -~]{6,}',b) 
                if mm and mm.group(0)[:160] not in S: S.append(mm.group(0)[:160])
                mm=re.match(rb'(?:[ -~]\x00){6,}',b)
                if mm:
                    t=mm.group(0).decode('utf-16le')[:160].encode()
                    if t not in S: S.append(t)
            except Exception: pass
    print('   pile:',out[:28])
    for k in ('Eax','Ebx','Ecx','Edx','Esi','Edi'):
        try:
            b=r.read(R[k],64); print('   ',k,b[:48].hex())
        except Exception: pass
    for s in S[:40]: print('     ',s)
for f in sys.argv[1:]: run(f)

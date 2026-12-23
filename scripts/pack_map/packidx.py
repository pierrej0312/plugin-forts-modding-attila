import struct
def index(p):
    f=open(p,'rb'); f.read(8); pfc,pfs,fc,isz,ts=struct.unpack('<5I',f.read(20)); f.read(pfs)
    data=f.read(isz); out=[]; i=0
    for _ in range(fc):
        size,=struct.unpack('<I',data[i:i+4]); i+=4
        j=data.index(b'\0',i); out.append((data[i:j].decode('latin1'),size)); i=j+1
    assert i==isz, (i,isz)
    return out

def entries(p):
    f=open(p,'rb'); f.read(8); pfc,pfs,fc,isz,ts=struct.unpack('<5I',f.read(20))
    off=28+pfs+isz; out=[]
    for n,s in index(p): out.append((n,s,off)); off+=s
    return out
def read(p,name):
    for n,s,o in entries(p):
        if n==name:
            f=open(p,'rb'); f.seek(o); return f.read(s)

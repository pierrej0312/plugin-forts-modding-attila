# 20 dec : retire le niveau de mip le plus grand des .dds de plus de 2048 px (DXT1/3/5, ATI2/BC5, sans recompression).
import struct
BS={b'DXT1':8,b'DXT3':16,b'DXT5':16,b'ATI2':16,b'BC5U':16,b'ATI1':8,b'BC4U':8}
def info(b):
    if b[:4]!=b'DDS ': return None
    h,w,mips=struct.unpack('<III',b[12:16]+b[16:20]+b[28:32]); fcc=b[84:88]; caps2=struct.unpack('<I',b[112:116])[0]
    return h,w,max(mips,1),fcc,caps2
def msize(w,h,bs): return max(1,(w+3)//4)*max(1,(h+3)//4)*bs
def reduit(b):
    i=info(b)
    if not i: return None,'pas dds'
    h,w,mips,fcc,caps2=i
    if max(w,h)<=2048: return None,'petite'
    if fcc not in BS: return None,'format %r'%fcc
    if caps2 & 0x200: return None,'cubemap'
    if mips<2: return None,'sans mips'
    bs=BS[fcc]; tot=sum(msize(max(1,w>>k),max(1,h>>k),bs) for k in range(mips))
    if 128+tot!=len(b): return None,'taille inattendue %d/%d'%(128+tot,len(b))
    top=msize(w,h,bs); hd=bytearray(b[:128])
    struct.pack_into('<I',hd,12,max(1,h>>1)); struct.pack_into('<I',hd,16,max(1,w>>1)); struct.pack_into('<I',hd,28,mips-1)
    if struct.unpack('<I',hd[8:12])[0] & 0x80000: struct.pack_into('<I',hd,20,msize(max(1,w>>1),max(1,h>>1),bs))
    return bytes(hd)+b[128+top:],'%dx%d %s -> %dx%d'%(w,h,fcc.decode(),w>>1,h>>1)

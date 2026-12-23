# CHMF (hf_height_map.data) : decodeur, d'apres docs/formats/tile_binary.md du WCE
import struct,math,numpy as np
def decode(b):
    assert b[:4]==b'CHMF'; ver,w,h,cx,cy=struct.unpack_from('<5I',b,4); mn,mx=struct.unpack_from('<2f',b,24); p=32
    if ver==5: p+=4
    nr=struct.unpack_from('<I',b,p)[0]; p+=4; regs=[struct.unpack_from('<4I',b,p+16*i) for i in range(nr)]; p+=16*nr
    H=np.zeros((h,w),np.float32)
    for (x0,y0,x1,y1) in regs:
        p+=4; nb,ds=struct.unpack_from('<2I',b,p); p+=8; offs=struct.unpack_from('<%dI'%nb,b,p); p+=4*nb; data=b[p:p+ds]; p+=ds
        rw=(x1-x0)*cx; rh=(y1-y0)*cy; rw=min(rw+1,w-x0*cx) if x1*cx+1>=w else rw; rh=min(rh+1,h-y0*cy) if y1*cy+1>=h else rh
        bx=math.ceil(rw/16) if rw%16!=1 else rw//16+1; by=math.ceil(rh/16) if rh%16!=1 else rh//16+1
        for bi in range(min(nb,bx*by)):
            X=(bi%bx)*16; Y=(bi//bx)*16; bw=min(16,rw-X); bh=min(16,rh-Y); n=bw*bh; q=offs[bi]; k=data[q]; q+=1
            if k==0: v=np.full(n,struct.unpack_from('<H',data,q)[0])
            elif k<=127:
                pal=np.frombuffer(data,'<u2',k+1,q); q+=2*(k+1); bits=max(1,math.ceil(math.log2(k+1)))
                raw=int.from_bytes(data[q:q+(n*bits+7)//8+1],'little'); v=np.array([pal[min((raw>>(i*bits))&((1<<bits)-1),k)] for i in range(n)])
            elif k<=142:
                base=struct.unpack_from('<H',data,q)[0]; q+=2; bits=k-127
                raw=int.from_bytes(data[q:q+(n*bits+7)//8+1],'little'); v=np.array([base+((raw>>(i*bits))&((1<<bits)-1)) for i in range(n)])
            else: v=np.frombuffer(data,'<u2',n,q)
            H[y0*cy+Y:y0*cy+Y+bh, x0*cx+X:x0*cx+X+bw]=(mn+(mx-mn)*v.astype(np.float64)/65535).reshape(bh,bw)
    return H,(ver,w,h,cx,cy,mn,mx,regs)

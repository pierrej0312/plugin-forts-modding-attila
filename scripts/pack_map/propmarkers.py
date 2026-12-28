# prop_marker.markers of a compiled tile (27 Dec 2026): records of 96 bytes (16 floats = matrix rows, translation in row 4, tile coordinates; then 32 bytes of options), then the key table.
import struct
def read(b):
    j=132; ver,cnt=struct.unpack_from('<2I',b,124); R=[]
    for r in range(cnt): R.append((struct.unpack_from('<16f',b,j+96*r), b[j+96*r+64:j+96*r+96]))
    k=j+96*cnt; nk=struct.unpack_from('<H',b,k)[0]; k+=2; K={}
    for _ in range(nk):
        one,l=struct.unpack_from('<2H',b,k); k+=4; name=b[k:k+2*l].decode('utf-16-le'); k+=2*l; n=struct.unpack_from('<I',b,k)[0]; k+=4; K[name]=list(struct.unpack_from('<%dI'%n,b,k)); k+=4*n
    return R,K,k

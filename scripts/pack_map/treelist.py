# tree_list.bin of a compiled tile: 'FASTBIN0', u16 version, u32 species; per species: u16 length, name, u32 count, count x (3 floats x, z?, y?, 2 bytes)
import struct,collections
def parse(b):
    assert b[:8]==b'FASTBIN0'; ver=struct.unpack_from('<H',b,8)[0]; n=struct.unpack_from('<I',b,10)[0]; i=14; out=collections.OrderedDict()
    for _ in range(n):
        l=struct.unpack_from('<H',b,i)[0]; i+=2; name=b[i:i+l].decode('latin1'); i+=l; c=struct.unpack_from('<I',b,i)[0]; i+=4; rec=[]
        for _ in range(c): rec.append(struct.unpack_from('<3f2B',b,i)); i+=14
        out[name]=rec
    return ver,out,i

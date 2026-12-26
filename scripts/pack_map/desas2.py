import struct,sys
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
d=open('empire.retail.dll','rb').read()
pe=struct.unpack('<I',d[0x3c:0x40])[0]; ns=struct.unpack('<H',d[pe+6:pe+8])[0]; osz=struct.unpack('<H',d[pe+20:pe+22])[0]
secs=[]; o=pe+24+osz
for i in range(ns):
    n,vs,va,rs,ra=struct.unpack('<8sIIII',d[o:o+24]); secs.append((va,vs,ra,rs)); o+=40
off=lambda rva:[ra+rva-va for va,vs,ra,rs in secs if va<=rva<va+vs][0]
def fn(start,size):
    md=Cs(CS_ARCH_X86,CS_MODE_32)
    return [(i.address-0x10000000,i.mnemonic,i.op_str) for i in md.disasm(d[off(start):off(start)+size],0x10000000+start)]

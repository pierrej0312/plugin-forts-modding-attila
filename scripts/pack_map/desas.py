import struct,sys
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
d=open('empire.retail.dll','rb').read()
pe=struct.unpack('<I',d[0x3c:0x40])[0]; ns=struct.unpack('<H',d[pe+6:pe+8])[0]; osz=struct.unpack('<H',d[pe+20:pe+22])[0]
secs=[]; o=pe+24+osz
for i in range(ns):
    n,vs,va,rs,ra=struct.unpack('<8sIIII',d[o:o+24]); secs.append((va,vs,ra,rs)); o+=40
def off(rva):
    for va,vs,ra,rs in secs:
        if va<=rva<va+vs: return ra+rva-va
def dis(rva,before,after):
    md=Cs(CS_ARCH_X86,CS_MODE_32); start=rva-before
    # sync: try offsets until an instruction lands exactly on rva
    for s in range(start,start+16):
        ins=list(md.disasm(d[off(s):off(s)+before+after+16],0x10000000+s))
        if any(i.address==0x10000000+rva for i in ins):
            for i in ins:
                if i.address<=0x10000000+rva+after: print(('>>' if i.address==0x10000000+rva else '  '),hex(i.address-0x10000000),i.mnemonic,i.op_str)
            return
if __name__=='__main__':
    dis(int(sys.argv[1],16),int(sys.argv[2]),int(sys.argv[3]))

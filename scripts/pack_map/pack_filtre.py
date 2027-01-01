# Recopie un pack PFH en ne gardant que les entrees dont le chemin commence par un des prefixes GARDE (19 dec).
import struct, sys, packidx
src, out = sys.argv[1], sys.argv[2]
GARDE = ('terrain\\', 'settings.rpfm_reserved', 'notes.rpfm_reserved')
f = open(src, 'rb'); head = f.read(8); pfc, pfs, fc, isz, ts = struct.unpack('<5I', f.read(20)); pre = f.read(pfs)
ex = packidx.entries(src)
keep = [e for e in ex if e[0].lower().startswith(GARDE)]
idx = b''.join(struct.pack('<I', s) + n.encode('latin1') + b'\0' for n, s, o in keep)
with open(out, 'wb') as g:
    g.write(head + struct.pack('<5I', pfc, pfs, len(keep), len(idx), ts) + pre + idx)
    for n, s, o in keep:
        f.seek(o); g.write(f.read(s))
print('entrees', len(ex), '-> gardees', len(keep), '; retirees', len(ex) - len(keep))

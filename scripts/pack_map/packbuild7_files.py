# v7 (31 Dec 2026): replaces ONLY the named entries of a pack by the given files; every other byte is copied as is.
# Resumable (state in <out>.etat). Run twice: header, then write.
# usage: FILES="<entry name in pack>=<file>;..." python3 packbuild7_files.py <source pack> <out pack>
import sys, os, struct, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~')); from packidx import entries
src_pack, out = sys.argv[1], sys.argv[2]; st = out + '.etat'
if not os.path.exists(st):
    ex = entries(src_pack); low = {n.lower(): n for n, _, _ in ex}; rep = {}
    for kv in os.environ['FILES'].split(';'):
        n, p = kv.split('=', 1); assert n.lower() in low, ('not in pack', n); assert os.path.isfile(p), p; rep[low[n.lower()]] = p
    items = [(n, ('f', rep[n]) if n in rep else ('p', o, s)) for n, s, o in ex]
    size = lambda x: os.path.getsize(x[1]) if x[0] == 'f' else x[2]
    f = open(src_pack, 'rb'); hd = f.read(28); n_idx = struct.unpack('<I', hd[20:24])[0]
    idx = b''.join(struct.pack('<I', size(x)) + n.encode('latin1') + b'\0' for n, x in items); assert len(idx) == n_idx and hd[8:16] == b'\0' * 8
    open(out, 'wb').write(hd + idx); pickle.dump({'items': items, 'k': 0}, open(st, 'wb'))
    for n, p in rep.items(): print('REPLACE', n, '<-', p, os.path.getsize(p))
    print('header written', len(items), 'entries; expected size', 28 + len(idx) + sum(size(x) for _, x in items), '(source', os.path.getsize(src_pack), ')'); sys.exit(0)
S = pickle.load(open(st, 'rb')); items = S['items']; k = S['k']; t0 = time.time(); src = open(src_pack, 'rb'); o = open(out, 'ab')
while k < len(items) and time.time() - t0 < 130:
    n, x = items[k]
    if x[0] == 'f': o.write(open(x[1], 'rb').read())
    else:
        j = k; end = x[1] + x[2]
        while j + 1 < len(items) and items[j + 1][1][0] == 'p' and items[j + 1][1][1] == end and end - x[1] < (256 << 20): j += 1; end += items[j][1][2]
        src.seek(x[1]); left = end - x[1]
        while left: c = src.read(min(left, 64 << 20)); o.write(c); left -= len(c)
        k = j
    k += 1
o.close(); S['k'] = k; pickle.dump(S, open(st, 'wb')); print('written', k, '/', len(items), 'size', os.path.getsize(out))

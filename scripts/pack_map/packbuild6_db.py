# v6 (31 Dec 2026): changes ONLY fields of existing rows of our battlefield_buildings table; every other
# byte of the pack is copied as is. Resumable (state in <out>.etat). Run twice: header, then write.
# usage: SETS="key:field=value;key:field=value" python3 packbuild6_db.py <source pack> <out pack>
# Why: packbuild4/5 only ADD the rows of the .tsv that are missing from the pack; a row already in the
# pack is never updated from the .tsv.
import sys, os, struct, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~'))
from packidx import entries; from dbcodec import parse, build
DBN = os.environ.get('DBN', 'db\\battlefield_buildings_tables\\crusader_battlefield_buildings')
def conv(ty, v):
    if ty == 'StringU8': return v
    if ty == 'OptionalStringU8': return v if v != '' else None
    if ty == 'I32': return int(v)
    if ty == 'F32': return float(v)
    if ty == 'Boolean': assert v in ('true', 'false'), v; return v == 'true'
    raise ValueError(ty)
src_pack, out = sys.argv[1], sys.argv[2]; st = out + '.etat'
if not os.path.exists(st):
    ex = entries(src_pack); f = open(src_pack, 'rb'); e = {n: (s, o) for n, s, o in ex}; s, o = e[DBN]; f.seek(o); b = f.read(s)
    head, ver, fields, rows = parse(b, 'battlefield_buildings_tables'); names = [n for n, _ in fields]
    for sv in os.environ['SETS'].split(';'):
        kk, fv = sv.split(':'); fn, val = fv.split('='); i = names.index(fn); hit = [r for r in rows if r[0] == kk]; assert len(hit) == 1, kk
        print('SET', kk, fn, hit[0][i], '->', conv(fields[i][1], val)); hit[0][i] = conv(fields[i][1], val)
    nb = build(head, fields, rows); assert parse(nb, 'battlefield_buildings_tables')[3] == rows
    items = [(n, ('b', nb) if n == DBN else ('p', o, s)) for n, s, o in ex]
    size = lambda x: len(x[1]) if x[0] == 'b' else x[2]
    f.seek(0); hd = f.read(28); n_idx = struct.unpack('<I', hd[20:24])[0]; idx_old = f.read(n_idx)
    idx = b''.join(struct.pack('<I', size(x)) + n.encode('latin1') + b'\0' for n, x in items)
    assert len(idx) == len(idx_old) and hd[8:16] == b'\0' * 8, 'unexpected header'
    open(out, 'wb').write(hd + idx); pickle.dump({'items': items, 'k': 0}, open(st, 'wb'))
    print('header written', len(items), 'entries; expected size', 28 + len(idx) + sum(size(x) for _, x in items), '(source', os.path.getsize(src_pack), ')'); sys.exit(0)
S = pickle.load(open(st, 'rb')); items = S['items']; k = S['k']; t0 = time.time(); src = open(src_pack, 'rb'); o = open(out, 'ab')
while k < len(items) and time.time() - t0 < 130:
    n, x = items[k]
    if x[0] == 'b': o.write(x[1])
    else:
        j = k; end = x[1] + x[2]                      # groups contiguous entries
        while j + 1 < len(items) and items[j + 1][1][0] == 'p' and items[j + 1][1][1] == end and end - x[1] < (256 << 20): j += 1; end += items[j][1][2]
        src.seek(x[1]); left = end - x[1]
        while left: c = src.read(min(left, 64 << 20)); o.write(c); left -= len(c)
        k = j
    k += 1
o.close(); S['k'] = k; pickle.dump(S, open(st, 'wb')); print('written', k, '/', len(items), 'size', os.path.getsize(out))

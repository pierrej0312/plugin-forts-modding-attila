# -*- coding: utf-8 -*-
"""Gate leaves (piece02) of a gate tech file: the piece02 block of our three gates is still the vanilla one (eastern_fort_gateway_e): leaves 0.5 m
thick hinged at z 2.0 and open at 94 degrees. Our leaves (doc 21n, choices confirmed by the author on 14 Dec): hinge x +-4.5, z 2.28, 4.5 m long,
0.78 m thick (z 1.5 .. 2.28 closed), open at 88 degrees, 87 degrees in the broken state. Every corner of the vanilla quads is replaced by the same
corner of our leaf: hard lines (type 19), no-go rings, the two collision meshes of the gate element, boxes. Nothing else is touched (effects kept).
The source file is never modified: usage  python3 tech_vantaux.py <in tech> <out tech>"""
import sys, math, copy
sys.path.insert(0, '/root/w'); import cs2rw
SRC, OUT = sys.argv[1:3]
HX, HZ, LEN, TH = 4.5, 2.28, 4.5, 0.78
def leaf(deg):          # right leaf (x > 0), corners: hinge outer, hinge inner, end inner, end outer (game x, z)
    a = math.radians(deg); d = (-math.cos(a), math.sin(a)); t = (-math.sin(a), -math.cos(a))
    ho = (HX, HZ); hi = (HX + TH * t[0], HZ + TH * t[1]); eo = (HX + LEN * d[0], HZ + LEN * d[1]); ei = (eo[0] + TH * t[0], eo[1] + TH * t[1])
    return [ho, hi, ei, eo]
VAN_AJAR = [(4.52, 2.0), (4.02, 2.03), (4.33, 6.52), (4.83, 6.49)]          # vanilla, same order
VAN_BROKEN = [(4.6, 2.0), (4.0, 2.03), (3.74, 6.48), (4.81, 6.49)]
rep = dict(closed=0, ajar=0, broken=0, kept=0)
def near(x, z, ref, tol=0.36):
    b = min(range(4), key=lambda i: (ref[i][0] - abs(x)) ** 2 + (ref[i][1] - z) ** 2)
    return b if math.hypot(ref[b][0] - abs(x), ref[b][1] - z) < tol else None
def move(x, z, kind):
    """kind: 'closed' (leaf shut), 'ajar' (open, 88), 'broken' (hanging open after destruction, 87)"""
    if kind == 'closed':
        if abs(z - 2.0) < 0.05: rep['closed'] += 1; return x, HZ
        rep['kept'] += 1; return x, z
    ref, our = (VAN_AJAR, leaf(88.0)) if kind == 'ajar' else (VAN_BROKEN, leaf(87.0))
    i = near(x, z, ref)
    if i is None and kind == 'broken': i = near(x, z, VAN_AJAR)
    assert i is not None, (kind, x, z)
    rep[kind] += 1; return math.copysign(our[i][0], x), our[i][1]
d = cs2rw.read(open(SRC, 'rb').read()); pc = [p for p in d['pieces'] if p['name'] == 'piece02']; assert pc, 'no piece02'
for ds in pc[0]['destructs']:
    st = ds['name'][-10:]          # destruct01 / destruct02
    for l in ds['lines']:
        kind = 'closed' if ('gate_closed' in l['name'] and st == 'destruct01') else ('broken' if 'gate_closed' in l['name'] else 'ajar')
        for v in l['verts']: v[0], v[2] = move(v[0], v[2], kind)
        l['_kind'] = kind
    kinds = [l.pop('_kind') for l in ds['lines']]; assert len(kinds) == len(ds['nogo'])
    for kind, ring in zip(kinds, ds['nogo']):          # rings are stored in the order of the lines (checked on the vanilla values below)
        for q in ring: q[0][0], q[0][1] = move(q[0][0], q[0][1], kind)
    for g in ds['gates']:
        for ck, kind in (('c1', 'closed' if st == 'destruct01' else 'broken'), ('c2', 'ajar')):
            for v in g[ck]['verts']: v[0], v[2] = move(v[0], v[2], kind)
    P = [(v[0], v[2]) for l in ds['lines'] for v in l['verts']]
    b = ds['bbox']; b[0], b[3] = min(p[0] for p in P), max(p[0] for p in P); b[2], b[5] = min(p[1] for p in P), max(p[1] for p in P)
bz = [ds['bbox'] for ds in pc[0]['destructs']]
open(OUT, 'wb').write(cs2rw.write(d)); chk = cs2rw.read(open(OUT, 'rb').read())
print('TECH VANTAUX', OUT.split('/')[-1], rep, 'leaf 88:', [tuple(round(c, 2) for c in p) for p in leaf(88.0)], 'leaf 87:', [tuple(round(c, 2) for c in p) for p in leaf(87.0)])
for ds in [p for p in chk['pieces'] if p['name'] == 'piece02'][0]['destructs']:
    print('  ', ds['name'], 'bbox', [round(v, 2) for v in ds['bbox']])
    for l in ds['lines']: print('     ', l['name'], [(round(v[0], 2), round(v[2], 2)) for v in l['verts']])

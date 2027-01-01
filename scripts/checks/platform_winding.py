# -*- coding: utf-8 -*-
"""Platform winding of a tech file (31 Dec 2026): a platform polygon whose vertex order gives a normal opposite to
its stored normal is reported; --fix writes a copy where the vertex order of those polygons is reversed (stored
normal, flags and vertex positions untouched). Vanilla: 0 such polygon in the towers, gates and walls read.
Usage: python3 platform_winding.py <tech> [...]   |   python3 platform_winding.py --fix <out_dir> <tech> [...]"""
import sys, os, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tech')); sys.path.insert(0, os.path.expanduser('~')); import cs2rw
def newell(v):
    nx = ny = nz = 0
    for i in range(len(v)):
        a = v[i]; b = v[(i + 1) % len(v)]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1; return (nx / l, ny / l, nz / l)
def polys(t):
    for pc in t['pieces']:
        for si, d in enumerate(pc['destructs']):
            P = d.get('platforms')
            if isinstance(P, dict):
                for p in P.get('polys', []): yield pc.get('name'), si, p
def bad(p): return sum(x * y for x, y in zip(newell(p['verts']), p['normal'])) < 0
if __name__ == '__main__':
    a = sys.argv[1:]; out = None
    if a and a[0] == '--fix': out = a[1]; a = a[2:]
    for f in a:
        t = cs2rw.read(open(f, 'rb').read()); L = list(polys(t)); B = [(n, s, p) for n, s, p in L if bad(p)]
        print(os.path.basename(f), '| polygons', len(L), '| wound against their normal', len(B), [(n, s) for n, s, _ in B][:0])
        if out and B:
            t0 = copy.deepcopy(t)
            for _, _, p in B: p['verts'] = p['verts'][::-1]
            os.makedirs(out, exist_ok=True); o = os.path.join(out, os.path.basename(f)); assert os.path.abspath(o) != os.path.abspath(f)
            open(o, 'wb').write(cs2rw.write(t)); r = cs2rw.read(open(o, 'rb').read())
            # everything but the order of those vertices must be unchanged
            for (_, _, p0), (_, _, p1) in zip(polys(t0), polys(r)):
                assert sorted(map(tuple, p0['verts'])) == sorted(map(tuple, p1['verts'])) and p0['normal'] == p1['normal'] and p0['flags'] == p1['flags']
            for (_, _, p) in polys(t0): p['verts'] = sorted(map(list, p['verts']))
            rr = copy.deepcopy(r)
            for (_, _, p) in polys(rr): p['verts'] = sorted(map(list, p['verts']))
            assert t0 == rr, 'something else changed'
            print('   written', o, '| reversed', len(B), '| left wound against normal', sum(1 for _, _, p in polys(r) if bad(p)), '| rest identical')

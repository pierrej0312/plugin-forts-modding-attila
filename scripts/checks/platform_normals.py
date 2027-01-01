# -*- coding: utf-8 -*-
"""Platform normals of a building tech file (.cs2.parsed): compare the normal stored in each platform polygon
with the normal of its geometry, and optionally write a corrected copy.

Rule read on vanilla (eastern_fort_straight, eastern_fort_gateway_e, eastern_fort_tower_c_straight_with_extension,
75 polygons, 24 Dec 2026): the stored normal is the unit Newell normal of the polygon, y >= 0, within 0.004 degree.

Usage:
  python3 platform_normals.py <tech.cs2.parsed> [...]            report only
  python3 platform_normals.py --fix <out_dir> <tech.cs2.parsed>  write <out_dir>/<same name> with exact normals
Needs cs2rw.py, next to it or in ../tech (scripts/tech/cs2rw.py). Never writes over its input."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tech'))
import cs2rw

def newell(vs):
    n = [0.0, 0.0, 0.0]; m = len(vs)
    for i in range(m):
        a = vs[i]; b = vs[(i + 1) % m]
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    L = math.sqrt(sum(c * c for c in n))
    return ([c / L for c in n], L) if L > 1e-9 else (None, 0.0)

def angle(a, b):
    la = math.sqrt(sum(c * c for c in a)); lb = math.sqrt(sum(c * c for c in b))
    if la < 1e-9 or lb < 1e-9: return 180.0
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (la * lb)))))

def scan(d, fix=False, tol=0.05):
    rows = []
    for pc in d['pieces']:
        for ds in pc['destructs']:
            for qi, q in enumerate(ds['platforms']['polys']):
                g, L = newell(q['verts'])
                if g is None: rows.append((ds['name'], qi, None, None, 'degenerate polygon, left as is')); continue
                dev = angle(g, q['normal'])
                if dev > tol:
                    slope_s = math.degrees(math.acos(min(1.0, abs(q['normal'][1])))); slope_g = math.degrees(math.acos(min(1.0, abs(g[1]))))
                    note = ''
                    if g[1] < 0: note = 'geometry faces DOWN (winding): not corrected'
                    elif fix:
                        import struct
                        q['normal'] = [struct.unpack('<f', struct.pack('<f', c))[0] for c in g]
                    rows.append((ds['name'], qi, dev, (slope_s, slope_g), note))
    return rows

if __name__ == '__main__':
    args = sys.argv[1:]; out = None
    if args and args[0] == '--fix': out = args[1]; args = args[2:]
    for p in args:
        b = open(p, 'rb').read(); d = cs2rw.read(b)
        if cs2rw.write(cs2rw.read(b)) != b: print(p, ': the writer does not give the file back identical, nothing written'); continue
        rows = scan(d, fix=out is not None)
        big = sum(1 for r in rows if r[2] is not None and r[2] > 1.0)
        print('%s : %d polygons off by more than 0.05 degree, %d by more than 1 degree' % (os.path.basename(p), len(rows), big))
        for name, qi, dev, sl, note in rows:
            if dev is None: print('   %s poly %d: %s' % (name, qi, note))
            elif dev > 1.0 or note: print('   %s poly %d: stored slope %.1f, geometry %.1f, deviation %.1f degrees %s' % (name, qi, sl[0], sl[1], dev, note))
        if out is not None:
            os.makedirs(out, exist_ok=True); q = os.path.join(out, os.path.basename(p))
            if os.path.abspath(q) == os.path.abspath(p): print('   output would overwrite the input: refused'); continue
            w = cs2rw.write(d); open(q, 'wb').write(w)
            left = scan(cs2rw.read(w))
            print('   written %s (%d bytes, input %d); polygons still off after re-reading: %d' % (q, len(w), len(b), len(left)))

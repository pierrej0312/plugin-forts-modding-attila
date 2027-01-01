# 21 Dec 2026: the 'parent' field of an EF line is the index of the platform (same piece, same state) that carries it
# (checked on eastern_fort_straight, eastern_fort_gateway_e, eastern_fort_small_wall_straight: 100 %).
# Recomputes this field: the platform that contains the middle of the line, the closest in height; otherwise the closest in plan.
# Usage: python3 ef_parents.py <tech> [<tech out>]   (without output: control only)
# Rewritten on 23 Dec from the session transcript: the original lived only in a workspace that was rebuilt.
import sys, math; sys.path.insert(0, '/root/w'); import cs2rw
def inside(p, P):
    x, z = p; c = False; n = len(P)
    for i in range(n):
        x1, z1 = P[i][0], P[i][2]; x2, z2 = P[(i+1) % n][0], P[(i+1) % n][2]
        if (z1 > z) != (z2 > z) and x < (x2-x1)*(z-z1)/(z2-z1)+x1: c = not c
    return c
def dist(p, P):
    x, z = p; d = 1e9; n = len(P)
    for i in range(n):
        ax, az = P[i][0], P[i][2]; bx, bz = P[(i+1) % n][0], P[(i+1) % n][2]; vx, vz = bx-ax, bz-az; L = vx*vx+vz*vz
        t = 0 if L == 0 else max(0, min(1, ((x-ax)*vx+(z-az)*vz)/L)); d = min(d, math.hypot(x-ax-t*vx, z-az-t*vz))
    return d
def yat(q, p):
    n = q['normal']; v = q['verts'][0]
    return v[1] if abs(n[1]) < 1e-6 else v[1]-(n[0]*(p[0]-v[0])+n[2]*(p[1]-v[2]))/n[1]
def run(src, dst=None):
    D = cs2rw.read(open(src, 'rb').read()); tot = bad = ch = far = 0
    for pc in D['pieces']:
        for ds in pc['destructs']:
            P = ds['platforms']['polys']
            for l in ds['eflines']:
                tot += 1; m = ((l['start'][0]+l['end'][0])/2, (l['start'][2]+l['end'][2])/2); y = (l['start'][1]+l['end'][1])/2
                ok = l['parent'] < len(P) and (inside(m, P[l['parent']]['verts']) or dist(m, P[l['parent']]['verts']) < 0.05)
                if ok: continue
                bad += 1
                if not P: continue
                c = [(abs(yat(q, m)-y), i) for i, q in enumerate(P) if inside(m, q['verts']) or dist(m, q['verts']) < 0.05]
                if c: best = min(c)[1]
                else: best = min((dist(m, q['verts'])+abs(yat(q, m)-y), i) for i, q in enumerate(P))[1]; far += 1
                if best != l['parent']: l['parent'] = best; ch += 1
    if dst: open(dst, 'wb').write(cs2rw.write(D))
    return tot, bad, ch, far
if __name__ == '__main__':
    print(sys.argv[1].split('/')[-1], 'lines %d, wrongly attached %d, corrected %d, with no platform under them %d' % run(*sys.argv[1:3]))

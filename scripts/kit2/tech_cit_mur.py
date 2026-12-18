# -*- coding: utf-8 -*-
"""Tech file of a straight citadel wall with arcades (any length), derived from the delivered tech of the 20 m kit wall with arcades
(lot_arches, already stitched and post-processed). Nothing is invented: every element is the kit one, moved.
- the two ends (|x| >= 7.9: joints, end pieces, calls of the bridging columns) are shifted by the extra half length;
- the middle is stretched (platforms, collision, outlines, long lines, smoke anchors);
- the rows of 1 m unit slots (EF lines 0.5 m long) are not stretched: they are laid again every metre on the same rows with the same action
  cycle (period 4 m, in phase with the merlons, which keep the kit grid), and attached to the platform polygon that contains them;
- the two calls at the destroyed state point to the wall's own columns.
usage: KIT=<citadel wall kit> python3 tech_cit_mur.py <lot folder>"""
import sys, os, copy, math
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, kit2_cfg as CF
LOT = sys.argv[1]; KEY = CF.KEY; HL = CF.CFG['half']; DH = HL - 10.0; S = (HL - 2.0) / 8.0
SRC = '/root/w/geo/kit2/lot_arches/jerusalem_fort_straight_arches/jerusalem_fort_straight_arches_tech.cs2.parsed'
if not CF.CFG.get('arches', True): SRC = '/root/w/geo/kit2/lot_v12/jerusalem_fort_straight/jerusalem_fort_straight_tech.cs2.parsed'      # 6 Dec (m6b): wall without arcades = the delivered kit straight wall
d = cs2rw.read(open(SRC, 'rb').read()); fam, suf = CF.fam_suf(KEY); rep = dict(slots={}, moved=0)
def fx(x): return x + math.copysign(DH, x) if abs(x) >= 7.9 else x * S
def mv(v): v[0] = fx(v[0]); rep['moved'] += 1
def inside(p, poly):
    x, z = p; c = False; n = len(poly)
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): c = not c
    return c
def box6(b): b[0] = fx(b[0]) if abs(b[0]) > 1e-6 else b[0]; b[3] = fx(b[3]) if abs(b[3]) > 1e-6 else b[3]
box6(d['bbox']); d['flag']['m'][12] = fx(d['flag']['m'][12]) if abs(d['flag']['m'][12]) >= 7.9 else d['flag']['m'][12] * S
for pc in d['pieces']:
    if abs(pc['placement']['m'][12]) > 1e-6: pc['placement']['m'][12] = fx(pc['placement']['m'][12])
    for ds in pc['destructs']:
        for v in ds['collision']['verts']: mv(v)
        for l in ds.get('lines', []):
            for v in l['verts']: mv(v)
        for ring in ds.get('nogo', []):
            for q in ring: q[0][0] = fx(q[0][0])
        polys = ds['platforms']['polys'] if ds.get('platforms') else []
        for q in polys:
            for v in q['verts']: mv(v)
        box6(ds['bbox'])
        for k in ('vfx', 'vfx2', 'file_refs', 'arrow_emitters', 'vfx_emitters'):
            for e in ds.get(k) or []:
                if isinstance(e, dict) and 'm' in e: e['m'][12] = fx(e['m'][12])
        for fr in ds.get('file_refs') or []:
            side = 'right' if fr['file'].endswith('right') else 'left'; new = f'{fam}_bridgingcolumn{suf}_{side}'
            fr['key'] = fr['key'].replace(fr['file'], new); fr['file'] = new
        # ---- EF lines
        P2 = [[(v[0], v[2]) for v in q['verts']] for q in polys]
        def parent(x, z, old):
            for i, p in enumerate(P2):
                if inside((x, z), p): return i
            return old
        longs = [e for e in ds.get('eflines', []) if abs(e['start'][0] - e['end'][0]) > 1.0]; shorts = [e for e in ds.get('eflines', []) if e not in longs]
        for e in longs: e['start'][0] = fx(e['start'][0]); e['end'][0] = fx(e['end'][0])
        rows = {}
        for e in shorts: rows.setdefault(round(e['start'][2], 2), []).append(e)
        new = []
        for z, es in sorted(rows.items()):
            nof = lambda e: int(round(max(e['start'][0], e['end'][0]) + 0.25))          # slot n covers x from n - 0.75 to n - 0.25
            byn = {nof(e): e for e in es}; mid = [n for n in byn if -7 <= n <= 8]; out = []
            for n, e in sorted(byn.items()):
                if -7 <= n <= 8: continue
                c = copy.deepcopy(e); c['start'][0] += math.copysign(DH, c['start'][0]); c['end'][0] += math.copysign(DH, c['end'][0]); out.append(c)      # end slots: shifted
            if mid:
                assert len(mid) >= 14 or pc['name'] != 'piece01', (ds['name'], z, sorted(mid))
                if len(mid) >= 14:
                    cyc = {}
                    for n in mid: cyc.setdefault(n % 4, byn[n])
                    n0 = math.ceil(-(HL - 2.0) + 0.75 - 1e-6); n1 = math.floor((HL - 2.0) + 0.25 + 1e-6)
                    for n in range(n0, n1 + 1):
                        t = cyc[n % 4]; c = copy.deepcopy(t); dx = n - nof(t); c['start'][0] += dx; c['end'][0] += dx; out.append(c)
                else: out += [copy.deepcopy(byn[n]) for n in mid]
            for c in out: c['parent'] = parent((c['start'][0] + c['end'][0]) / 2, c['start'][2], c['parent'])
            new += sorted(out, key=lambda c: c['start'][0]); rep['slots'][f"{ds['name']} z{z}"] = (len(es), len(out))
        if ds.get('eflines'):
            allv = longs + new
            for i, e in enumerate(allv):
                stem = e['name'].rsplit('line', 1)[0]; e['name'] = f'{stem}line{i + 1:02d}'
            ds['eflines'] = allv
TAPER = CF.CFG.get('ci_taper')      # 14 Dec (m7): court face oblique in plan, as in cit_mur.py. Game x = -X Blender, game z = -Y Blender: court side z > 8.5
if TAPER:
    def tz(v):
        if v[2] > 8.5: v[2] -= TAPER[0] + (TAPER[1] - TAPER[0]) * (HL - v[0]) / (2 * HL); rep['taper'] = rep.get('taper', 0) + 1
    for pc in d['pieces']:
        for ds in pc['destructs']:
            for v in ds['collision']['verts']: tz(v)
            for l in ds.get('lines', []):
                for v in l['verts']: tz(v)
            for q in (ds['platforms']['polys'] if ds.get('platforms') else []):
                for v in q['verts']: tz(v)
            for e in ds.get('eflines', []): tz(e['start']); tz(e['end'])
    print('taper: coordinates moved', rep.get('taper', 0))
O = f'{LOT}/{KEY}'; os.makedirs(O, exist_ok=True)
open(f'{O}/{KEY}_tech.cs2.parsed', 'wb').write(cs2rw.write(d))
chk = cs2rw.read(open(f'{O}/{KEY}_tech.cs2.parsed', 'rb').read())
print('TECH', KEY, 'bbox', [round(v, 2) for v in chk['bbox']], 'vertices moved', rep['moved'])
for k, v in rep['slots'].items(): print('  ', k, 'kit', v[0], '->', v[1])
for pc in chk['pieces']:
    for ds in pc['destructs']: print('  ', ds['name'], 'ef', len(ds.get('eflines', [])), 'plat', len(ds['platforms']['polys']) if ds.get('platforms') else 0, 'refs', [(f['file'], round(f['m'][12], 2)) for f in ds.get('file_refs', [])])

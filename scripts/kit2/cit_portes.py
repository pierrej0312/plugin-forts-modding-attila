# -*- coding: utf-8 -*-
"""Citadel gates p1 and p2 = the kit gateway WITHOUT leaves (open passage), as in the draft (its pose table lists piece01, 03, 04, 05 and no piece02).
Since 6 Dec (noon): p1 is BUILT by gateway2.py (GWKEY=jerusalem_citadel_fort_p1 FOUND=-18 NOLEAVES=1: foundations to -18 m, walled-up twin windows on the rear wall) and put in the lot by make_lot_citadelle.sh; this script copies it as p2 and writes the two tech files (kit gateway tech of lot_v12 without piece02). Before: both were copies of the lot_v12 gateway (cit_portes_v_copie_lot_v12.py).
- models: piece01, piece03, piece04, piece05 (5 LODs), dirt mask path renamed to the key; piece02 (leaves, broken leaves, clip) is not copied;
- tech: the kit gateway tech without piece02 (the piece that carries the gate). The DRAFT tech had kept piece02 although it had no model: a closed
  gate nobody can see. Removed here; whether the game then treats the building as an open passage is NOT tested;
- frame: the kit frame. The script prints where that frame sits in the draft frame of each key (the draft had the same building turned).
usage: python3 cit_portes.py <lot folder>"""
import sys, os, re, shutil, itertools
sys.path.insert(0, '/root/w'); import cs2rw
LOT = sys.argv[1]; SRC = '/root/w/geo/kit2/lot_v12'; KS = 'jerusalem_fort_gateway'; PRE = b'rigidmodels/buildings/textures/'
src = cs2rw.read(open(f'{SRC}/{KS}/{KS}_tech.cs2.parsed', 'rb').read())
def hard(d): return [(v[0], v[2]) for pc in d['pieces'][:1] for l in pc['destructs'][0]['lines'] if l['type'] == 5 for v in l['verts']]
def box(pts): xs = [p[0] for p in pts]; zs = [p[1] for p in pts]; return (min(xs), max(xs), min(zs), max(zs))
K1 = 'jerusalem_citadel_fort_p1'
for k in ('p1', 'p2'):
    K = f'jerusalem_citadel_fort_{k}'; O = f'{LOT}/{K}'; os.makedirs(O, exist_ok=True); n = 0
    if k == 'p2':          # p2 = p1 (already in the lot: models with LODs, textures retargeted), mask path renamed (same length)
        for pc in ('piece01', 'piece03', 'piece04', 'piece05'):
            b = open(f'{LOT}/{K1}/{K1}_{pc}_destruct01.rigid_model_v2', 'rb').read(); n += b.count(K1.encode() + b'_dirtmask')
            open(f'{O}/{K}_{pc}_destruct01.rigid_model_v2', 'wb').write(b.replace(K1.encode() + b'_dirtmask', K.encode() + b'_dirtmask'))
        for ext in ('dds', 'tga'): shutil.copy(f'{LOT}/textures/{K1}_dirtmask.{ext}', f'{LOT}/textures/{K}_dirtmask.{ext}')
    d = cs2rw.read(open(f'{SRC}/{KS}/{KS}_tech.cs2.parsed', 'rb').read()); names = [p['name'] for p in d['pieces']]
    d['pieces'] = [p for p in d['pieces'] if p['name'] != 'piece02']
    open(f'{O}/{K}_tech.cs2.parsed', 'wb').write(cs2rw.write(d)); chk = cs2rw.read(open(f'{O}/{K}_tech.cs2.parsed', 'rb').read())
    # where the kit frame sits in the draft frame. The draft is the same building turned (p1: a quarter turn, p2: 2.7 degrees more).
    # Each of its two hard outlines has one edge 12.5 m long: the end of the wall, i.e. the kit corners (+-10, -2.0) and (+-10, 10.5).
    # City side = the side where the outline goes further than that edge by more than 1 m (the old projecting portal, removed since).
    import math
    dr = cs2rw.read(open(f'/root/w/cit/destr/final/{K}/{K}_tech.cs2.parsed', 'rb').read()); E = []; allp = []
    for l in dr['pieces'][0]['destructs'][0]['lines']:
        if l['type'] != 5: continue
        v = [(q[0], q[2]) for q in l['verts']]; allp += v
        for i in range(len(v)):
            p0, p1_ = v[i], v[(i + 1) % len(v)]
            if abs(math.hypot(p1_[0] - p0[0], p1_[1] - p0[1]) - 12.5) < 0.06: E.append((p0, p1_))
    assert len(E) == 2, E
    u = (E[0][1][0] - E[0][0][0], E[0][1][1] - E[0][0][1]); n_ = math.hypot(*u); u = (u[0] / n_, u[1] / n_)          # direction of the kit z axis, up to its sign
    pr = lambda q: q[0] * u[0] + q[1] * u[1]; e0 = [pr(q) for e in E for q in e]; lo, hi = min(e0), max(e0); over_lo = lo - min(pr(q) for q in allp); over_hi = max(pr(q) for q in allp) - hi
    assert max(over_lo, over_hi) > 1.0 > min(over_lo, over_hi), (over_lo, over_hi)
    ezk = u if over_hi > over_lo else (-u[0], -u[1]); exk = (ezk[1], -ezk[0])                # proper rotation: ex = (cos, sin), ez = (-sin, cos)
    front = [q for e in E for q in e if abs((q[0] * ezk[0] + q[1] * ezk[1]) - min(p_[0] * ezk[0] + p_[1] * ezk[1] for e2 in E for p_ in e2)) < 0.1]      # the two corners (+-10, -2.0)
    mid = (sum(q[0] for q in front) / 2, sum(q[1] for q in front) / 2); org = (mid[0] + 2.0 * ezk[0], mid[1] + 2.0 * ezk[1])
    best = dict(origin_of_kit_frame_in_draft_frame=(round(org[0], 3), round(org[1], 3)), kit_x_axis_in_draft_frame=(round(exk[0], 4), round(exk[1], 4)),
                turn_deg=round(math.degrees(math.atan2(exk[1], exk[0])) % 360, 2), end_to_end_m=round(math.hypot(front[0][0] - front[1][0], front[0][1] - front[1][1]), 2), overhang_city_and_front=(round(max(over_lo, over_hi), 2), round(min(over_lo, over_hi), 2)))
    print(K, 'pieces', [p['name'] for p in chk['pieces']], '(kit:', names, ') mask paths renamed', n, 'emitters', len(chk['pieces'][0]['destructs'][0]['arrow_emitters']),
          '| kit frame in the draft frame:', best)

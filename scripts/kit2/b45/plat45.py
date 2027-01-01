# -*- coding: utf-8 -*-
"""24 Dec 2026: every platform point of a composed 45 degree piece on a floor, at its three states, without Blender. Grid of 0.25 m inside each platform polygon of
piece01 (and of the end pieces while they have one); height of the highest surface of the state's models there (LOD 0), compared with the platform.
State 0: the three intact files; state 1: piece01 damaged + the intact ends; state 2: piece01 destroyed + the broken ends + the two kit columns at the free ends.
usage: python3 plat45.py <name> [tolerance, default 0.12]"""
import sys, os, json
import numpy as np
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2/b45')
import cs2rw, cmp45 as C, biais_cfg as CFG
name = sys.argv[1]; TOL = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12; BASE = name == 'straight'; G = None if BASE else CFG.setup(name); K = 'crusader_jerusalem_fort_' + name
O = f'/root/w/geo/kit2/b45/out/{name}/{K}_'; W = os.environ.get('LOT', f'/root/w/wm/working_models/{K}/compiles') + f'/{K}_'; COL = '/root/w/geo/kit2/coins24/src/crusader_jerusalem_fort_bridgingcolumn_'
if BASE: O = W = f'/root/w/geo/kit2/coins24/src/{K}/{K}_'          # the kit straight itself, as a reference
S = cs2rw.read(open(O + 'tech.cs2.parsed', 'rb').read()); P = {pc['name']: pc for pc in S['pieces']}
cols = []
for k in (() if BASE or os.environ.get('SANS_COLONNES') else ('A', 'B')):
    g = G[k]; sd = 'left' if g['fe'] > 0 else 'right'; cols.append(f"{COL}{sd}/crusader_jerusalem_fort_bridgingcolumn_{sd}_piece01_destruct01.rigid_model_v2@{g['deg'] + (180 if g['fe'] > 0 else 0)},{g['E'][0]},{g['E'][1]}")
FILES = {0: [W + 'piece01_destruct01.rigid_model_v2', W + 'piece02_destruct01.rigid_model_v2', W + 'piece03_destruct01.rigid_model_v2'],
         1: [O + 'piece01_destruct02.rigid_model_v2', W + 'piece02_destruct01.rigid_model_v2', W + 'piece03_destruct01.rigid_model_v2'],
         2: [O + 'piece01_destruct03.rigid_model_v2'] + ([] if os.environ.get('SANS_COLONNES') else [O + 'piece02_destruct02.rigid_model_v2', O + 'piece03_destruct02.rigid_model_v2']) + cols}
def inside(x, z, vs):
    c = np.zeros(x.shape, bool)
    for i in range(len(vs)):
        p, q = vs[i], vs[(i + 1) % len(vs)]
        if abs(q[2] - p[2]) < 1e-12: continue
        c ^= ((p[2] > z) != (q[2] > z)) & (x < (q[0] - p[0]) * (z - p[2]) / (q[2] - p[2]) + p[0])
    return c
rep = {}
for k in (0, 1, 2):
    polys = []
    for pn in ('piece01', 'piece02', 'piece03'):
        ds = sorted(P[pn]['destructs'], key=lambda x: x['index']); kk = k if pn == 'piece01' else (0 if k < 2 else 1)
        if kk < len(ds): polys += [(pn, q) for q in ds[kk]['platforms']['polys']]
    if not polys: rep[k] = None; continue
    Pt, T, Kf = C.soup_static(FILES[k]); V = np.array([v for _, q in polys for v in q['verts']]); step = 0.25
    lo = (np.floor(V[:, 0].min()) - 1 + step / 2, np.floor(V[:, 2].min()) - 1 + step / 2); n = (int((V[:, 0].max() - lo[0] + 2) / step), int((V[:, 2].max() - lo[1] + 2) / step))
    D, Fm = C.zbuf(Pt, T, Kf, 1, -1, lo, n, step); top = -D
    X, Z = np.meshgrid(lo[0] + step * np.arange(n[0]), lo[1] + step * np.arange(n[1]), indexing='ij'); tot = on = fl = bu = no = 0; worst = []
    for pn, q in polys:
        vs = np.array(q['verts']); m = inside(X, Z, vs)
        if not m.any(): continue
        Am = np.c_[vs[:, 0], vs[:, 2], np.ones(len(vs))]; c, *_ = np.linalg.lstsq(Am, vs[:, 1], rcond=None); py = c[0] * X[m] + c[1] * Z[m] + c[2]; ty = top[m]; gap = ty - py
        hit = np.isfinite(ty); tot += int(m.sum()); no += int((~hit).sum()); ok = hit & (np.abs(gap) <= TOL); on += int(ok.sum()); a = hit & (gap > TOL); b = hit & (gap < -TOL); bu += int(a.sum()); fl += int(b.sum())
        if (a | b).any(): j = np.argmax(np.where(hit, np.abs(gap), 0)); worst.append((round(float(np.abs(gap[j])), 2), pn, round(float(X[m][j]), 1), round(float(Z[m][j]), 1), round(float(py[j]), 2), round(float(ty[j]), 2)))
    worst.sort(reverse=True)
    rep[k] = dict(polys=len(polys), points=tot, on_floor=on, surface_above=bu, platform_floating=fl, no_surface=no, worst=worst[:4])
    print(f'PLAT {name} state {k}: polygons {len(polys)}, points {tot}, on a floor {on} ({100.0 * on / max(1, tot):.1f} %), surface above the platform {bu}, platform above the surface {fl}, nothing under {no} | worst (gap, piece, x, z, platform y, surface y) {worst[:3]}')
json.dump(rep, open(f'/root/w/geo/kit2/b45/out/plat_{name}.json', 'w'))

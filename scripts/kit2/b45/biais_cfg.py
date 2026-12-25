# -*- coding: utf-8 -*-
"""24 Dec 2026: plan of the five 45 degree pieces of the eastern_fort family, as two ARMS of the kit straight wall (see biais_lib.py). Game coordinates (x, z).
An arm: (deg, free end E, fe) with fe = local x sign of the straight's end that is the FREE end of the piece (-1: its piece02 / right column, +1: its piece03 / left column).
world = t + x * ux + z * uz, ux = (cos deg, sin deg), uz = (-sin deg, cos deg) = city side; t = E - fe * 10 * ux.
K = bend of the face line (angled_joiner: its middle); mitre plane through K with normal a + b (a: from A's free end to K, b: from K to B's free end); A keeps F <= 0.
Checked against the vanilla techs (24 Dec): ends, column matrices (right = identity frame at local x -10, left = half turn at +10), ground_ad lines."""
import math
import numpy as np
R2 = math.sqrt(2.0)
RAW = {
    'angled_joiner': dict(kind='seam', K=(-10.0, 10.0), A=(-45, (-(20 - 5 * R2), 20 - 5 * R2), -1), B=(-45, (-5 * R2, 5 * R2), +1)),
    'internal_angled_to_grid_joiner': dict(kind='int', K=(0.0, 20.0), A=(-90, (0.0, 0.0), +1), B=(-45, (-(20 - 5 * R2), 40 - 5 * R2), -1)),
    'internal_grid_to_angled_joiner': dict(kind='int', K=(20.0, 0.0), A=(0, (0.0, 0.0), -1), B=(-45, (40 - 5 * R2, -(20 - 5 * R2)), +1)),
    'external_angled_to_grid_joiner': dict(kind='ext', K=(-20.0, 0.0), A=(0, (0.0, 0.0), +1), B=(-45, (-(40 - 5 * R2), 20 - 5 * R2), -1)),
    'external_grid_to_angled_joiner': dict(kind='ext', K=(0.0, -20.0), A=(-90, (0.0, 0.0), -1), B=(-45, (20 - 5 * R2, -(40 - 5 * R2)), +1)),
    # 25 Dec: the two 90 degree corners, redone with this composer (first version: coin_etats.py, 24 Dec)
    'external_corner': dict(kind='ext', K=(-20.0, 0.0), A=(0, (0.0, 0.0), +1), B=(-90, (-20.0, 20.0), -1)),
    'internal_corner': dict(kind='int', K=(0.0, 20.0), A=(-90, (0.0, 0.0), +1), B=(0, (-20.0, 20.0), -1)),
}
# Docking lines of the vanilla rows (data.pack, db models_building, read on 24 Dec): [start x, start z, end x, end z, outward x, outward z].
# A one-pan piece has its whole pan; a two-pan piece has ONE segment of 0.25 m per pan, near the middle of the pan (a tower docks there, not along the pan).
VAN_DOCK = {
    'angled_joiner': [[-7.19, 7.19, -12.809, 12.809, -0.70710678, -0.70710678]],
    'external_angled_to_grid_joiner': [[-25.923, 5.832, -26.101, 6.010, -0.70710678, -0.70710678], [-10.605, -0.073, -10.857, -0.073, 0.0, -1.0]],
    'external_grid_to_angled_joiner': [[6.562, -10.877, 6.562, -10.625, -1.0, 0.0], [6.015, -26.059, 5.836, -25.881, -0.70710678, -0.70710678]],
    'internal_angled_to_grid_joiner': [[-5.342, 25.342, -5.520, 25.520, -0.70710678, -0.70710678], [0.0, 11.419, 0.0, 11.671, -1.0, 0.0]],
    'internal_grid_to_angled_joiner': [[11.636, -0.049, 11.384, -0.049, 0.0, -1.0], [25.760, -5.780, 25.582, -5.602, -0.70710678, -0.70710678]],
    'external_corner': [[-10.683, 0.0, -10.935, 0.0, 0.0, -1.0], [-20.0, 9.237, -20.0, 9.490, -1.0, 0.0]],
    'internal_corner': [[0.0, 20.008, -20.0, 20.008, 0.0, -1.0], [0.008, 10.695, 0.008, 10.947, -1.0, 0.0]],          # vanilla: the pan on z = 20 has its whole line, the other pan one segment
}
def U(deg): r = math.radians(deg); return np.array([round(math.cos(r), 12), round(math.sin(r), 12)])
def setup(name):
    g = RAW[name]; K = np.array(g['K']); out = dict(name=name, kind=g['kind'], K=K)
    for k in ('A', 'B'):
        deg, E, fe = g[k]; ux = U(deg); uz = np.array([-ux[1], ux[0]]); E = np.array(E, float); t = E - fe * 10.0 * ux
        lk = np.array([(K - t) @ ux, (K - t) @ uz])          # the bend in the arm's frame
        out[k] = dict(deg=deg, E=E, fe=fe, ux=ux, uz=uz, t=t, bend=lk, xk=float(lk[0]))
        assert abs(lk[1]) < 1e-6 and (g['kind'] == 'seam' or lk[0] * fe < 0), (name, k, lk)
    a = K - out['A']['E']; a /= np.linalg.norm(a); b = out['B']['E'] - K; b /= np.linalg.norm(b); n = a + b; n /= np.linalg.norm(n)
    out.update(a=a, b=b, n=n, turn=math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b)))
    return out
if __name__ == '__main__':
    for nm in RAW:
        g = setup(nm); print(nm, g['kind'], 'K', g['K'], 'turn %.1f' % g['turn'], 'n', g['n'].round(4))
        for k in ('A', 'B'): print('   ', k, 'deg', g[k]['deg'], 'E', g[k]['E'].round(3), 'fe', g[k]['fe'], 't', g[k]['t'].round(3), 'bend local x %.3f' % g[k]['xk'])

# -*- coding: utf-8 -*-
"""Geometry of the gate elbow piece (author, 23 Dec 2026), shared by the builder (cit_coude.py) and the tech script (tech_cit_coude.py).
Piece frame = the frame of the wall it replaces (crusader_jerusalem_fort_straight_stairs_door at TEd (245 ; 230 ; 479), rotation 45): game x along the wall
(-10 = the end towards the bastion), outer face z = -0.1, city face z = 9.3, walkway z 0.5 to 9.0, 15 m high: the kit wall section.
Gateway turned: TEd centre GX, GZ, rotation GA (= tower t6). Tile space: x = pos_x + r.x / 2, z = pos_z - r.z / 2, r = model point turned about Y (doc 46).
Branch 1 runs along the old wall; at the bend the section turns by 76.2 degrees and branch 2 runs in line with the gateway to its end (gate x = -10)."""
import math
PX, PZ, PA = 245.0, 479.0, 45.0
GX, GZ, GA = 242.24352858428523, 488.94940019555247, 121.16996723629015
def _fwd(px, pz, ang, x, z):
    a = math.radians(ang); rx = x * math.cos(a) + z * math.sin(a); rz = -x * math.sin(a) + z * math.cos(a); return (px + rx / 2, pz - rz / 2)
def _inv(px, pz, ang, tx, tz):
    a = math.radians(ang); rx = (tx - px) * 2; rz = -(tz - pz) * 2; return (rx * math.cos(a) - rz * math.sin(a), rx * math.sin(a) + rz * math.cos(a))
def gate(xg, zg): return _inv(PX, PZ, PA, *_fwd(GX, GZ, GA, xg, zg))          # a point of the gateway frame, in the piece frame (x, z)
_e0 = gate(-10.0, 0.0); _e1 = gate(-20.0, 0.0); AX = ((_e1[0] - _e0[0]) / 10.0, (_e1[1] - _e0[1]) / 10.0)          # unit vector of the gateway axis, away from the gate
def E(zg): return gate(-10.0, zg)                                          # end of the gateway (its x = -10) on its line z = zg
def bend(zg, zw=None):                                                      # where the gateway line z = zg, prolonged, meets the wall line z = zw
    zw = zg if zw is None else zw; p = E(zg); t = (zw - p[1]) / AX[1]; return (p[0] + t * AX[0], zw)
OZ, CI, PT, LIP, WY, FOUND, SILL, MTOP = -0.1, 9.3, 0.7, 9.0, 15.0, -18.0, 16.0, 16.8
X0 = -10.0
POLY = [(X0, OZ), bend(OZ), E(OZ), E(CI), bend(CI), (X0, CI)]          # body: branch 1 outer face, bend, gate end, court face, bend, city face
TURN = math.degrees(math.atan2(AX[1], -AX[0]))
# stair on the city side (z from CI to CI + SW), one straight flight; then a landing up to the inner bend
S0, S1, SW, NST, RT, RH = X0 + 0.3, X0 + 19.3, 5.0, 60, 0.3, 1.0
XL = bend(CI)[0]                                                         # the landing stops at the inner bend
RISE = WY / NST; TR = (S1 - S0) / NST
# walkway (platforms at 15 m): kit ends at both ends (z 0.5, 3.0, 9.0)
WALK = [(X0, 0.5), bend(0.5), E(0.5), E(3.0), E(9.0), bend(9.0), (S1, 9.0), (X0, 9.0), (X0, 3.0)]
if __name__ == '__main__':
    r = lambda p: (round(p[0], 3), round(p[1], 3))
    print('axis', r(AX), 'turn', round(TURN, 2)); print('body', [r(p) for p in POLY]); print('walk', [r(p) for p in WALK]); print('stair x', S0, S1, 'tread', round(TR, 4), 'rise', RISE, 'slope', round(math.degrees(math.atan2(WY, S1 - S0)), 1), 'landing to', round(XL, 3))

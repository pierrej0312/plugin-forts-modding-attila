# -*- coding: utf-8 -*-
""".meta files of the gate leaves (piece02) for our three gates, from the vanilla ones of eastern_fort_gateway_e.
Sounds (SOUND_BUILDING): copied unchanged. Fire points (EFFECT ip_fire), moved to stand in front of OUR leaves (hinge z 2.28, 0.78 m thick, open at 88):
- gate_closed: points on the city side (vanilla z 2.26 .. 2.51, 0.26 .. 0.51 m behind a leaf face at z 2.0) pushed back by 0.28 m; outer points (z 1.0) kept;
- gate_open: points 0.25 m in front of the passage face of each open leaf (vanilla: x +-3.77, which is inside our thicker leaf).
usage: python3 meta_vantaux.py <out root>"""
import sys, os, glob, math, importlib.util
s = importlib.util.spec_from_file_location('md', '/root/w/meta_dust.py'); md = importlib.util.module_from_spec(s); s.loader.exec_module(md)
V = '/mnt/user-data/uploads/attila modding/reference/eastern_fort_gateway_e/game_files/eastern_fort_gateway_e_'; OUT = sys.argv[1]
def closed(x, y, z): return (x, y, z + 0.28) if z > 2.0 else (x, y, z)
def opened(x, y, z):
    xi = 3.72 - (3.72 - 3.56) * min(max((z - 2.25) / 4.5, 0.0), 1.0)          # passage face of our open leaf at that depth
    return (math.copysign(xi - 0.25, x), y, z)
for key in ('jerusalem_fort_gateway', 'jerusalem_fort_gate_damascus', 'jerusalem_fort_gatehouse'):
    O = f'{OUT}/{key}'; os.makedirs(O, exist_ok=True); n = 0
    for f in sorted(glob.glob(V + 'piece02*.meta')):
        b = open(f, 'rb').read(); name = os.path.basename(f)[len('eastern_fort_gateway_e_'):]
        if name == 'piece02_destruct01_gate_closed.meta': b = md.remap_effects(b, closed)
        if name == 'piece02_destruct01_gate_open.meta': b = md.remap_effects(b, opened)
        md.parse(b); open(f'{O}/{key}_{name}', 'wb').write(b); n += 1
    print(key, 'meta files', n)
ver, E = md.parse(open(f'{OUT}/jerusalem_fort_gateway/jerusalem_fort_gateway_piece02_destruct01_gate_open.meta', 'rb').read())
print('gate_open points', [tuple(round(c, 2) for c in e['fl'][:3]) for e in E])
ver, E = md.parse(open(f'{OUT}/jerusalem_fort_gateway/jerusalem_fort_gateway_piece02_destruct01_gate_closed.meta', 'rb').read())
print('gate_closed points', [tuple(round(c, 2) for c in e['fl'][:3]) for e in E])

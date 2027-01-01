# -*- coding: utf-8 -*-
"""29 Dec 2026. Tech file of a WIDE kit bridge (cfg 'hw'), relief recipe: collision only, no platform, no hard outline, no no-go, no EF line, no pipe.
Base: the installed tech of the flat kit bridge crusader_jerusalem_fort_bridge_stone (16.2 m of passage). Every collision vertex of that file sits at
|x| = 8.1 (deck edge), 8.4, 8.7 (body) or 10.0 (cutwaters), all offsets from the half passage, and the model builder (kit_pont.py) builds every x from HW:
so each |x| moves out by (hw - 8.1). Faces, normals of faces and fire lists are unchanged (faces hold indices only).
usage: KIT=pont_large python3 tech_pont_large.py <installed flat bridge tech> <output folder>"""
import sys, os, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
import cs2rw, kit2_cfg as CF
SRC, O = sys.argv[1:3]; K = CF.KEY; G = json.load(open(f'{CF.W}/{CF.KIT}_geo.json')); DX = G['HW'] - 8.1
d = cs2rw.read(open(SRC, 'rb').read()); assert len(d['pieces']) == 1 and len(d['pieces'][0]['destructs']) == 1
de = d['pieces'][0]['destructs'][0]
assert not de['platforms']['polys'] and not de['lines'] and not de['nogo'] and not de['eflines'] and not de['pipes']
xs = sorted({round(abs(v[0]), 2) for v in de['collision']['verts']}); assert xs == [8.1, 8.4, 8.7, 10.0], xs
for v in de['collision']['verts']: v[0] = v[0] + (DX if v[0] > 0 else -DX)
bb = d['bbox']; bb[0] -= DX; bb[3] += DX
if len(de.get('bbox', [])) == 6: de['bbox'][0] -= DX; de['bbox'][3] += DX
raw = cs2rw.write(d).replace(b'crusader_jerusalem_fort_bridge_stone', b'crusader_' + K.encode()) if False else cs2rw.write(d)
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(raw)
r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]; nf = len(r1['collision']['faces'])
print('TECH', K, 'version', r['version'], 'platforms', len(r1['platforms']['polys']), 'lines', len(r1['lines']), 'nogo', len(r1['nogo']), 'collision verts', len(r1['collision']['verts']), 'faces', nf,
      '|x| values', sorted({round(abs(v[0]), 2) for v in r1['collision']['verts']}), 'vfx', len(r1['vfx']), 'bbox', [round(t, 2) for t in r['bbox']])

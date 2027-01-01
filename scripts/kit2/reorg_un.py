# -*- coding: utf-8 -*-
"""One rebuilt building -> working_models/<new key>/compiles (same renaming as reorg.py). The former compiled files of the key go to compiles_avant_<tag>.
usage: python3 reorg_un.py <lot folder>/<old key> <tag>"""
import sys, os, re, glob, shutil
src = open('/root/w/wm/reorg.py').read(); a = src.index('sys.path.insert(0'); b = src.index('SRC = {}; ORIG = {}'); c = src.index("PRE = b'rigidmodels"); d = src.index('shutil.rmtree(OUT')
import collections
exec(src[a:b]); exec(src[c:d])
D = sys.argv[1].rstrip('/'); TAG = sys.argv[2]; k = os.path.basename(D); nk = new(k); dc = f'{OUT}/{nk}/compiles'; old = f'/root/w/wm/compiles_avant_{TAG}/{nk}'
os.makedirs(old, exist_ok=True)
for f in os.listdir(dc): shutil.move(f'{dc}/{f}', f'{old}/{f}')
for f in sorted(os.listdir(D)):
    assert f.startswith(k), f; bb = open(f'{D}/{f}', 'rb').read()
    if f.endswith('.rigid_model_v2'): bb = rmv2_safe(bb)
    elif f.endswith('_tech.cs2.parsed'): bb = tech(bb)
    open(f'{dc}/{nk + f[len(k):]}', 'wb').write(bb)
left = sum(1 for p in glob.glob(dc + '/*') for m in re.finditer(rb'(?<!crusader_)jerusalem_(?:citadel_)?fort_[a-z0-9_]+', open(p, 'rb').read()) if not re.match(rb'jerusalem_fort_(stones|floor|wood|breaks|rubble|doors|corners)_atlas|jerusalem_fort_dirtmap', m.group(0)))
print(nk, 'fichiers', sorted(os.listdir(dc)), 'avant', len(os.listdir(old)), 'anciennes cles restantes', left, dict(rep))

# -*- coding: utf-8 -*-
"""14 Dec 2026 (author): one tidy tree, working_models/, and new keys everywhere:
kit      jerusalem_fort_<x>          -> crusader_jerusalem_fort_<x>
citadel  jerusalem_citadel_fort_<x>  -> crusader_jerusalem_fort_citadelle_<x>
Renamed: folders, file names, the dirt-mask path inside every .rigid_model_v2 (written in place in its zero-padded field), the bridging-column keys
called by the wall tech files (strings rewritten through cs2rw), the mask files. Atlas names (jerusalem_fort_stones_atlas ...) are the author's: unchanged.
Sources = the current lots, later lots win; gates = body from the lot, leaves (piece02) from the 'comme_vanilla' export, tech and .meta from vantaux_tech_v1."""
import os, re, sys, glob, shutil, json, collections
sys.path.insert(0, '/root/w'); import cs2rw
W = '/root/w/geo/kit2'; OUT = '/root/w/wm/working_models'
LOTS = ['lot_v12', 'lot_v13_gateway', 'lot_kit_murs_v1', 'lot_kit_biais_v1', 'lot_citadelle']
def new(k):
    if k.startswith('jerusalem_citadel_fort_'): return 'crusader_jerusalem_fort_citadelle_' + k[len('jerusalem_citadel_fort_'):]
    assert k.startswith('jerusalem_fort_'), k; return 'crusader_' + k
SRC = {}; ORIG = {}
for L in LOTS:
    for d in sorted(glob.glob(f'{W}/{L}/*/')):
        k = os.path.basename(d.rstrip('/'))
        if k == 'textures': continue
        SRC[k] = {f: d + f for f in os.listdir(d)}; ORIG[k] = L
for g in ('gateway', 'gate_damascus', 'gatehouse'):
    k = 'jerusalem_fort_' + g; cv = f'{W}/jeu_test_{g}/{k}_comme_vanilla/'; vt = f'{W}/vantaux_tech_v1/{k}/'
    for f in list(SRC[k]):
        if '_piece02_' in f or f.endswith('_tech.cs2.parsed'): del SRC[k][f]
    for f in os.listdir(cv):
        if not f.endswith('.json'): SRC[k][f] = cv + f
    for f in os.listdir(vt): SRC[k][f] = vt + f
    ORIG[k] += ' + vantaux comme vanilla (9 dec.) + tech et meta vantaux v1 (14 dec.)'
KEYS = sorted(SRC); MAP = {k: new(k) for k in KEYS}
assert len(set(MAP.values())) == len(MAP)
PRE = b'rigidmodels/buildings/textures/'; rep = collections.Counter(); masks_used = set()
def rmv2(b):
    b = bytearray(b)
    for m in list(re.finditer(re.escape(PRE) + rb'(jerusalem_(?:citadel_)?fort_[a-z0-9_]+)_dirtmask\.dds', bytes(b)))[::-1]:
        old = m.group(0); nk = new(m.group(1).decode()).encode(); nw = PRE + nk + b'_dirtmask.dds'; masks_used.add((m.group(1).decode(), nk.decode()))
        e = m.end(); pad = 0
        while b[e + pad] == 0: pad += 1
        assert pad > len(nw) - len(old), (pad, old)
        b[m.start():e + (len(nw) - len(old))] = nw + b'\0' * 0; b[m.start() + len(nw):m.start() + len(nw)] = b''          # same total length: the new name eats the padding
        rep['masques'] += 1
    return bytes(b)
def rmv2_safe(b):
    out = bytearray(b)
    for m in re.finditer(re.escape(PRE) + rb'(jerusalem_(?:citadel_)?fort_[a-z0-9_]+)_dirtmask\.dds', b):
        old = m.group(0); nk = new(m.group(1).decode()); nw = PRE + nk.encode() + b'_dirtmask.dds'; masks_used.add((m.group(1).decode(), nk))
        e = m.end(); pad = 0
        while b[e + pad] == 0: pad += 1
        d = len(nw) - len(old); assert pad > d + 1, (pad, old)
        out[m.start():m.start() + len(nw)] = nw; rep['masques'] += 1
    assert len(out) == len(b); return bytes(out)
def tech(b):
    d = cs2rw.read(b); n = 0
    def walk(x):
        nonlocal n
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and 'jerusalem_' in v:
                    x[k] = re.sub(r'jerusalem_(?:citadel_)?fort_[a-z0-9_]+', lambda m: new(m.group(0)), v); n += 1
                else: walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(d); o = cs2rw.write(d); chk = cs2rw.read(o); rep['tech_chaines'] += n
    if n == 0: assert o == b, 'round trip'
    return o
shutil.rmtree(OUT, ignore_errors=True); inv = {}
for k in KEYS:
    nk = MAP[k]; dc = f'{OUT}/{nk}/compiles'; os.makedirs(dc); os.makedirs(f'{OUT}/{nk}/captures'); fl = []
    for f, p in sorted(SRC[k].items()):
        assert f.startswith(k), (k, f); nf = nk + f[len(k):]; b = open(p, 'rb').read()
        if f.endswith('.rigid_model_v2'): b = rmv2_safe(b)
        elif f.endswith('_tech.cs2.parsed'): b = tech(b)
        else: assert b'jerusalem_' not in b and 'jerusalem_'.encode('utf-16le') not in b, f
        open(f'{dc}/{nf}', 'wb').write(b); fl.append(nf); rep['fichiers'] += 1
    inv[nk] = dict(ancienne_cle=k, source=ORIG[k], fichiers=len(fl), tech=any(x.endswith('_tech.cs2.parsed') for x in fl), etats=sorted({m.group(1) for x in fl for m in [re.search(r'_(destruct\d\d)', x)] if m}))
# no old key left anywhere
left = 0
for p in glob.glob(f'{OUT}/*/compiles/*'):
    b = open(p, 'rb').read()
    for m in re.finditer(rb'(?<!crusader_)jerusalem_(?:citadel_)?fort_[a-z0-9_]+', b):
        if not re.match(rb'jerusalem_fort_(stones|floor|wood|breaks|rubble|doors|corners)_atlas|jerusalem_fort_dirtmap', m.group(0)): left += 1
    u = re.findall('(?<!crusader_)jerusalem_'.encode('utf-16le'), b); 
    if 'jerusalem_'.encode('utf-16le') in b and 'crusader_jerusalem_'.encode('utf-16le') not in b: left += 1
json.dump(dict(cles=MAP, inventaire=inv, masques=sorted(masks_used)), open('/root/w/wm/renommage.json', 'w'), indent=1)
print(dict(rep), 'cles', len(KEYS), 'anciennes cles restantes', left, 'masques distincts', len(masks_used))

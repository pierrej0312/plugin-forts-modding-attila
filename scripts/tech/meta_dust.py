# -*- coding: utf-8 -*-
"""Lecture / ecriture des .meta d'animation de batiment (Attila, version 2) : VOLUMETRIC_EFFECT (poussiere) et SOUND_BUILDING.
Disposition lue sur les fichiers vanilla d'eastern_fort_straight et d'eastern_fort_gateway_e :
en-tete u32 version (2), u32 nombre ; entree : u16 + nom, u32 version (2), f32 debut, f32 fin, u16 ;
VOLUMETRIC_EFFECT : u16 + nom d'effet, 20 f32 dont [7..9] = centre (x, y, z) et [10..12] = dimensions (x, y, z) de la zone ;
SOUND_BUILDING : u32 (identifiant du son), 4 f32 dont [0..2] = position (x, y, z)."""
import struct

def parse(b):
    ver, n = struct.unpack_from('<II', b, 0); i = 8; E = []
    for _ in range(n):
        s = i
        L = struct.unpack_from('<H', b, i)[0]; i += 2; name = b[i:i + L].decode('latin1'); i += L
        if name == 'EFFECT':
            # lu sur eastern_fort_tower_c_straight_with_extension (30/11) : u32 version (5), f32 debut, f32 fin, 3 chaines u16 + texte
            # (evenement 'capture', nom d'effet, 'false'), 3 f32 position, 4 f32 quaternion, i32 (-1), f32 (1.0)
            v, t0, t1 = struct.unpack_from('<Iff', b, i); i += 12; strs = []
            for _k in range(3):
                L2 = struct.unpack_from('<H', b, i)[0]; i += 2; strs.append(b[i:i + L2].decode('latin1')); i += L2
            fl = list(struct.unpack_from('<7f', b, i)); i += 28 + 8
            E.append(dict(kind=name, start=s, fl_off=i - 36, t=(t0, t1), strs=strs, fl=fl)); continue
        v, t0, t1, flt = struct.unpack_from('<IffH', b, i); i += 14
        if name == 'VOLUMETRIC_EFFECT':
            L2 = struct.unpack_from('<H', b, i)[0]; i += 2; fx = b[i:i + L2].decode('latin1'); i += L2
            fl = list(struct.unpack_from('<20f', b, i)); i += 80
            E.append(dict(kind=name, start=s, fl_off=i - 80, t=(t0, t1), fx=fx, fl=fl))
        elif name == 'SOUND_BUILDING':
            h = struct.unpack_from('<I', b, i)[0]; i += 4
            fl = list(struct.unpack_from('<4f', b, i)); i += 16
            E.append(dict(kind=name, start=s, fl_off=i - 16, t=(t0, t1), id=h, fl=fl))
        else:
            raise ValueError('entree inconnue ' + name)
    if i != len(b): raise ValueError(f'lu {i} / {len(b)}')
    return ver, E

def patch(b, centre=None, size=None, sx=1.0, sz=1.0, dz=0.0):
    """copie de b : zone de poussiere recentree / redimensionnee ; positions des sons etirees en x (sx) et en z (sz, dz)"""
    out = bytearray(b); _, E = parse(b)
    for e in E:
        if e['kind'] == 'VOLUMETRIC_EFFECT':
            fl = e['fl'][:]
            if centre is not None: fl[7:10] = list(centre)
            if size is not None: fl[10:13] = list(size)
            struct.pack_into('<20f', out, e['fl_off'], *fl)
        elif e['kind'] == 'SOUND_BUILDING':
            fl = e['fl'][:]; fl[0] *= sx; fl[2] = fl[2] * sz + dz
            struct.pack_into('<4f', out, e['fl_off'], *fl)
    assert len(parse(bytes(out))[1]) == len(E)
    return bytes(out)

def remap_effects(b, f):
    """copie de b : positions des entrees EFFECT (fumees de capture des tours) passees par f(x, y, z) -> (x, y, z)"""
    out = bytearray(b); _, E = parse(b)
    for e in E:
        if e['kind'] == 'EFFECT': struct.pack_into('<3f', out, e['fl_off'], *[float(c) for c in f(*e['fl'][:3])])
    assert len(parse(bytes(out))[1]) == len(E)
    return bytes(out)

if __name__ == '__main__':
    import sys, glob
    for f in sys.argv[1:]:
        ver, E = parse(open(f, 'rb').read())
        vol = [e for e in E if e['kind'] == 'VOLUMETRIC_EFFECT']; snd = [e for e in E if e['kind'] == 'SOUND_BUILDING']
        eff = [e for e in E if e['kind'] == 'EFFECT']
        if eff: print('  EFFECT', len(eff), eff[0]['strs'], [[round(c, 1) for c in e['fl'][:3]] for e in eff])
        print(f.split('/')[-1], 'entrees', len(E), '| poussiere', [(e['fx'], [round(x, 2) for x in e['fl'][7:13]], round(e['t'][0], 2)) for e in vol],
              '| sons', len(snd), 'x', [round(e['fl'][0], 1) for e in snd][:20], 't', sorted(round(e['t'][0], 2) for e in snd)[:6], '...', round(max([e['t'][0] for e in snd] or [0]), 2))

def retime(b, hits, keep_before=0.2):
    """copie de b : les sons d'impact (debut >= keep_before s) recales sur nos impacts de blocs (temps, x, y, z), dans l'ordre :
    les sons vanilla sont repartis sur les impacts tries par temps (meme nombre de sons que le vanilla) ;
    les premiers sons (craquement / grondement, debut < keep_before) sont gardes tels quels"""
    out = bytearray(b); _, E = parse(b)
    snd = [e for e in E if e['kind'] == 'SOUND_BUILDING' and e['t'][0] >= keep_before]
    if not snd or not hits: return bytes(out)
    snd.sort(key=lambda e: e['t'][0]); H = sorted(hits)
    for i, e in enumerate(snd):
        t, x, y, z = H[min(len(H) - 1, int(round(i * (len(H) - 1) / max(1, len(snd) - 1))))]
        toff = e['fl_off'] - 4 - 2 - 8               # f32 debut, f32 fin, u16 avant l'identifiant du son
        struct.pack_into('<ff', out, toff, float(t), float(t))
        fl = e['fl'][:]; fl[0], fl[1], fl[2] = float(x), float(y), float(z)
        struct.pack_into('<4f', out, e['fl_off'], *fl)
    assert len(parse(bytes(out))[1]) == len(E)
    return bytes(out)

# -*- coding: utf-8 -*-
"""AI hint polygons of a COMPILED battlefield tile (27 Dec 2026).
Reads <tile>/battlefield/ai_hint_polyline_marker.markers and lists the polygons by hint type. Exit code 1 when a siege map has no fort perimeter.

Why: on 26 Dec 2026 the AIH_FORT_PERIMETER polygon disappeared from the TEd project between two regenerations; the map then crashed at the deployment
screen whenever the author played the defender (Empire.Retail.dll + 0x2BEE01, game 1.6.0: the battle AI reads the position of the fort object, which
does not exist without a perimeter). Drawing the perimeter again cured it [in game].

File layout (measured on three compiled tiles): 152 bytes of header (two UTF-16 names), u32 number of polylines, then per polyline u32 n and n pairs of
floats (tile coordinates: TEd X = 2 x, TEd Y = 2 (1024 - z)); then u16 number of groups and per group u16 (1), u32 type id, u32 n, n u32 polyline numbers.
Type ids seen: 1 AIH_DEFENSIVE_HILL, 8 AIH_AMBUSH_FOREST, 17 AIH_FORT_APPROACH, 19 AIH_BEACH_LANDING, 35 AIH_FORT_PERIMETER, 36 AIH_BEACH_LANDING_FORT_APPROACH.

usage: python3 aihints.py <path of ai_hint_polyline_marker.markers> [--no-fort]"""
import sys, struct
NAMES = {1: 'AIH_DEFENSIVE_HILL', 8: 'AIH_AMBUSH_FOREST', 17: 'AIH_FORT_APPROACH', 19: 'AIH_BEACH_LANDING', 35: 'AIH_FORT_PERIMETER', 36: 'AIH_BEACH_LANDING_FORT_APPROACH'}
def read(b):
    i = 152; cnt = struct.unpack_from('<I', b, i)[0]; i += 4; P = []
    for _ in range(cnt):
        n = struct.unpack_from('<I', b, i)[0]; i += 4; v = struct.unpack_from('<%df' % (2 * n), b, i); i += 8 * n; P.append([(v[2 * k], v[2 * k + 1]) for k in range(n)])
    ng = struct.unpack_from('<H', b, i)[0]; i += 2; G = []
    for _ in range(ng):
        one, ty, n = struct.unpack_from('<HII', b, i); i += 10; G.append((ty, list(struct.unpack_from('<%dI' % n, b, i)))); i += 4 * n
    assert i == len(b), ('bytes left', len(b) - i)
    return P, G
if __name__ == '__main__':
    P, G = read(open(sys.argv[1], 'rb').read()); print('%d polylines, %d groups' % (len(P), len(G)))
    for ty, idx in G:
        print('  type %2d %-34s %3d' % (ty, NAMES.get(ty, '(not seen before)'), len(idx)))
        if ty == 35:
            for q in idx:
                xs = [p[0] for p in P[q]]; zs = [p[1] for p in P[q]]; n = len(P[q]); a = abs(sum(xs[k] * zs[(k + 1) % n] - xs[(k + 1) % n] * zs[k] for k in range(n)) / 2) * 4
                print('       perimeter: %d points, TEd X %.0f..%.0f, Y %.0f..%.0f, %.0f m2' % (n, 2 * min(xs), 2 * max(xs), 2 * (1024 - max(zs)), 2 * (1024 - min(zs)), a))
    if '--no-fort' not in sys.argv and not any(ty == 35 and idx for ty, idx in G):
        print('NO FORT PERIMETER: a siege map without AIH_FORT_PERIMETER crashes at the deployment screen when the player defends'); sys.exit(1)

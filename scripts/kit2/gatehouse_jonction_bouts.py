# 20 dec (auteur : pas de ligne bleue WCE au gatehouse). Bords x = +-10 des plateformes alignes sur ceux du straight (coins z 0,5 / 3 / 9,
# comme eastern_fort_gateway_e) : bouts piece03/04 sans coin a z 2 ; fin du tunnel (piece01) de z 3 a 9 au bord, 3 a 7 a x +-8.
# Usage : python3 gatehouse_jonction_bouts.py <tech entree> <tech sortie>
import sys; sys.path.insert(0, '/root/w'); import cs2rw
D = cs2rw.read(open(sys.argv[1], 'rb').read())
for pc in D['pieces']:
    for ds in pc['destructs']:
        if ds['index']: continue
        for q in ds['platforms']['polys']:
            V = q['verts']; y = V[0][1]
            if max(abs(v[0]) for v in V) < 9.9: continue
            s = -1 if min(v[0] for v in V) < -9.9 else 1; zs = sorted(v[2] for v in V)
            if zs[0] >= 1.9 and zs[-1] >= 6.9:
                q['verts'] = [[-10, y, 3.0], [-10, y, 9.0], [-8, y, 7.0], [-8, y, 3.0]] if s < 0 else [[8, y, 3.0], [8, y, 7.0], [10, y, 9.0], [10, y, 3.0]]
            else:
                q['verts'] = [v for v in V if not (abs(abs(v[0]) - 10) < 1e-3 and abs(v[2] - 2) < 1e-3)]
open(sys.argv[2], 'wb').write(cs2rw.write(D))

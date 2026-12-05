# -*- coding: utf-8 -*-
"""Copie de TEST du fichier tech des murs a portes (stairs_door, stairs_door_toit) v3. Le tech du kit n'est pas touche.
Etats intact et endommage de piece01 :
  - escalier et palier elargis a 4,0 m (z 9,3 .. 13,3), palier allonge pour DEUX portes (x 4,2 .. 9,7), contour et boite 12,6 -> 13,6 ;
  - plateformes du chemin de ronde decoupees autour des tremies (trou x 1,9 .. 7,6 ; z 7,0 .. 8,8) ;
  - 6 passages : 3 par porte (x 5,1 / 5,6 / 6,1 et 7,8 / 8,3 / 8,8), sorties comme le vanilla eastern_fort_straight_with_doors_a :
    2 au bout d'entree de chaque tremie et 1 par-dessus le long cote, vers la bande avant ; sommet a 0,46 m dans le trou, b 0,04 m dehors ;
  - lignes EF : celles qui traversaient ou longeaient les tremies sont coupees a 0,75 m du trou ; plateforme parente recalculee ;
  - collision de l'escalier : sommets deplaces (z 12,3 -> 13,6 ; haut de rampe x 6,5 -> 3,6). Etat detruit : non modifie.
usage : python tech_portes.py <kit> [<kit> ...]     (kit = straight_stairs_door, straight_stairs_door_toit)"""
import sys, os, json, copy
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2'); import cs2rw
XC = 6.25; HX0, HX1, HZ0, HZ1 = XC - 2.85, XC + 2.85, 7.0, 9.0                       # trou des deux tremies, margelles comprises
def eq(a, b): return abs(a - b) < 0.03
def quad(t, x0, x1, z0, z1, y=15.0):
    p = copy.deepcopy(t); p['verts'] = [[x1, y, z0], [x0, y, z0], [x0, y, z1], [x1, y, z1]]; return p
def dedans(poly, x, z):
    v = poly['verts']; s = 0
    for i in range(len(v)):
        a, b = v[i], v[(i + 1) % len(v)]; c = (b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0])
        if abs(c) < 1e-6: continue
        if s == 0: s = 1 if c > 0 else -1
        elif (c > 0) != (s > 0): return False
    return True
E0 = (-0.5, 0.0, 0.5); DR = (4.9, 7.6)                       # 3 entrees par porte, portes centrees sur x 4,9 et 7,6
PIPES = [(DR[0] + E0[0], [(HX0 + 0.46, 7.55), (HX0 - 0.04, 7.55)]), (DR[0] + E0[1], [(HX0 + 0.46, 8.25), (HX0 - 0.04, 8.25)]), (DR[0] + E0[2], [(HX0 + 1.15, 7.46), (HX0 + 1.15, 6.96)]),
         (DR[1] + E0[0], [(HX1 - 1.15, 7.46), (HX1 - 1.15, 6.96)]), (DR[1] + E0[1], [(HX1 - 0.46, 8.25), (HX1 + 0.04, 8.25)]), (DR[1] + E0[2], [(HX1 - 0.46, 7.55), (HX1 + 0.04, 7.55)])]
R = {}
for kit in sys.argv[1:]:
    key = 'jerusalem_fort_' + kit; d = cs2rw.read(open(f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed', 'rb').read()); pc = d['pieces'][0]; rep = []
    for si, ds in enumerate(pc['destructs'][:2]):
        n = dict(etat=si, escalier=0, chemin=0, contour=0, efl_coupees=0, efl_supprimees=0, efl_sans_plateforme=0)
        P = ds['platforms']['polys']; walk = [i for i, p in enumerate(P) if all(eq(v[1], 15.0) for v in p['verts']) and max(v[2] for v in p['verts']) > 8.9]
        for p in P:                                                             # escalier et palier
            if any(eq(v[2], 12.3) for v in p['verts']):
                for v in p['verts']:
                    if eq(v[2], 12.3): v[2] = 13.3
                    if eq(v[0], 6.5): v[0] = 3.6
                n['escalier'] += 1
        zf = min(v[2] for i in walk for v in P[i]['verts'])                      # bord avant de la bande du fond : 3,0
        # 5 Dec (tech review v9, B2): the first cut (one strip z 3..7 over 20 m + two quads z 7..9) left the module edge x +-10 split at z 7 while every
        # neighbour has one edge z 3..9. New cut, no vertex of a polygon inside the edge of another (as vanilla, which uses triangles for that):
        def poly(t, pts, y=15.0):
            p = copy.deepcopy(t); p['verts'] = [[float(x), y, float(z)] for x, z in pts][::-1]; return p
        t = P[walk[0]]; X8 = 8.0
        new = [poly(t, [(-10, zf), (-X8, zf), (HX0, HZ0), (HX0, 9.0), (-10, 9.0)]), poly(t, [(-X8, zf), (X8, zf), (HX1, HZ0), (HX0, HZ0)]),
               poly(t, [(X8, zf), (10, zf), (HX1, HZ0)]), poly(t, [(10, zf), (10, 9.0), (HX1, 9.0), (HX1, HZ0)])]
        assert len(walk) == 3, (kit, si, walk)
        for i, q in zip(walk, new[:3]): P[i] = q
        P.append(new[3])
        n['chemin'] = 4; n['largeur_libre_devant_tremies_m'] = round(HZ0 - min(v[2] for p in P for v in p['verts'] if eq(v[1], 15.0)), 2)
        for poly in ds['nogo']:
            for xy, tt in poly:
                if eq(xy[1], 12.6): xy[1] = 13.6; n['contour'] += 1
        for ln in ds['lines']:
            for v in ln['verts']:
                if eq(v[2], 12.6): v[2] = 13.6; n['contour'] += 1
        if eq(ds['bbox'][5], 12.6): ds['bbox'][5] = 13.6
        nc = 0                                                                  # collision : memes sommets deplaces (les faces ne portent que des indices et des aretes)
        for v in ds['collision']['verts']:
            if eq(v[2], 12.3): v[2] = 13.6; nc += 1
            if eq(v[0], 6.5) and v[2] > 9.2: v[0] = 3.6; nc += 1
        n['collision_sommets'] = nc
        for pp, (xe, ex) in zip(ds['pipes'], PIPES):
            pp['verts'] = [[xe, 7.5, 12.8], [xe, 8.0, 9.0], [ex[0][0], 15.0, ex[0][1]], [ex[1][0], 15.0, ex[1][1]]]
        E = []
        for e in ds['eflines']:
            s, f = e['start'], e['end']
            if eq(s[1], 15.0) and eq(f[1], 15.0) and HZ0 - 0.6 < s[2] < HZ1 + 0.05 and eq(s[2], f[2]):      # y compris la ligne z 6,5, a 0,5 m du trou (le vanilla coupe la sienne)
                a, b = sorted((s[0], f[0])); m = 0.75                             # 0,75 m : les sorties tombent a plus de 0,7 m d'une ligne (vanilla : 0,47 m au moins)
                if a > HX0 - m and b < HX1 + m: n['efl_supprimees'] += 1; continue
                if a < HX0 - m < b or a < HX1 + m < b:                          # coupee au bord du trou (deux morceaux si elle le traverse)
                    for u0, u1 in ((a, min(b, HX0 - m)), (max(a, HX1 + m), b)):
                        if u1 - u0 > 0.1:
                            g = copy.deepcopy(e); lo, hi = (g['start'], g['end']) if s[0] <= f[0] else (g['end'], g['start']); lo[0], hi[0] = u0, u1; E.append(g)
                    n['efl_coupees'] += 1; continue
            E.append(e)
        for i, e in enumerate(E):
            e['name'] = f"EFline_{ds['name']}_line{i + 1:02d}"; mx, mz, my = (e['start'][0] + e['end'][0]) / 2, (e['start'][2] + e['end'][2]) / 2, (e['start'][1] + e['end'][1]) / 2
            if eq(my, 15.0):
                k = [j for j, p in enumerate(P) if all(eq(v[1], 15.0) for v in p['verts']) and dedans(p, mx, mz)]
                if k: e['parent'] = k[0]
                else: n['efl_sans_plateforme'] += 1
        ds['eflines'] = E; n['eflines'] = len(E); rep.append(n)
    O = f'/root/w/geo/kit2/jeu_test_{kit}/{key}'; os.makedirs(O, exist_ok=True)
    b = cs2rw.write(d); open(f'{O}/{key}_tech.cs2.parsed', 'wb').write(b); cs2rw.read(b); R[key] = rep
print(json.dumps(R, indent=1)); json.dump(R, open('/root/w/geo/kit2/rapport_tech_portes.json', 'w'), indent=1)

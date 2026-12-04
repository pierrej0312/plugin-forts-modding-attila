# -*- coding: utf-8 -*-
"""Surface de cassure de l'APERCU de tour detruite (meme principe que le vanilla : seul le haut tombe). Deterministe : sert a tower2.py
(volume a soustraire, variable d'environnement DETRUIT=1) et a tour_detruite_apercu.py (retrouver les faces de cassure).
Repere Blender : X = -x jeu, Y = -z jeu, Z = y jeu."""
import math, random, bmesh
XM, Z0, Z1, PAS, HAUT = 6.42, -6.3, 14.7, 0.65, 60.0      # Z0 : jusqu'au devant de la breteche (z jeu -5,72)
def _noise(seed, scale):
    r = random.Random(seed); G = {}
    def g(i, j):
        if (i, j) not in G: G[(i, j)] = r.uniform(-1, 1)
        return G[(i, j)]
    def n(x, z):
        x /= scale; z /= scale; i, j = math.floor(x), math.floor(z); fx, fz = x - i, z - j; sx, sz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
        return (g(i, j) * (1 - sx) + g(i + 1, j) * sx) * (1 - sz) + (g(i, j + 1) * (1 - sx) + g(i + 1, j + 1) * sx) * sz
    return n
_n1 = _noise(4401, 2.0); _n2 = _noise(4402, 0.7)
def h(x, z):                                   # x, z du jeu -> hauteur de la cassure
    n = 1.2 * _n1(x, z) + 0.5 * _n2(x, z)
    if z < 2.0: v = 16.0 + n                   # mur de facade : moignon de 1 a 2 m au-dessus du chemin de ronde
    elif z < 7.0: v = 16.6 + 0.6 * n           # passage : la voute a disparu, le sol a 15 m reste
    else: v = 17.0 + 1.1 * n                   # cote ville : parois des cages de 1,5 a 3 m, cages a ciel ouvert
    return max(v, 15.45)
def grille():
    r = random.Random(4242); nx = int(round(2 * XM / PAS)); nz = int(round((Z1 - Z0) / PAS)); P = []
    for i in range(nx + 1):
        row = []
        for j in range(nz + 1):
            x = -XM + 2 * XM * i / nx + (r.uniform(-0.2, 0.2) if 0 < i < nx else 0.0); z = Z0 + (Z1 - Z0) * j / nz + (r.uniform(-0.2, 0.2) if 0 < j < nz else 0.0)
            row.append((-x, -z, h(x, z)))
        P.append(row)
    D = [[r.random() < 0.5 for j in range(nz)] for i in range(nx)]
    return P, D
def triangles():
    P, D = grille(); T = []
    for i in range(len(P) - 1):
        for j in range(len(P[0]) - 1):
            a, b, c, d = P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]
            T += [(a, b, c), (a, c, d)] if D[i][j] else [(a, b, d), (b, c, d)]
    return T
def solide():
    """volume ferme : dessous = cassure, dessus a Z = HAUT"""
    P, D = grille(); bm = bmesh.new(); ni, nj = len(P), len(P[0])
    lo = [[bm.verts.new(p) for p in row] for row in P]; hi = [[bm.verts.new((p[0], p[1], HAUT)) for p in row] for row in P]
    for i in range(ni - 1):
        for j in range(nj - 1):
            a, b, c, d = lo[i][j], lo[i][j + 1], lo[i + 1][j + 1], lo[i + 1][j]
            if D[i][j]: bm.faces.new((a, b, c)); bm.faces.new((a, c, d))
            else: bm.faces.new((a, b, d)); bm.faces.new((b, c, d))
            bm.faces.new((hi[i][j], hi[i + 1][j], hi[i + 1][j + 1], hi[i][j + 1]))
    for i in range(ni - 1):
        bm.faces.new((lo[i][0], lo[i + 1][0], hi[i + 1][0], hi[i][0])); bm.faces.new((lo[i + 1][-1], lo[i][-1], hi[i][-1], hi[i + 1][-1]))
    for j in range(nj - 1):
        bm.faces.new((lo[0][j + 1], lo[0][j], hi[0][j], hi[0][j + 1])); bm.faces.new((lo[-1][j], lo[-1][j + 1], hi[-1][j + 1], hi[-1][j]))
    return bm

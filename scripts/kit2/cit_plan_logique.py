# -*- coding: utf-8 -*-
"""Plan of the citadel, logic layer (6 Dec 2026): for every building, read from its TECH file: hard outline, platforms (colour = height), EF lines, teleport passages,
arrow emitters. Rebuilt buildings come from lot_citadelle (posed with the origin / angle written in docs 23, 23b); the others from the draft (cit/destr/final, pose table).
World frame of the draft pose table: x to the right, z up. usage: python3 plan_logique.py <out.png> [zoom key]"""
import sys, json, math
sys.path.insert(0, '/root/w'); import cs2rw
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
OUT = sys.argv[1]; ZOOM = sys.argv[2] if len(sys.argv) > 2 else None
PT = json.load(open('/root/w/cit/destr/final/table_de_pose.json')); LOT = '/root/w/geo/kit2/lot_citadelle'; DR = '/root/w/cit/destr/final'; P = 'jerusalem_citadel_fort_'
NEW = {'m1': ((1.55, 0.5), 90.0), 'm3a': ((1.7, -0.175), 90.0), 'm3b': ((7.7, 0.0), 90.0), 'e2': ((2.9, 0.0), 90.0), 'm6a': ((0.0, -7.99), 0.0), 'm6b': ((-1.3, 0.75), 270.0), 'm6c': ((-9.3, 0.0), 270.0), 'bastion': ((0, 0), 0), 't1': ((-5.55, -1.63), 26.58), 't2': ((0, 0), 0), 't3': ((0, 0), 0), 't6': ((1.81, -1.15), 238.83), 't4_minaret': ((0, 0), 0), 'm10b': ((-10.646, 2.450), 204.8),
       'm10': ((-1.421, 3.195), 204.8), 'm7': ((-3.424, -0.164), 266.71), 'e1': ((-4.47, -0.225), 270.0), 'm12': ((0, 0), 0), 'massif': ((0, 0), 0), 'p1': ((0.050, 0.154), 90.0), 'p2': ((-0.173, -0.174), 267.3), 'm4': None}
SKIP = ('minaret', 't4')
def hcol(y): return '#f3d9a4' if y < 15.5 else '#f4b183' if y < 19.5 else '#e98a6b' if y < 24.5 else '#c96a6a'
fig, ax = plt.subplots(figsize=(22, 26) if not ZOOM else (16, 16)); ax.set_aspect('equal'); tot = dict(ef=0, pipes=0, em=0, plat=0); rows = []
for key, pose in sorted(PT.items()):
    k = key[len(P):]
    if k in SKIP: continue
    new = k in NEW; px, pz = pose['x'], pose['z']
    if k == 'm4': px, pz = 44.0, -103.35; org, ang = (0, 0), 0.0
    elif new: org, ang = NEW[k]
    else: org, ang = (0, 0), 0.0
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def W(x, z): return (px + org[0] + x * ca - z * sa, pz + org[1] + x * sa + z * ca)
    def Wd(x, z): return (x * ca - z * sa, x * sa + z * ca)
    d = cs2rw.read(open(f"{LOT if new else DR}/{key}/{key}_tech.cs2.parsed", 'rb').read()); n = dict(ef=0, pipes=0, em=0, plat=0); cx = []
    for pc in d['pieces']:
        de = pc['destructs'][0]
        for q in de['platforms']['polys']:
            pts = [W(v[0], v[2]) for v in q['verts']]; y = sum(v[1] for v in q['verts']) / len(q['verts']); n['plat'] += 1
            ax.add_patch(Polygon(pts, closed=True, fc=hcol(y), ec='#8a6d3b', lw=0.4, alpha=0.9, zorder=2))
        for l in de['lines']:
            if l['type'] == 5:
                pts = [W(v[0], v[2]) for v in l['verts']]; cx += pts
                ax.add_patch(Polygon(pts, closed=True, fc='none', ec='black' if new else '#888888', lw=1.6 if new else 1.0, ls='-' if new else '--', zorder=3))
        for l in de['eflines']:
            s, e = W(l['start'][0], l['start'][2]), W(l['end'][0], l['end'][2]); n['ef'] += 1
            ax.plot([s[0], e[0]], [s[1], e[1]], color='#1a8f3a' if l['action'] != 3 else '#7fc98f', lw=1.3, zorder=4)
        for q in de['pipes']:
            v = q['verts']; s, e = W(v[0][0], v[0][2]), W(v[-1][0], v[-1][2]); n['pipes'] += 1
            ax.annotate('', xy=e, xytext=s, arrowprops=dict(arrowstyle='->', color='#d0021b', lw=1.2), zorder=6)
            ax.plot([s[0]], [s[1]], 's', color='#d0021b', ms=3.5, zorder=6)
        for em in de['arrow_emitters']:
            m = em['m']; p = W(m[12], m[14]); dv = Wd(m[4], m[6]); n['em'] += 1
            ax.plot([p[0]], [p[1]], 'o', color='#1f5fd0', ms=3.2, zorder=7); ax.plot([p[0], p[0] + 2.2 * dv[0]], [p[1], p[1] + 2.2 * dv[1]], color='#1f5fd0', lw=0.9, zorder=7)
    for t in tot: tot[t] += n[t]
    if cx:
        mx, mz = sum(p[0] for p in cx) / len(cx), sum(p[1] for p in cx) / len(cx)
        ax.text(mx, mz, k + ('' if new else '\n(ébauche)'), ha='center', va='center', fontsize=10 if not ZOOM else 13, weight='bold' if new else 'normal', color='black' if new else '#555555', zorder=9,
                bbox=dict(fc='white', ec='none', alpha=0.6, pad=1.0))
    rows.append((k, 'refait' if new else 'ébauche', n['plat'], n['ef'], n['pipes'], n['em']))
    if ZOOM == k: xs = [p[0] for p in cx]; zs = [p[1] for p in cx]; ax.set_xlim(min(xs) - 14, max(xs) + 14); ax.set_ylim(min(zs) - 14, max(zs) + 14)
ax.autoscale_view() if not ZOOM else None
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
leg = [Line2D([0], [0], color='black', lw=1.6, label='contour dur, bâtiment refait'), Line2D([0], [0], color='#888888', lw=1.0, ls='--', label="contour dur, ébauche (pas encore refait)"),
       Patch(fc=hcol(15), ec='#8a6d3b', label='plateforme à 15 m'), Patch(fc=hcol(19), ec='#8a6d3b', label='plateforme de 16 à 19 m'), Patch(fc=hcol(20), ec='#8a6d3b', label='plateforme de 20 à 24 m'), Patch(fc=hcol(30), ec='#8a6d3b', label='plateforme au-dessus de 24 m'),
       Line2D([0], [0], color='#1a8f3a', lw=1.6, label="ligne EF au parapet (actions 18 à 21)"), Line2D([0], [0], color='#7fc98f', lw=1.6, label='ligne EF en retrait (action 3)'),
       Line2D([0], [0], color='#d0021b', lw=1.2, marker='s', ms=4, label='passage à téléportation (carré = entrée, flèche = sortie)'), Line2D([0], [0], color='#1f5fd0', lw=0.9, marker='o', ms=4, label='émetteur de flèches et sa direction de tir')]
ax.legend(handles=leg, loc='upper left', fontsize=11, framealpha=0.95)
ax.set_title("Citadelle de Jérusalem : plan logique lu dans les fichiers tech (13 décembre 2026)" + (f" : {ZOOM}" if ZOOM else '') + "\ntrait plein = refait (lot_citadelle_v43), tirets = ébauche du 29 novembre ; rien n'est testé en jeu", fontsize=14)
ax.set_xlabel('x (m)'); ax.set_ylabel('z (m)'); ax.grid(True, lw=0.3, alpha=0.5)
fig.savefig(OUT, dpi=110 if not ZOOM else 120, bbox_inches='tight')
print('TOTAL', tot); print('| bâtiment | état | plateformes | lignes EF | passages | émetteurs |'); print('|---|---|---|---|---|---|')
for r in rows: print('| `%s` | %s | %d | %d | %d | %d |' % r)

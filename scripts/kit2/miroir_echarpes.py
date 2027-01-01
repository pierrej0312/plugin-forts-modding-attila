# Retourne (miroir vertical) les echarpes 3D du vantail dont l'echarpe descend du pivot vers le joint (16 dec. 2026, auteur : « oui applique cette modification »).
# Une echarpe travaille en compression : elle doit partir du bas cote pivot et monter vers le joint. usage: python miroir_echarpes.py -- <sale.blend> [--test]
import bpy, bmesh, sys
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; P = A[0]; TEST = '--test' in A
bpy.ops.wm.open_mainfile(filepath=P)
o = bpy.data.objects['piece02_vantaux']; Mw = o.matrix_world; Mi = Mw.inverted()
gi = {g.index: g.name.split('.')[0] for g in o.vertex_groups}
bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active; bm.verts.ensure_lookup_table()
W = {v: Mw @ v.co for v in bm.verts}
def grp(v): return {gi.get(k) for k in v[dl].keys()}
leaf = {}
for n in ('vantail_gauche', 'vantail_droit'):
    xs = [W[v].x for v in bm.verts if n in grp(v)]; leaf[n] = (min(xs), max(xs))
cmid = (leaf['vantail_gauche'][0] + leaf['vantail_gauche'][1] + leaf['vantail_droit'][0] + leaf['vantail_droit'][1]) / 4
# ilots
seen = set(); isl = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; comp = []; seen.add(v)
    while st:
        a = st.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    isl.append(comp)
rep = []; flip = []
for comp in isl:
    gs = set().union(*[grp(v) for v in comp]); n = next((x for x in ('vantail_gauche', 'vantail_droit') if x in gs), None)
    if n is None or 'barre' in gs: continue
    P_ = [W[v] for v in comp]; xe = max(p.x for p in P_) - min(p.x for p in P_); ze = max(p.z for p in P_) - min(p.z for p in P_)
    if not (1.5 < ze < 4.0 and xe > 2.0): continue
    lo, hi = leaf[n]; cx = (lo + hi) / 2; hinge = lo if abs(lo - cmid) > abs(hi - cmid) else hi
    zt = max(p.z for p in P_); zb = min(p.z for p in P_)
    xt = sum(p.x for p in P_ if p.z > zt - 0.05) / len([p for p in P_ if p.z > zt - 0.05]); xb = sum(p.x for p in P_ if p.z < zb + 0.05) / len([p for p in P_ if p.z < zb + 0.05])
    mauvais = abs(xt - hinge) < abs(xb - hinge)          # le haut est cote pivot : a retourner
    rep.append((n, round(zb, 2), round(zt, 2), 'haut x', round(xt, 2), 'bas x', round(xb, 2), 'pivot', round(hinge, 2), 'A RETOURNER' if mauvais else 'bon'))
    if mauvais: flip.append((comp, cx))
for r in rep: print('ECHARPE', *r)
for comp, cx in flip:
    for v in comp:
        p = W[v]; v.co = Mi @ Vector((2 * cx - p.x, p.y, p.z))
    fs = {f for v in comp for f in v.link_faces}; bmesh.ops.reverse_faces(bm, faces=list(fs))
print('RETOURNEES', len(flip), 'sur', len(rep))
if not TEST:
    bm.to_mesh(o.data); o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=P, compress=True); print('SAUVE', P)
import os; os._exit(0)

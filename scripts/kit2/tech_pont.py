# -*- coding: utf-8 -*-
"""Tech file of a kit stone bridge (kit_pont.py), 21 Dec 2026. One piece, one state. Not tested in game.
Base file: the vanilla bridge_wood_complete tech (version 13), the only vanilla bridge with real platforms. What is kept from it: the pattern.
- deck = ONE platform with flags [0,0,0] (a region of its own in the nav graph);
- beyond each foot, one ground platform [0,1,0] that dips under the terrain (vanilla: 3.6 m down over 6 m);
- hard outline `piece01_destruct01_hard01` (type 5) and the same ring as no-go.
Rules read in the game's code by the WCE authors (docs/re/platforms_and_bridges.md), applied here:
- rule 4: the normal agrees with the corners (heights are recomputed from the plane through vertex 0);
- rule 5: each foot edge runs between two CONSECUTIVE corners of the hard outline (0.0141 m), and the ground must be within 1.0 m of the deck at both
  corners (bridge category). So the outline has a corner at each end of both foot edges;
- the outline is 0.6 m wider than the deck on each side (parapets): the SIDE edges of the deck match no outline edge, so the ground can never link to the
  side of the deck (on vanilla bridge_wood_complete they match; there the deck stands 1.2 m above its feet).
Outline corners carry the height of the foot they stand at (vanilla writes 0): if the building is tilted in TEd they stay over the platform corners.
usage: python3 tech_pont.py <KIT> <output folder>"""
import sys, os, copy, math, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2')
os.environ['KIT'] = sys.argv[1]
import cs2rw, tech_common as TC, kit2_cfg as CF
K = CF.KEY; O = sys.argv[2]; G = json.load(open(f'{CF.W}/{CF.KIT}_geo.json'))
HL, HW, BW, PH, D0, FOUND, RISE, AB, PW, CW, CZ, SPAN, ARCH_H, AD, AL = (G[k] for k in ('HL', 'HW', 'BW', 'PH', 'D0', 'FOUND', 'RISE', 'AB', 'PW', 'CW', 'CZ', 'SPAN', 'ARCH_H', 'AD', 'AL'))
AI, AT = G['AI'], G['AT']
def hh(z): return D0 + RISE * (z + HL) / (2 * HL)          # game frame: low foot at z = -HL
d = cs2rw.read(open('/root/w/geo/kit2/pont/bridge_wood_complete_tech.cs2.parsed', 'rb').read()); assert [p['name'] for p in d['pieces']] == ['piece01'] and len(d['pieces'][0]['destructs']) == 1
de = d['pieces'][0]['destructs'][0]; T0 = copy.deepcopy(de['platforms']['polys'][0]); TG = copy.deepcopy(de['platforms']['polys'][3]); assert T0['flags'] == [0, 0, 0] and TG['flags'] == [0, 1, 0]
def poly(tpl, pts):
    q = copy.deepcopy(tpl); q['verts'] = [[float(a) for a in p] for p in pts]
    a, b, c = q['verts'][0], q['verts'][1], q['verts'][2]; u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.sqrt(sum(t * t for t in n)); n = [t / L for t in n]
    assert n[1] > 0, 'winding'; q['normal'] = n; return q
# approach ramps (AD, AL from the model): ground platforms on the modelled stone ramps. WCE docs, 'Ground platforms as the ground' (inferred from the working vanilla river
# crossings, not traced): the ground height at a foot is taken from a ground platform lying on that foot edge, so the foot links even when the terrain is lower.
deck = poly(T0, [(-HW, hh(-HL), -HL), (-HW, hh(HL), HL), (HW, hh(HL), HL), (HW, hh(-HL), -HL)])
ap_hi = poly(TG, [(-HW, hh(HL), HL), (-HW, hh(HL) - AD, HL + AL), (HW, hh(HL) - AD, HL + AL), (HW, hh(HL), HL)])
ap_lo = poly(TG, [(HW, hh(-HL), -HL), (HW, hh(-HL) - AD, -HL - AL), (-HW, hh(-HL) - AD, -HL - AL), (-HW, hh(-HL), -HL)])
de['platforms']['polys'] = [deck, ap_hi, ap_lo]
ring = [(BW, -HL), (BW, HL), (HW, HL), (-HW, HL), (-BW, HL), (-BW, -HL), (-HW, -HL), (HW, -HL)]
hl = [l for l in de['lines'] if l['type'] == 5]; assert len(hl) == 1 and len(de['lines']) == 1 and hl[0]['name'] == 'piece01_destruct01_hard01'
hl[0]['verts'] = [[float(x), float(hh(z)), float(z)] for x, z in ring]; de['nogo'] = [[([float(x), float(z)], 2) for x, z in ring]]
# collision: abutments, pier, masonry over the two openings (apex to deck + the two haunches), parapets, cutwaters. Approximation of the arches.
def pr(x0, x1, z0, z1, y0, top=None):
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; t = [hh(z) if top is None else top for _, z in q]; return [[x, y0, z] for x, z in q] + [[x, t[i], z] for i, (x, z) in enumerate(q)]
WB = BW - AI
SOL = [[[x, hh(HL) - AT, z] for x, z in ((-WB, HL), (WB, HL), (WB, HL + AL), (-WB, HL + AL))] + [[x, y, z] for x, y, z in ((-WB, hh(HL), HL), (WB, hh(HL), HL), (WB, hh(HL) - AD, HL + AL), (-WB, hh(HL) - AD, HL + AL))],
       [[x, hh(-HL) - AT, z] for x, z in ((-WB, -HL - AL), (WB, -HL - AL), (WB, -HL), (-WB, -HL))] + [[x, y, z] for x, y, z in ((-WB, hh(-HL) - AD, -HL - AL), (WB, hh(-HL) - AD, -HL - AL), (WB, hh(-HL), -HL), (-WB, hh(-HL), -HL))],
       pr(-BW, BW, -HL, -HL + AB, FOUND), pr(-BW, BW, HL - AB, HL, FOUND)]
UNE = len(G['ARCS']) == 1          # 22 Dec: half-length module, one arch, no pier
if not UNE: SOL.append(pr(-BW, BW, -PW / 2, PW / 2, FOUND))
OPEN = [(-SPAN / 2, SPAN / 2)] if UNE else [(-PW / 2 - SPAN, -PW / 2), (PW / 2, PW / 2 + SPAN)]
for a, b in OPEN:
    s = hh((a + b) / 2) - 0.9 - ARCH_H; ap = s + ARCH_H; q = s + 0.661 * SPAN
    SOL += [pr(-BW, BW, a, b, ap), pr(-BW, BW, a, a + SPAN / 4, q, ap), pr(-BW, BW, b - SPAN / 4, b, q, ap)]
for sg in (1, -1):
    x0, x1 = sorted((sg * HW, sg * BW)); SOL.append([[x, hh(z), z] for x, z in ((x0, -HL), (x1, -HL), (x1, HL), (x0, HL))] + [[x, hh(z) + PH, z] for x, z in ((x0, -HL), (x1, -HL), (x1, HL), (x0, HL))])
    x0, x1 = sorted((sg * BW, sg * (BW + CW / 2)))
    if not UNE: SOL.append(pr(x0, x1, -PW / 2, PW / 2, FOUND, CZ))
c = de['collision']; s = TC.outward_sign(c); de['collision'] = TC.recode(c, [t if s > 0 else [t[0], t[2], t[1]] for p in SOL for t in TC.box_tris(p)])
TC.smoke(de, [(x, hh(z * HL / 14.73) + 0.1, z * HL / 14.73) for x, z in ((-4.0, -9.0), (4.0, -4.0), (0.0, 0.0), (-4.0, 5.0), (4.0, 10.0))]); de['vfx2'] = copy.deepcopy(de['vfx']); de['vfx2_att'] = copy.deepcopy(de['vfx_att'])
BB = [-(BW + CW), FOUND, -HL - AL, BW + CW, hh(HL) + PH, HL + AL]; d['bbox'][:] = BB
if len(de['bbox']) == 6: de['bbox'][:] = BB
os.makedirs(O, exist_ok=True); F = f'{O}/{K}_tech.cs2.parsed'; open(F, 'wb').write(cs2rw.write(d)); r = cs2rw.read(open(F, 'rb').read()); r1 = r['pieces'][0]['destructs'][0]
# ---- checks on the file read back
P = r1['platforms']['polys']; OUTL = [(v[0], v[2]) for v in r1['lines'][0]['verts']]; n = len(OUTL); ok5 = 0; side = 0; okn = 0
for q in P:
    a = q['verts'][0]; okn += all(abs(sum(q['normal'][i] * (v[i] - a[i]) for i in range(3))) < 1e-3 for v in q['verts'])
dk = P[0]['verts']; m = len(dk)
for i in range(m):
    e0, e1 = (dk[i][0], dk[i][2]), (dk[(i + 1) % m][0], dk[(i + 1) % m][2])
    hit = any(math.hypot(OUTL[j][0] - e1[0], OUTL[j][1] - e1[1]) <= 0.0141 and math.hypot(OUTL[(j + 1) % n][0] - e0[0], OUTL[(j + 1) % n][1] - e0[1]) <= 0.0141 for j in range(n)) or \
          any(math.hypot(OUTL[j][0] - e0[0], OUTL[j][1] - e0[1]) <= 0.0141 and math.hypot(OUTL[(j + 1) % n][0] - e1[0], OUTL[(j + 1) % n][1] - e1[1]) <= 0.0141 for j in range(n))
    foot = abs(e0[1] - e1[1]) < 1e-6
    if foot and hit: ok5 += 1
    if not foot and hit: side += 1
print('TECH', K, 'version', r['version'], 'states', [len(p['destructs']) for p in r['pieces']], 'platforms', [(q['flags'], [[round(t, 2) for t in v] for v in q['verts']]) for q in P])
print('  normals', [[round(t, 3) for t in q['normal']] for q in P], 'normal agrees with corners', okn, 'of', len(P), '| foot edges on consecutive outline corners', ok5, 'of 2 | side edges on the outline', side, '(wanted 0)')
print('  outline', [[round(t, 2) for t in v] for v in r1['lines'][0]['verts']], 'nogo', len(r1['nogo'][0]), 'collision verts', len(r1['collision']['verts']), 'faces', len(r1['collision']['faces']), 'ef', len(r1['eflines']), 'pipes', len(r1['pipes']), 'vfx', len(r1['vfx']), 'bbox', [round(t, 2) for t in r['bbox']])
print('  deck width', 2 * HW, 'slope deg', round(math.degrees(math.atan2(RISE, 2 * HL)), 2), 'feet y', round(hh(-HL), 3), round(hh(HL), 3))
assert okn == len(P) and ok5 == 2 and side == 0

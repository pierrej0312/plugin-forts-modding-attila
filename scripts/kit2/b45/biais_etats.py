# -*- coding: utf-8 -*-
"""24 Dec 2026 (author: "Les 45deg"): damaged and destroyed states, falls and end pieces of the five 45 degree pieces, COMPOSED from the compiled kit straight wall
(biais_lib.py, plan in biais_cfg.py), as the two 90 degree corners were (coin_etats.py).
- joiners (two pans): arm A = the straight on the grid pan, arm B = the straight on the 45 degree pan placed from its free end (it runs 1.72 m past the bend); both cut on
  the mitre. The straight's end piece that falls at the bend goes into piece01 (static in the first fall, its own fall in the second). What neither arm covers at the bend
  (city side of a re-entrant bend, battered foot of a salient one) comes from the intact pilot: a WEDGE per arm (beyond the arm's end plane, on its side of the mitre),
  standing at the intact and damaged states. In the second fall the wedges, the two stumps at the bend and the fallen blocks of the bend's end pieces sink under the
  scree (no column is called at a bend: vanilla calls them at the two free ends only). Destroyed: the two mounds + the scree extended to the mitre.
- angled_joiner (one pan of 8.284 m): two windows of the straight, its x -10 .. -5.858 and 5.858 .. 10, joined on a seam in the middle. Nothing sinks, both ends are free.
The damaged / destroyed models keep the straight's dirt mask (their UV1 is the straight's); the wedges keep the pilot's. Not tested in game.
usage: python3 biais_etats.py <name> [<straight compiles dir>]     ->  /root/w/geo/kit2/b45/out/<name>/"""
import sys, os, glob, shutil, math, copy, struct, json
import numpy as np
sys.path.insert(0, '/root/w/geo/kit2/b45'); sys.path.insert(0, '/root/w')
import biais_lib as L, biais_cfg as CFG, meta_dust as MD
name = sys.argv[1]; SRC = sys.argv[2] if len(sys.argv) > 2 else '/root/w/geo/kit2/coins24/src/crusader_jerusalem_fort_straight'
S = os.path.basename(SRC.rstrip('/')) + '_'; key = 'crusader_jerusalem_fort_' + name; C = key + '_'; OUT = f'/root/w/geo/kit2/b45/out/{name}'; os.makedirs(OUT, exist_ok=True)
PILOT = os.environ.get('PILOT', f'/root/w/wm/working_models/{key}/compiles/{C}piece01_destruct01.rigid_model_v2')
G = CFG.setup(name); bend = G['kind'] != 'seam'; NROT = int(os.environ.get('NROT', '40'))          # turning blocks kept per arm in the second fall of a two-pan piece
Fa = L.plane2(G['K'], G['n']); Fb = L.plane2(G['K'], -G['n'])
A = L.Arm(G['A']['deg'], G['A']['t'], [Fa], 'A'); B = L.Arm(G['B']['deg'], G['B']['t'], [Fb], 'B'); ARMS = [(A, G['A']), (B, G['B'])]
def src(n): return f'{SRC}/{S}{n}'
def out(n): return f'{OUT}/{C}{n}'
def endpc(fe): return 'piece03' if fe > 0 else 'piece02'          # the straight's end piece at local x = fe * 10
depth = lambda P: A.l(P)[..., 2]
def addsegs(dst, s):
    n = max(len(dst), len(s)); last = list(dst[-1]) if dst else []
    while len(dst) < n: dst.append(list(last))
    for li in range(n): dst[li] += s[min(li, len(s) - 1)] if s else []
    return dst
def brk_of(r, li=0):
    lod = r.lods[min(li, len(r.lods) - 1)]; return next((m for m in lod.models if 'breaks' in L.tex(m)), lod.models[0])
rep = dict(name=name, kind=G['kind'])
# ---------------- wedges of the pilot at the bend
WEDGE = {}; WSEG = {}
if bend:
    pil = L.load(PILOT)
    for X, g in ARMS:
        pe = X.w((-g['fe'] * 10.0, 0.0, 0.0)); beyond = -g['fe'] * g['ux']          # the arm's end plane at the bend, and the direction past it
        endplane = L.plane2((pe[0], pe[2]), -beyond)
        W = []; SG = []
        for lod in pil.lods:
            Lm = []; Sg = []
            for m in lod.models:
                Aw = L.arrays(m); T = L.tris_of(m); Aw, T, sg = L.clipn(Aw, T, [endplane, X.planes[0]], True)
                if not T: continue
                n = copy.deepcopy(m); L.set_arrays(n, Aw, T); n.material.matrix_index = 0; Lm.append(n); Sg += [(p_, q_, False) for p_, q_ in sg]
            W.append(Lm); SG.append(Sg)
        WEDGE[X.name] = W; WSEG[X.name] = SG
        rep['wedge_' + X.name] = [sum(len(L.tris_of(m)) for m in l) for l in W]
    print('wedges (triangles per LOD)', {k: rep['wedge_' + k] for k in WEDGE})
QI = lambda nf: np.tile([0.0, 0.0, 0.0, 1.0], (nf, 1))
def rub_static(part_lists, li): return [L.H(m=m) for p in part_lists if li < len(p) for m in p[li] if L.is_rub(m)]
def rub_moving(moving): return [L.H(entry=e, off=Tb[-1]) for lst, Tb, Qb in moving if np.allclose(Qb, Qb[0:1], atol=1e-4) for e in lst if L.is_rub(e[0])]
def blend(hA, hB, rec=None):
    """rubble of the two arms brought to the same height on the cut; rec: the recipe of the static state the surfaces end on (else computed from them)"""
    rec = rec or L.blend_recipe(hA, hB, Fa); L.blend_apply(hA, 'A', rec, Fa); L.blend_apply(hB, 'B', rec, Fa); return rec
# ---------------- piece01, first fall (intact -> damaged): read
F1 = {}; FINAL = {}; caps = 0          # FINAL: the blocks of the first fall where they lie at its last frame
for X, g in ARMS:
    r1, a1, s_, m_, _, ss = L.anim_arm(src('piece01_destruct01_anim.rigid_model_v2'), src('piece01_destruct01_anim.anim'), X); caps += L.anim_arm.caps; FINAL[X.name] = L.anim_arm.final
    if bend:
        e, es = L.static_arm(L.load(src(endpc(-g['fe']) + '_destruct01.rigid_model_v2')), X, loose=False)
        for m in e[0]: m.material.matrix_index = 0
        s_ = s_ + e[0] + L.pick(WEDGE[X.name], 0); ss = ss + es[0] + WSEG[X.name][0]
    F1[X.name] = (s_, m_, ss)
# ---------------- piece01, damaged state
d02 = L.load(src('piece01_destruct02.rigid_model_v2')); PART = {'A': [], 'B': []}; SG = {'A': [], 'B': []}
for X, g in ARMS:
    p, s = L.static_arm(d02, X, drop_loose=True); PART[X.name].append(p); addsegs(SG[X.name], s); PART[X.name].append([FINAL[X.name]])          # fallen blocks: those of the fall, not the straight's cut again
    if bend:
        p2, s2 = L.static_arm(L.load(src(endpc(-g['fe']) + '_destruct01.rigid_model_v2')), X, loose=False); PART[X.name].append(p2); addsegs(SG[X.name], s2)
        PART[X.name].append(WEDGE[X.name]); addsegs(SG[X.name], WSEG[X.name])
REC2 = [blend(rub_static(PART['A'], li), rub_static(PART['B'], li)) for li in range(len(d02.lods))]
cl2 = [L.closing([SG['A'][li]], [SG['B'][li]], Fa, depth, brk_of(d02, li))[0] for li in range(len(d02.lods))]
rep['damaged'] = L.write_static(out('piece01_destruct02.rigid_model_v2'), d02, PART['A'] + PART['B'] + [cl2]); rep['damaged_closing'] = [sum(len(L.tris_of(m)) for m in l) for l in cl2]
rep['damaged_rubble_step'] = round(REC2[0]['step'], 2)
# ---------------- piece01, first fall: written (its rubble ends on the damaged state's)
blend([L.H(m=m) for m in F1['A'][0] if L.is_rub(m)] + rub_moving(F1['A'][1]), [L.H(m=m) for m in F1['B'][0] if L.is_rub(m)] + rub_moving(F1['B'][1]), REC2[0])
cl = L.closing([F1['A'][2]], [F1['B'][2]], Fa, depth, brk_of(r1))[0]
rep['fall1'] = L.write_anim(out('piece01_destruct01_anim.rigid_model_v2'), out('piece01_destruct01_anim.anim'), 'piece01_destruct01_anim', r1, a1, F1['A'][0] + F1['B'][0] + cl, F1['A'][1] + F1['B'][1])
rep['fall1_caps'] = caps; rep['fall1_closing'] = sum(len(L.tris_of(m)) for m in cl); rep['fallen_blocks'] = {k: len(v) for k, v in FINAL.items()}
# ---------------- piece01, destroyed state: the two mounds (+ the scree extended to the mitre)
d03 = L.load(src('piece01_destruct03.rigid_model_v2')); PART = {'A': [], 'B': []}; EXT = {}
rub = max((m for m in d03.lods[0].models if L.is_rub(m)), key=lambda m: len(L.tris_of(m)))
for X, g in ARMS:
    p, _ = L.static_arm(d03, X); PART[X.name].append(p)
    if bend:
        sgn = -g['fe']; e = L.scree_extension(rub, X, 8.0 if sgn > 0 else -10.0, sgn)          # the scree platforms of the straight run from x -10 to 8 (tech)
        EXT[X.name] = e
        if e is not None: PART[X.name].append([[e]])
REC3 = [blend(rub_static(PART['A'], li), rub_static(PART['B'], li)) for li in range(len(d03.lods))]
rep['destroyed'] = L.write_static(out('piece01_destruct03.rigid_model_v2'), d03, PART['A'] + PART['B']); rep['extension'] = {k: (len(L.tris_of(v)) if v is not None else 0) for k, v in EXT.items()}
rep['destroyed_rubble_step'] = round(REC3[0]['step'], 2)
# ---------------- piece01, second fall (damaged -> destroyed)
F2 = {}; caps = 0; sinkm = []; sg = []
for X, g in ARMS:
    r2, a2, s_, m_, sl, ss = L.anim_arm(src('piece01_destruct02_anim.rigid_model_v2'), src('piece01_destruct02_anim.anim'), X); caps += L.anim_arm.caps
    nf = len(m_[0][1]) if m_ else len(L.af.resolve_all(a2).translations)
    u = np.clip((np.arange(nf) - 0.45 * nf) / (0.40 * nf), 0.0, 1.0); u = u * u * (3 - 2 * u); SK = np.stack([np.zeros(nf), -21.0 * u, np.zeros(nf)], 1)
    ex = []
    if bend:
        keep, sink = L.split_zone(s_, lambda c, X=X, g=g: X.l(c)[0] * (-g['fe']) > 5.0); s_ = keep; sinkm += sink + L.pick(WEDGE[X.name], 0)          # the stump at the bend and the wedge
        pc = endpc(-g['fe']); _, _, _, me, _, _ = L.anim_arm(src(pc + '_destruct01_anim.rigid_model_v2'), src(pc + '_destruct01_anim.anim'), X, keep_static=False); caps += L.anim_arm.caps
        m_ += [(l_, Tb + SK, Qb) for l_, Tb, Qb in me]          # the fallen blocks of the bend's end piece rest on that stump: they go down with it
        if EXT.get(X.name) is not None: ex = [(L.as_group([EXT[X.name]]), sl[0] if sl else np.zeros((nf, 3)), QI(nf))]          # the extension (already at its final height) rises with the arm's mound
        nb0 = len(m_); m_ = L.merge_moving(m_, NROT); rep.setdefault('fall2_bones_merged', {})[X.name] = (nb0, len(m_))
    F2[X.name] = (s_, m_, ex); sg.append(ss)
blend(rub_moving(F2['A'][1]), rub_moving(F2['B'][1]), REC3[0])          # the mounds that rise end on the destroyed state's
blend([L.H(m=m) for m in F2['A'][0] if L.is_rub(m)], [L.H(m=m) for m in F2['B'][0] if L.is_rub(m)], REC2[0])          # rubble of the damaged state still lying there
cl = L.closing([sg[0]], [sg[1]], Fa, depth, brk_of(r2))[0]; st = F2['A'][0] + F2['B'][0]; mv = F2['A'][1] + F2['A'][2] + F2['B'][1] + F2['B'][2]
if bend:
    if sinkm + cl: mv.append((L.as_group(sinkm + cl), SK, QI(nf)))
else: st += cl
rep['fall2'] = L.write_anim(out('piece01_destruct02_anim.rigid_model_v2'), out('piece01_destruct02_anim.anim'), 'piece01_destruct02_anim', r2, a2, st, mv); rep['fall2_caps'] = caps; rep['fall2_sink_meshes'] = len(sinkm)
# ---------------- the end pieces at the two free ends: the straight's, moved
for X, g in ARMS:
    pc = endpc(g['fe']); Xf = L.Arm(X.deg, (X.t[0], X.t[2]), [], X.name)
    r = L.load(src(pc + '_destruct02.rigid_model_v2')); p, _ = L.static_arm(r, Xf, clipit=False); L.write_static(out(pc + '_destruct02.rigid_model_v2'), r, [p])
    r_, a_, s_, m_, _, _ = L.anim_arm(src(pc + '_destruct01_anim.rigid_model_v2'), src(pc + '_destruct01_anim.anim'), Xf)
    rep[pc + '_fall'] = L.write_anim(out(pc + '_destruct01_anim.rigid_model_v2'), out(pc + '_destruct01_anim.anim'), pc + '_destruct01_anim', r_, a_, s_, m_)
# ---------------- metas: dust volumes and sounds moved to the arms
def meta_arms(b, arms):
    """every entry once per arm: centre of a dust volume / position of a sound moved by the arm (the box of a dust volume stays aligned on the axes: sizes kept,
    x and z swapped on a quarter turn). A seam piece (two windows of one wall) keeps one copy, centred on the piece."""
    if len(b) <= 8: return b
    ver, E = MD.parse(b); ends = [e['start'] for e in E[1:]] + [len(b)]; body = b''; n = 0
    for X, g, only in arms:
        for e, en in zip(E, ends):
            raw = bytearray(b[e['start']:en]); off = e['fl_off'] - e['start']
            if e['kind'] == 'VOLUMETRIC_EFFECT':
                fl = e['fl'][:]; c = X.w(fl[7:10]) if only is None else np.array([only[0], fl[8], only[1]]); fl[7:10] = [float(v) for v in c]
                if abs(X.deg) == 90: fl[10], fl[12] = fl[12], fl[10]
                struct.pack_into('<20f', raw, off, *fl)
            elif e['kind'] == 'SOUND_BUILDING':
                fl = e['fl'][:]; p = X.w(fl[0:3])
                if X.planes and X.planes[0](p[None, :])[0] > 0: continue          # a sound on the other side of the cut: the other arm has its own
                fl[0:3] = [float(v) for v in p]; struct.pack_into('<4f', raw, off, *fl)
            elif e['kind'] == 'EFFECT':
                fl = e['fl'][:]; fl[0:3] = [float(v) for v in X.w(fl[0:3])]; struct.pack_into('<3f', raw, off, *fl[:3])
            body += bytes(raw); n += 1
    o = struct.pack('<II', ver, n) + body; assert len(MD.parse(o)[1]) == n; return o
nm = 0
for f in sorted(glob.glob(f'{SRC}/{S}*.meta')):
    b = open(f, 'rb').read(); bn = os.path.basename(f)[len(S):]; pc = bn[:7]
    if pc == 'piece01': arms = [(A, G['A'], None), (B, G['B'], None)] if bend else [(A, G['A'], tuple(G['K']))]
    else:
        own = [(L.Arm(X.deg, (X.t[0], X.t[2]), [], X.name), g, None) for X, g in ARMS if endpc(g['fe']) == pc]
        if not own: continue
        arms = own
    if not bend and pc == 'piece01':          # one dust volume on the piece, the sounds of each window
        ver, E = MD.parse(b) if len(b) > 8 else (2, [])
        vol = meta_arms(b, arms) if E else b
        if E:
            # keep the volumes of the single copy, then add the sounds of window B (window A's sounds are already there, cut by its plane)
            _, E1 = MD.parse(vol); ends1 = [e['start'] for e in E1[1:]] + [len(vol)]; body = b''.join(vol[e['start']:en] for e, en in zip(E1, ends1)); n1 = len(E1)
            sb = meta_arms(b, [(B, G['B'], None)]); _, E2 = MD.parse(sb); ends2 = [e['start'] for e in E2[1:]] + [len(sb)]
            for e, en in zip(E2, ends2):
                if e['kind'] == 'SOUND_BUILDING': body += sb[e['start']:en]; n1 += 1
            vol = struct.pack('<II', ver, n1) + body; MD.parse(vol)
        open(out(bn), 'wb').write(vol)
    else: open(out(bn), 'wb').write(meta_arms(b, arms))
    nm += 1
rep['metas'] = nm; rep['files'] = len(os.listdir(OUT))
json.dump(rep, open(f'{OUT}/../rapport_{name}.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
print('ETATS', json.dumps(rep, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)))

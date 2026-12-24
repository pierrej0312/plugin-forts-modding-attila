# -*- coding: utf-8 -*-
"""24 Dec 2026 (author: stepped bastions with TWO states, as vanilla). Damaged state of a stepped bastion and its fall, with the wall chain (destr2 / kit_destruction, levels = 2).
Vanilla (eastern_fort_straight_stepped_up_10m_square_bastion_a, read): the damaged terrace loses a notch at its front edge, game x -1.16 .. 5.97, z -5 .. -2.8; the two
end pieces lose their parapet and their platform. Ours is a solid block: the bite is open to the sky (author's yes, 24 Dec), front parapet and top of the front face gone.
The bite used for the cut is the vanilla notch pulled 1.0 m inside on its three inner sides: the cut surface is a 0.7 m grid moved by 0.28 m, so the floor under the
platforms of the damaged state (vanilla polygons, unchanged) stays whole.
usage: KIT=marche_up|marche_down python marche_destr.py [piece01] [bouts]     ->  /root/w/geo/kit2/destr2/<key>/"""
import sys, os, json, math, copy, shutil
ARGS = sys.argv[1:] or ['piece01', 'bouts']; sys.argv = sys.argv[:1]; sys.path.insert(0, '/root/w/geo/kit2')
import destr2 as D2
KD = D2.KD; CF = D2.CF; import bpy
key = CF.KEY; S = CF.CFG['marche']; T = f"{CF.W}/jeu_test_{key.replace('jerusalem_fort_', '')}/{key}/{key}_"
B = copy.deepcopy(KD.BUILD['jerusalem_fort_straight'])
for k in ('mound', 'heap', 'walk_rubble', 'crust', 'heap_blocks', 'mound_blocks', 'settle1'): B.pop(k, None)
B.update(src=T + 'piece01_destruct01.rigid_model_v2', half=10.0, levels=2, regions=[], seed=131 if S > 0 else 132, zmin_cut=-10.6)
KD.BUILD[key] = B; D2.NEW[key] = B['src']
NOTCH = [(-1.16, -5.05), (0.34, -2.82), (3.31, -2.76), (5.97, -4.99), (5.97, -10.9), (-1.16, -10.9)]          # vanilla notch (stepped_up), closed in front of the bastion
MARGE, PROF, LARG = 0.6, 6.2, 2.0
def _dseg(p, a, b):
    ux, uz = b[0] - a[0], b[1] - a[1]; L = ux * ux + uz * uz; t = max(0.0, min(1.0, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uz) / L)); return math.hypot(p[0] - a[0] - t * ux, p[1] - a[1] - t * uz)
def _inside(p, q):
    c = False
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def height(B_, bouts=False):
    """bouts=True: the cut of the two end pieces only (their footprint: z -0.2 .. 3.05 on the last 2 m). In the run of piece01 these zones are left alone:
    the cut surface is a 0.7 m grid, and a zone border next to the flank parapet of the bastion cut that parapet (first run, 24 Dec)."""
    n1 = KD.noise2(B_['seed'], 1.6); n2 = KD.noise2(B_['seed'] + 7, 0.6)
    def h(x, z):
        xs = S * x
        if bouts:
            if -0.2 <= z <= 3.05 and xs <= -8.0: return 15.0 + 0.03 + 0.9 * max(0.0, -xs - 9.0) + 0.05 * abs(n2(x, z))          # low end piece: parapet gone, a stump rises to the neighbour
            if -0.2 <= z <= 3.05 and xs >= 8.0: return 25.0 + 0.03 + 0.9 * max(0.0, xs - 9.0) + 0.05 * abs(n2(x, z))            # high end piece
            return 90.0
        p = (xs, z)
        if not _inside(p, NOTCH): return 90.0
        d = min(_dseg(p, NOTCH[i], NOTCH[(i + 1) % 6]) for i in (5, 0, 1, 2, 3)) - MARGE                                   # distance inside the three inner sides
        if d <= 0.0: return 90.0
        t = min(1.0, d / 0.9); s = t * t * (3 - 2 * t); db = max(0.0, (-2.8 - MARGE) - z)
        # the floor of the bite is a chute that drops towards the front face (58 degrees): on a flat floor the blocks of the first run stayed perched on the lip
        return 25.0 - 0.35 - min(7.5, 0.5 + 1.6 * db) * s + 0.4 * s * n1(x, z) + 0.2 * n2(x, z)
    return h
KD.height_damaged = height
rep = {}
if 'piece01' in ARGS:
    D2.prepare(key); D2.CLOSE[0] = True; KD.PHYS['pousse'] = (1.6, 3.0); rep['piece01'] = KD.run(key)
if 'bouts' in ARGS:
    O = f'{D2.OUT}/{key}'; os.makedirs(O, exist_ok=True)
    for pc in ('piece02', 'piece03'):
        bpy.ops.wm.read_factory_settings(use_empty=True); KD.DMG_MAT = bpy.data.materials.new('cassure'); D2.prepare(key); D2.CLOSE[0] = True
        vroot, dmg_tm, rub_tm = KD.load_vanilla_props(); troot, objs = KD.import_intact(T + pc + '_destruct01.rigid_model_v2')
        cd = KD.cutter('coupe', 10.0, height(B, bouts=True), zmin=-10.6); parts = []; deb = []
        for o in objs:
            r = KD.boolean(o, cd, 'DIFFERENCE'); d = KD.split_damage(r)
            if len(r.data.polygons): parts.append((r, o))
            if d: parts.append((d, dmg_tm))
            e = KD.boolean(o, cd, 'INTERSECT')
            if len(e.data.polygons): deb.append((e, o))
        st = KD.export_static(f'{O}/{key}_{pc}_destruct02.rigid_model_v2', parts, troot, f'{pc}_destruct02'); rep[pc] = str(st)
        ch = KD.chunks_of(deb, 10.0, size=3.0) if deb else []
        if ch:
            nb, _, _ = KD.export_anim_model(f'{O}/{key}_{pc}_destruct01_anim.rigid_model_v2', f'{O}/{key}_{pc}_destruct01_anim.anim', ch, troot, dmg_tm, parts, B['seed'] + (7 if pc == 'piece02' else 9), sink=True)
            for m in ('destruct01.meta', 'destruct01_anim.meta'):
                if os.path.exists(f'{KD.V}{pc}_{m}'): shutil.copy(f'{KD.V}{pc}_{m}', f'{O}/{key}_{pc}_{m}')
            rep[pc + '_clip_blocks'] = nb
print('MARCHE_DESTR', key, json.dumps(rep, default=str)[:1500]); sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""26 Dec 2026. Damaged state of the solid square bastion of the kit (KIT=plein) and its fall, two states as vanilla, with the wall chain (destr2, levels = 2).
From marche_destr.py. usage: KIT=plein python plein_destr.py [piece01] [bouts]   ->  destr2/<key>/"""
import sys, os, json, math, copy, shutil
ARGS = sys.argv[1:] or ['piece01', 'bouts']; sys.argv = sys.argv[:1]; sys.path.insert(0, '/root/w/geo/kit2')
import destr2 as D2
KD = D2.KD; CF = D2.CF; import bpy
key = CF.KEY; S = CF.CFG['marche']; T = f"{CF.W}/jeu_test_{key.replace('jerusalem_fort_', '')}/{key}/{key}_"
B = copy.deepcopy(KD.BUILD['jerusalem_fort_straight'])
for k in ('mound', 'heap', 'walk_rubble', 'crust', 'heap_blocks', 'mound_blocks', 'settle1'): B.pop(k, None)
B.update(src=T + 'piece01_destruct01.rigid_model_v2', half=10.0, levels=2, chunk1=4.5, regions=[], seed=141, zmin_cut=-10.6)
KD.BUILD[key] = B; D2.NEW[key] = B['src']
# vanilla damaged platforms (egyptian_fort_straight_with_solid_squared_bastion, state 2): walkway P0 kept flat, then two tilted triangles going down to the front
P0 = [(5.0, 2.25), (-5.0, 2.0), (-8.0, 3.0), (-10.0, 9.0), (10.0, 9.0), (7.99, 3.0)]
TA = [(5.0, 15.0, 2.25), (1.98, 14.01, -3.63), (-3.42, 13.79, -4.43)]; TB = [(-3.42, 13.79, -4.43), (-5.0, 15.0, 2.0), (5.0, 15.0, 2.25)]
def _plane(T):
    (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = T; ux, uy, uz = x2 - x1, y2 - y1, z2 - z1; vx, vy, vz = x3 - x1, y3 - y1, z3 - z1
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; return lambda x, z: y1 - (nx * (x - x1) + nz * (z - z1)) / ny
PA, PB = _plane(TA), _plane(TB); QA = [(p[0], p[2]) for p in TA]; QB = [(p[0], p[2]) for p in TB]
def _dpoly(p, q):
    if _inside(p, q): return 0.0
    return min(_dseg(p, q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
def _near(p, q):
    best = None
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]; ux, uz = b[0] - a[0], b[1] - a[1]; L = ux * ux + uz * uz; t = max(0.0, min(1.0, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uz) / L)); c = (a[0] + t * ux, a[1] + t * uz); d = math.hypot(p[0] - c[0], p[1] - c[1])
        if best is None or d < best[0]: best = (d, c)
    return best
def _dseg(p, a, b):
    ux, uz = b[0] - a[0], b[1] - a[1]; L = ux * ux + uz * uz; t = max(0.0, min(1.0, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uz) / L)); return math.hypot(p[0] - a[0] - t * ux, p[1] - a[1] - t * uz)
def _inside(p, q):
    c = False
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def height(B_, bouts=False):
    """piece01: the floor follows the vanilla platforms of the damaged state (flat walkway, then the two tilted triangles); around them the bastion is broken down
    towards its front and flanks (1.6 m per metre beyond 0.5 m, never under 9 m). bouts=True: the two end pieces lose their parapet."""
    n1 = KD.noise2(B_['seed'], 1.6); n2 = KD.noise2(B_['seed'] + 7, 0.6)
    def h(x, z):
        if bouts:
            if -0.2 <= z <= 3.05 and abs(x) >= 8.0: return 15.0 + 0.03 + 0.9 * max(0.0, abs(x) - 9.0) + 0.05 * abs(n2(x, z))
            return 90.0
        p = (x, z)
        if abs(x) > 8.05 or z > 3.4: return 90.0
        if _inside(p, P0): return 90.0
        if _inside(p, QA): return PA(x, z)
        if _inside(p, QB): return PB(x, z)
        d0 = _dpoly(p, P0); da, ca = _near(p, QA); db, cb = _near(p, QB)
        if d0 <= min(da, db): d, hb = d0, 15.0
        elif da <= db: d, hb = da, PA(*ca)
        else: d, hb = db, PB(*cb)
        e = max(0.0, d - 0.5); t = min(1.0, e / 1.2); s = t * t * (3 - 2 * t)
        drop = 1.6 * e if e <= 3.4 else 5.44 + 0.3 * (e - 3.4)          # 26 Dec: a flat floor at 9.0 m gave two black facets at the front corners (clay view): no plateau
        return hb + 0.03 - drop + s * (0.45 * n1(x, z) + 0.2 * n2(x, z))
    return h
KD.height_damaged = height
rep = {}
if 'piece01' in ARGS:          # 26 Dec: with a push of (1.6, 3.0) slabs stayed on the ramp, above the platforms
    D2.prepare(key); D2.CLOSE[0] = True; KD.PHYS['pousse'] = (5.0, 8.0); KD.PHYS['friction'] = 0.4; KD.PHYS['blocs_max'] = 14; rep['piece01'] = KD.run(key)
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
print('PLEIN_DESTR', key, json.dumps(rep, default=str)[:1500]); sys.stdout.flush(); os._exit(0)

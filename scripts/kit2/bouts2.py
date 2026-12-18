# -*- coding: utf-8 -*-
"""Bouts casses (piece02 / piece03 destruct02) recalcules avec LA MEME surface de cassure que piece01 (destr2.py) :
le moignon du bout prolonge la breche sans rupture, meme texture de cassure a la meme echelle, et remonte vers le mur voisin.
usage : python bouts2.py <cle> [...]   (murs reconstruits seulement : il faut leurs bouts intacts reconstruits)"""
import sys, os, json
sys.path.insert(0, '/root/w/geo/kit2'); keys = sys.argv[1:]; sys.argv = sys.argv[:1]
import destr2 as D2
KD = D2.KD
import bpy
rep = {}
for key in keys:
    B = D2.prepare(key); src = D2.NEW[key].replace('piece01', '%s'); O = f'{D2.OUT}/{key}'; os.makedirs(O, exist_ok=True)
    for pc in ('piece02', 'piece03'):
        bpy.ops.wm.read_factory_settings(use_empty=True); KD.DMG_MAT = bpy.data.materials.new('cassure'); D2.prepare(key)
        vroot, dmg_tm, rub_tm = KD.load_vanilla_props(); troot, objs = KD.import_intact(src % pc)
        cd = KD.cutter('coupe', B['half'], KD.height_damaged(B), zmin=B.get('zmin_cut', -9.0)); parts = []
        deb = []
        for o in objs:
            r = KD.boolean(o, cd, 'DIFFERENCE'); d = KD.split_damage(r)
            if len(r.data.polygons): parts.append((r, o))
            if d: parts.append((d, dmg_tm))
            e = KD.boolean(o, cd, 'INTERSECT')
            if len(e.data.polygons): deb.append((e, o))
        st = KD.export_static(f'{O}/{key}_{pc}_destruct02.rigid_model_v2', parts, troot, f'{pc}_destruct02')
        rep[f'{key}_{pc}'] = str(st); print(key, pc, st)
        # 5 Dec (animation review v9): the joints had no collapse clip (vanilla has one per joint, 7 meshes, about 500 triangles). The part removed by the
        # cut falls in blocks and sinks under the ground, the part that stays is the static bone; metas copied from the vanilla joint.
        import shutil
        ch = KD.chunks_of(deb, B['half'], size=3.0) if deb else []
        if ch:
            nb, _, _ = KD.export_anim_model(f'{O}/{key}_{pc}_destruct01_anim.rigid_model_v2', f'{O}/{key}_{pc}_destruct01_anim.anim', ch, troot, dmg_tm, parts, B['seed'] + (7 if pc == 'piece02' else 9), sink=True)
            for m in ('destruct01.meta', 'destruct01_anim.meta'):
                if os.path.exists(f'{KD.V}{pc}_{m}'): shutil.copy(f'{KD.V}{pc}_{m}', f'{O}/{key}_{pc}_{m}')
            rep[f'{key}_{pc}_clip_blocks'] = nb
json.dump(rep, open(f'{D2.OUT}/rapport_bouts.json', 'w'), indent=1)
sys.stdout.flush(); os._exit(0)

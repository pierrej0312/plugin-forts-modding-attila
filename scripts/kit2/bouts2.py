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
    B = D2.prepare(key); src = D2.NEW[key].replace('piece01', '%s'); O = f'{D2.OUT}/{key}'
    for pc in ('piece02', 'piece03'):
        bpy.ops.wm.read_factory_settings(use_empty=True); KD.DMG_MAT = bpy.data.materials.new('cassure'); D2.prepare(key)
        vroot, dmg_tm, rub_tm = KD.load_vanilla_props(); troot, objs = KD.import_intact(src % pc)
        cd = KD.cutter('coupe', B['half'], KD.height_damaged(B), zmin=B.get('zmin_cut', -9.0)); parts = []
        for o in objs:
            r = KD.boolean(o, cd, 'DIFFERENCE'); d = KD.split_damage(r)
            if len(r.data.polygons): parts.append((r, o))
            if d: parts.append((d, dmg_tm))
        st = KD.export_static(f'{O}/{key}_{pc}_destruct02.rigid_model_v2', parts, troot, f'{pc}_destruct02')
        rep[f'{key}_{pc}'] = str(st); print(key, pc, st)
json.dump(rep, open(f'{D2.OUT}/rapport_bouts.json', 'w'), indent=1)
sys.stdout.flush(); os._exit(0)

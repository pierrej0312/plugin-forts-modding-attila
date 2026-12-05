# -*- coding: utf-8 -*-
"""Export de test d'une tour ou d'une porte reconstruite (KIT=...) : pieces intactes -> jeu_test_<kit>/<cle>/, LOD 0 seul (les LOD viennent de lods_rmv2.py).
Reglages Total War repris de l'ancienne tour exportee. Calque des chaines d'angle (05/12) : exporte avec les reglages d'un calque a alpha qui fonctionne dans le pack de l'auteur
(crusader_jerusalem_christian_hezekiah_house01, piece04 : atlas d'angle ; materiau ship_ambientmap, alpha_mode TRANSPARENT, shader default_dry),
textures remplacees par jerusalem_citadel_calques_*.dds. Non teste en jeu.
Aucun etat de destruction (doc 21, 7.2)."""
import sys, os, json
sys.path.insert(0, '/root/w'); sys.argv = sys.argv[:1]
import kit_destruction as KD
sys.path.insert(0, '/root/w/geo/kit2'); import kit2_cfg as CF
import bpy, bmesh
KEY = CF.KEY; O = f"{CF.W}/jeu_test_{KEY.replace('jerusalem_fort_', '')}/{KEY}"; os.makedirs(O, exist_ok=True)
OLD = '/root/w/out/jerusalem_wall_tower/jerusalem_wall_tower_piece01_destruct01.rigid_model_v2'; rep = {}
bpy.ops.wm.open_mainfile(filepath=CF.SALE); pcs = sorted(c.name for c in bpy.data.collections if c.name.startswith('piece'))
for pc in pcs:
    bpy.ops.wm.open_mainfile(filepath=CF.SALE)
    troot, tobjs = KD.import_intact(OLD)
    tstone = next(o for o in tobjs if any('stonewall' in t.path for t in o.rmv2.textures)); twalk = next((o for o in tobjs if any('walkway' in t.path for t in o.rmv2.textures)), tstone)
    parts = []; saute = []
    _, tcal = KD.import_intact('/root/w/ref/hezekiah_house01_piece04_calque_alpha.rigid_model_v2'); tcal = tcal[0]
    for t in tcal.rmv2.textures:
        if t.path: t.path = t.path.replace('crusader_christian_atlas_corner', 'jerusalem_citadel_calques')
    _, tv = KD.import_intact(OLD); tvan = next(o for o in tv if any('stonewall' in t.path for t in o.rmv2.textures))       # vantaux : reglages de la pierre, textures de l'atlas des vantaux
    for t in tvan.rmv2.textures:
        if t.path: t.path = t.path.replace('eastern_fort_stonewall_atlas', 'jerusalem_citadel_vantaux_atlas')
    _, tb = KD.import_intact(OLD); tbois = next((o for o in tb if any('walkway' in t.path for t in o.rmv2.textures)), None)      # wood: walkway settings, path of its own (see export_s.py)
    if tbois:
        for t in tbois.rmv2.textures:
            if t.path: t.path = t.path.replace('fort_eastern_walkway', 'fort_eastern_walkway_BOIS')
    print('CALQUE', tcal.rmv2.material_id, tcal.rmv2.alpha_mode, [t.path for t in tcal.rmv2.textures if t.path])
    for o in bpy.data.collections[pc].objects:
        if o.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
        for m in list(o.modifiers): o.modifiers.remove(m)
        parts.append((o, tcal if 'chaine' in o.name else tvan if 'vantaux' in o.name else tstone if 'pierre' in o.name else (tbois or twalk) if 'bois' in o.name else twalk))
    if not parts: continue
    path = f'{O}/{KEY}_{pc}_destruct01.rigid_model_v2'
    st = KD.export_static(path, parts, troot, f'{pc}_destruct01', lods=False)
    rep[pc] = dict(fichier=os.path.basename(path), octets=os.path.getsize(path), objets=[o.name for o, _ in parts], non_exportes=saute, stats=str(st)[:200]); print('EXPORT', pc, rep[pc])
json.dump(rep, open(f'{O}/rapport_export_tour.json', 'w'), indent=1, ensure_ascii=False)
sys.stdout.flush(); os._exit(0)

# -*- coding: utf-8 -*-
"""Test de chaine : mur droit reconstruit -> fichiers du jeu dans un dossier de TEST (rien n'est installe).
1. export des 3 pieces intactes (5 LOD) avec les reglages Total War repris de l'ancien modele (memes chemins de textures) ;
2. etats endommage / detruit + 2 animations de piece01 recalcules par kit_destruction.py a partir du NOUVEAU modele intact."""
import sys, os, json
sys.path.insert(0, '/root/w'); sys.argv = sys.argv[:1]
import kit_destruction as KD
sys.path.insert(0, '/root/w/geo/kit2'); import kit2_cfg as CF
import bpy, bmesh
KEY = CF.KEY; T = CF.TEST; O = f'{T}/{KEY}'; os.makedirs(O, exist_ok=True)
OLD = f"/root/w/out/{CF.CFG['old']}/{CF.CFG['old']}_%s_destruct01.rigid_model_v2"
rep = {}
for pc in ('piece01', 'piece02', 'piece03'):
    bpy.ops.wm.open_mainfile(filepath=CF.SALE)
    troot, tobjs = KD.import_intact(OLD % pc)
    tstone = next(o for o in tobjs if any('stonewall' in t.path for t in o.rmv2.textures)); twalk = next(o for o in tobjs if any('walkway' in t.path for t in o.rmv2.textures))
    tbois = next((o for o in tobjs if o not in (tstone, twalk)), None)
    if tbois is None:      # the old wall has no wood mesh: wood takes the walkway settings on a second copy
        _, tb2 = KD.import_intact(OLD % pc); tbois = next(o for o in tb2 if any('walkway' in t.path for t in o.rmv2.textures))
    if tbois:          # 5 Dec: wood keeps a path of its own (still containing 'walkway' so every test of the chain behaves as before); retarget_textures.py maps it to the wood atlas
        for t in tbois.rmv2.textures:
            if t.path and 'walkway_BOIS' not in t.path: t.path = t.path.replace('fort_eastern_walkway', 'fort_eastern_walkway_BOIS')
    if tbois: print('modele de reglages bois :', [t.path for t in tbois.rmv2.textures if t.path][:2])
    parts = []
    for o in bpy.data.collections[pc].objects:
        if 'chaine' in o.name: continue          # calque de chaines : reglages de transparence du jeu non definis, hors du test
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
        for m in list(o.modifiers): o.modifiers.remove(m)
        parts.append((o, tstone if 'pierre' in o.name else tbois if ('bois' in o.name or 'vantaux_portes' in o.name) else twalk))
    path = f'{O}/{KEY}_{pc}_destruct01.rigid_model_v2'
    st = KD.export_static(path, parts, troot, f'{pc}_destruct01')
    rep[pc] = dict(fichier=os.path.basename(path), octets=os.path.getsize(path), stats=str(st)[:300])
    print(pc, rep[pc])
if KEY in KD.BUILD:          # citadel walls: no first-pass destruction here, colonnes2.py does all of it
    KD.OUT = T; KD.BUILD[KEY]['src'] = f'{O}/{KEY}_piece01_destruct01.rigid_model_v2'
    rep['destruction'] = KD.run(KEY)
json.dump(rep, open(f'{T}/rapport_export_test.json', 'w'), indent=1, ensure_ascii=False)
sys.stdout.flush(); os._exit(0)

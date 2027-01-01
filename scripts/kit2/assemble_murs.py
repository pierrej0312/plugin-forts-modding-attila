# -*- coding: utf-8 -*-
"""Lot FINAL d'un mur, dans un seul dossier (05/12). Avant, les fichiers etaient eparpilles et deux modeles "detruit" existaient :
- colonnes/<cle>/      : sortie de colonnes2.py = piece01 complet (endommage, detruit = butte seule, deux chutes) : C'EST LE BON ;
- destr2/<cle>/        : sortie de destr2.py seul (detruit avec moignons, qui chevauche les colonnes) : intermediaire, ne se livre pas,
                         sauf les bouts casses piece02 / piece03 _destruct02 (bouts2.py) ;
- jeu_test*/<cle>/     : modeles intacts et fichier tech de test du mur (paliers, portes).
Le fichier tech livre = celui de jeu_test, avec les deux appels de colonnes pointes vers NOS colonnes.
usage : python assemble_murs.py <cle> [...]  ->  /root/w/geo/kit2/livraison_murs/<cle>/ et .../colonnes/"""
import sys, os, shutil, glob, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, '/root/w/geo/kit2'); import cs2rw
W = '/root/w/geo/kit2'; OUT = f'{W}/livraison_murs'; rep = {}
for key in sys.argv[1:]:
    import kit2_cfg as _CF; kit = next(k for k, v in _CF.ALL.items() if v['key'] == key); O = f'{OUT}/{key}'; shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
    it = f'{W}/jeu_test/{key}' if kit == 'straight' else f'{W}/jeu_test_{kit}/{key}'
    n = dict(intact=0, mur=0, bouts=0)
    for f in glob.glob(f'{it}/*_destruct01.rigid_model_v2') + glob.glob(f'{it}/*_destruct01.meta'): shutil.copy(f, O); n['intact'] += 1
    for f in glob.glob(f'{W}/colonnes/{key}/*'):
        b = os.path.basename(f)
        if 'piece01_destruct01.rigid' in b or b.endswith('_tech.cs2.parsed'): continue
        shutil.copy(f, O); n['mur'] += 1
    for pc in ('piece02', 'piece03'):
        f = f'{W}/destr2/{key}/{key}_{pc}_destruct02.rigid_model_v2'; shutil.copy(f, O); n['bouts'] += 1
        for g in glob.glob(f'{W}/destr2/{key}/{key}_{pc}_destruct01_anim.*') + glob.glob(f'{W}/destr2/{key}/{key}_{pc}_destruct01.meta'): shutil.copy(g, O); n['bouts'] += 1      # joint clips (review v9)
    tp = f'{it}/{key}_tech.cs2.parsed'
    if not os.path.exists(tp): tp = f'/root/w/kit_final/{key}/{key}_tech.cs2.parsed'
    fam, suf = _CF.fam_suf(key); ch = []
    d = cs2rw.read(open(tp, 'rb').read()) if os.path.exists(tp) else {'pieces': []}
    for pc in d['pieces']:
        for ds in pc['destructs']:
            for fr in ds.get('file_refs', []):
                if 'bridgingcolumn' not in fr['file']: continue
                side = 'right' if fr['file'].endswith('right') else 'left'; new = f'{fam}_bridgingcolumn{suf}_{side}'
                ch.append((fr['file'], new)); fr['key'] = fr['key'].replace(fr['file'], new); fr['file'] = new
    if d['pieces']: open(f'{O}/{key}_tech.cs2.parsed', 'wb').write(cs2rw.write(d))
    for side in ('left', 'right'):
        c = f'{fam}_bridgingcolumn{suf}_{side}'; shutil.rmtree(f'{OUT}/colonnes/{c}', ignore_errors=True); shutil.copytree(f'{W}/colonnes/{c}', f'{OUT}/colonnes/{c}')
    rep[key] = dict(fichiers=n, tech=os.path.relpath(tp, W), colonnes_appelees=sorted(set(c[1] for c in ch)), total=len(os.listdir(O))); print(key, rep[key])
json.dump(rep, open(f'{OUT}/rapport_assemblage.json', 'w'), indent=1)

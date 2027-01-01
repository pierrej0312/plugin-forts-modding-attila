# -*- coding: utf-8 -*-
"""Tours de guet et batiments de porte INDESTRUCTIBLES (demande des devs du 01/12/2026) :
« We are removing the destruction animation from gates and watch towers. It'll still exist for walls. »
Cadrage valide par l'utilisateur : kit + citadelle ; vantaux (piece02) toujours cassables au belier ; UN SEUL etat intact.

Post-traitement rejouable sur final/ (a relancer apres chaque finalize.py, AVANT ou APRES citadelle_portes.py,
l'ordre est sans effet : il ne touche jamais piece02 de p1/p2) :
- pieces de maconnerie des cles visees : seul l'etat destruct01 (index 0) est garde dans le tech ;
- les fichiers destruct02 / destruct03 (+ _anim, metas) de ces pieces sont retires (deplaces dans _indestructibles_retires/) ;
- piece02 des portes (vantaux) : conservee telle quelle, avec ses deux etats, ses anims et ses DockingLines belier ;
- les emetteurs de fleches (eflines) de l'etat intact sont conserves : la tour tire pour le camp qui la tient
  (zones de capture a poser cote TEd).
Le bastion et le minaret ne sont PAS vises (pas des tours de guet) : ils restent destructibles comme les murs."""
import os, sys, glob, json, shutil
sys.path.insert(0, '/root/w')
import cs2rw

FIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final')
PRE = 'jerusalem_citadel_fort_'
KEYS_FULL = ['t1', 't2', 't3', 't4', 't4_minaret', 't6']   # un seul etat pour toutes les pieces
KEYS_GATE = ['p1', 'p2']                                   # idem, sauf piece02 (vantaux)
RET = os.path.join(FIN, '_indestructibles_retires')

def traiter(fin, pre, keys_full, keys_gate, ret):
    os.makedirs(ret, exist_ok=True)
    rapport = {}
    for k in keys_full + keys_gate:
        key = pre + k
        tech = os.path.join(fin, key, f'{key}_tech.cs2.parsed')
        if not os.path.exists(tech):
            rapport[k] = 'tech absent'; continue
        d = cs2rw.read(open(tech, 'rb').read())
        retires = []
        for p in d['pieces']:
            if k in keys_gate and p['name'] == 'piece02':
                continue                                   # vantaux : etats + anims conserves
            garde = [s for s in p['destructs'] if s['index'] == 0]
            vires = [s for s in p['destructs'] if s['index'] != 0]
            if not garde:
                rapport[k] = f'{p["name"]} : pas d etat 0 !'; break
            p['destructs'] = garde
            for s in vires:
                retires.append((p['name'], s['name']))
        else:
            b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b
            open(tech, 'wb').write(b)
            # fichiers a retirer : les etats supprimes (destruct02 / destruct03) ET l'animation d'effondrement
            # de l'etat intact (pieceXX_destruct01_anim.*) des pieces traitees ; piece02 des portes jamais touchee
            motifs = [f'{key}_{sname}' for _, sname in retires]
            motifs += [f'{key}_{p["name"]}_destruct01_anim' for p in d['pieces']
                       if not (k in keys_gate and p['name'] == 'piece02')]
            n_fic = 0
            for m in motifs:
                for f in glob.glob(os.path.join(fin, key, m + '*')):
                    shutil.move(f, os.path.join(ret, os.path.basename(f))); n_fic += 1
            rapport[k] = dict(etats_retires=[f'{p}/{s}' for p, s in retires], motifs=motifs, fichiers_retires=n_fic)
    return rapport

if __name__ == '__main__':
    r = traiter(FIN, PRE, KEYS_FULL, KEYS_GATE, RET)
    json.dump(r, open(os.path.join(FIN, 'rapport_indestructibles.json'), 'w'), indent=1, ensure_ascii=False)
    for k, v in r.items(): print(k, v)

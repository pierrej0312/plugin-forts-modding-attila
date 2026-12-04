# -*- coding: utf-8 -*-
"""Kit des remparts de la ville : tours et batiments de porte INDESTRUCTIBLES (devs, 01/12/2026).
Meme post-traitement que cit/destr/indestructibles.py, applique a kit_final/ :
- jerusalem_fort_tower : un seul etat intact pour toutes les pieces ;
- gate_damascus / gatehouse / gateway : un seul etat pour la maconnerie, piece02 (vantaux + belier) conservee ;
- les murs (straight*) restent destructibles. Rejouable."""
import os, sys, json
sys.path.insert(0, '/root/w')
sys.path.insert(0, '/root/w/cit/destr')
from indestructibles import traiter

FIN = '/root/w/kit_final'
r = traiter(FIN, 'jerusalem_fort_', ['tower'], ['gate_damascus', 'gatehouse', 'gateway'],
            os.path.join(FIN, '_indestructibles_retires'))
json.dump(r, open(os.path.join(FIN, 'rapport_indestructibles.json'), 'w'), indent=1, ensure_ascii=False)
for k, v in r.items(): print(k, v)

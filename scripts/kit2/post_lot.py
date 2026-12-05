"""apres assemble_murs.py : corniche des bouts + nettoyage + LOD sur tous les modeles statiques du lot (lods_rmv2.py), en place.
usage : python3 post_lot.py [dossier du lot]"""
import os, sys, glob, subprocess, json
L = sys.argv[1] if len(sys.argv) > 1 else '/root/w/geo/kit2/livraison_murs'; P = '/root/venv43/bin/python'; S = os.path.dirname(os.path.abspath(__file__)) + '/lods_rmv2.py'
rep = {}
for d in sorted(glob.glob(L + '/jerusalem_*')) + sorted(glob.glob(L + '/colonnes/*')):
    fs = sorted(f for f in glob.glob(d + '/*.rigid_model_v2') if '_anim' not in f); fs.sort(key=lambda f: 0 if '_piece01_destruct01' in f else 1)
    if not fs: continue
    a = []
    for f in fs: a += [f, f]
    r = subprocess.run([P, S, '--'] + a, capture_output=True, text=True, env=dict(os.environ, CORNICHE='1'))
    for l in r.stdout.splitlines():
        if l.startswith('LODS '): n, j = l[5:].split(' ', 1); rep[n] = json.loads(j)
    if len([l for l in r.stdout.splitlines() if l.startswith('LODS ')]) != len(fs): print('ECHEC', d, r.stderr[-400:])
json.dump(rep, open(L + '/rapport_lod.json', 'w'), indent=1); print('POST', len(rep), 'modeles')

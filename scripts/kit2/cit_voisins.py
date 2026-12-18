# neighbours of every citadel building, from the poses of cit_ensemble (14 Dec): {KIT: [[blend, 4x4 matrix in the frame of the building], ...]}
import sys, os, math, json
import bpy
from mathutils import Matrix
W = '/root/w/geo/kit2'
src = open(f'{W}/cit_ensemble.py').read().split('\n'); sys.argv = ['x', '--', 'tout']; ns = {}
exec('\n'.join(l for l in src[6:24] if not l.startswith(('REPO', 'import bpy, io_scene', 'from io_scene'))), ns); POSE = ns['POSE']
def M(org, ang): return Matrix.Translation((-org[0], -org[1], 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z')
bpy.ops.wm.read_factory_settings(use_empty=True); B = {}
for k, (fb, org, ang) in POSE.items():
    Mx = M(org, ang)
    with bpy.data.libraries.load(f'{W}/{fb}') as (s_, d_): d_.objects = list(s_.objects)
    V = [Mx @ o.matrix_world @ v.co for o in d_.objects if o is not None and o.type == 'MESH' for v in o.data.vertices]
    B[k] = dict(fb=f'{W}/{fb}', M=Mx, lo=[min(v[i] for v in V) for i in range(3)], hi=[max(v[i] for v in V) for i in range(3)])
KITN = {'t4_minaret': 'citadel_t4m', 'p2': 'citadel_p1'}; out = {}
for a in B:
    L = []
    for b in B:
        if a == b or any(B[a]['lo'][i] > B[b]['hi'][i] + 3 or B[a]['hi'][i] < B[b]['lo'][i] - 3 for i in range(2)): continue
        L.append([B[b]['fb'], [list(r) for r in (B[a]['M'].inverted() @ B[b]['M'])]])
    out[a] = L; print('VOISINS', a, [os.path.basename(x[0])[8:-11] for x in L])
json.dump(out, open('/tmp/jonc2/voisins_par_batiment.json', 'w')); os._exit(0)

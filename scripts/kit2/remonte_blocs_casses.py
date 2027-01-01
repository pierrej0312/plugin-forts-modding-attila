"""18 Dec evening (author: 'oui' to fixing the buried stone of the damaged kit walls).
The foundation pass (CREUSE=-18, fondations_rmv2) pulled the lowest vertices of EVERY mesh of the damaged state (piece01_destruct02) down to -18 m,
the fallen blocks and the rubble included: their sides were stretched over 18 m (texture smeared above ground too, up to 13.5 m2 per wall),
and they no longer matched the end of the fall animation (destruct01_anim), where no block goes below -1.4 m.
Each mesh of the damaged state that reaches -18 m is matched to the mesh of the file BEFORE the foundation pass (same texture, nearest centre of
its part above -0.4 m) and, if that mesh did not already go below -1.9 m (it is a fallen block or rubble, not the wall body), it is put back as it was.
The wall body keeps its -18 m foundation. All LODs: a reduced LOD gets the LOD 0 block back (blocks are small).
usage: python3 remonte_blocs_casses.py <before_foundations> <current> <out>"""
import sys, types, copy
import numpy as np
D = '/root/w/rmv2_anim_blender_import_export-1.22.4/io_scene_rmv2'
pkg = types.ModuleType('io_scene_rmv2'); pkg.__path__ = [D]; sys.modules['io_scene_rmv2'] = pkg
import io_scene_rmv2.rmv2_format as F
A, C, OUT = sys.argv[1:4]
a = F.load(open(A, 'rb').read()); c = F.load(open(C, 'rb').read())
def tex(m): return m.material.get_texture(0) or ''
def cen(me):
    p = me.positions; q = p[p[:, 1] > -0.4]; q = q if len(q) else p; return q[:, [0, 2]].mean(0)
A0 = [(m, tex(m), cen(m.mesh), float(m.mesh.positions[:, 1].min())) for m in a.lods[0].models if len(m.mesh.positions)]
st = dict(remis=0, corps_gardes=0)
for li, l in enumerate(c.lods):
    for m in l.models:
        p = m.mesh.positions
        if not len(p) or p[:, 1].min() > -17.99: continue
        cand = [(np.linalg.norm(cc - cen(m.mesh)), am, my) for am, t, cc, my in A0 if t == tex(m)]
        if not cand: continue
        d, am, my = min(cand, key=lambda x: x[0])
        if my <= -1.9 or d > 1.0: st['corps_gardes'] += 1; continue
        m.mesh = copy.deepcopy(am.mesh); m.bbox_min = None; m.bbox_max = None; st['remis'] += 1
open(OUT, 'wb').write(F.save(c)); print('REMONTE', OUT.split('/')[-1], st)

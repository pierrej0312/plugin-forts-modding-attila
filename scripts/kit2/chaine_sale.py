# -*- coding: utf-8 -*-
"""Les chaines d'angle (calque P9) recoivent les salissures du mur qu'elles recouvrent : leur UVMap_1 est repris du mur juste dessous,
et leur materiau d'apercu est celui de la pierre salie, avec la transparence de l'atlas. Avant le 04/12 le calque n'avait aucune
salissure : il posait une bande propre sur un mur sale.
usage : python chaine_sale.py -- <fichier_sale.blend>   (modifie le fichier sur place) ; ou import + apply(chaine, mur)"""
import bpy, bmesh, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
def apply(ch, wall):
    me = wall.data; me.calc_loop_triangles(); u1 = me.uv_layers['UVMap_1'].data
    V = [v.co.copy() for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]; TL = [tuple(t.loops) for t in me.loop_triangles]
    bvh = BVHTree.FromPolygons(V, T); cu = ch.data.uv_layers['UVMap_1'].data; far = 0.0
    for p in ch.data.polygons:
        c = p.center
        for li in p.loop_indices:
            q = ch.data.vertices[ch.data.loops[li].vertex_index].co; s = q + (c - q) * 0.02 - p.normal * 0.02
            co, n, idx, dist = bvh.find_nearest(s); far = max(far, dist); a, b, d = T[idx]; la, lb, ld = TL[idx]
            uv = barycentric_transform(q - p.normal * 0.02, V[a], V[b], V[d], Vector((*u1[la].uv, 0)), Vector((*u1[lb].uv, 0)), Vector((*u1[ld].uv, 0)))
            cu[li].uv = (uv.x, uv.y)
    src = wall.data.materials[0]; m = bpy.data.materials.get('pierre_a_sale_v3')
    if m is None:
        m = src.copy(); m.name = 'pierre_a_sale_v3'; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        at = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and 'pierre_atlas' in n.image.name); nt.links.new(at.outputs['Alpha'], bs.inputs['Alpha'])
        try: m.blend_method = 'HASHED'
        except Exception: pass
    ch.data.materials.clear(); ch.data.materials.append(m)
    return far
if __name__ == '__main__':
    f = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=f)
    far = apply(bpy.data.objects['piece01_chaine'], bpy.data.objects['piece01_pierre']); print('chaines salies :', f, '| ecart max au mur', round(far, 3))
    bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); sys.stdout.flush(); os._exit(0)

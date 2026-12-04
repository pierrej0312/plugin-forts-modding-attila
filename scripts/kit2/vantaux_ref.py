# extrait les vantaux valides de la tour-porte (gh2_porte.blend) dans un fichier a part, en coordonnees du modele (porte centree sur X = 0)
import bpy, sys, os
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath='/root/w/geo/gh2/gh2_porte.blend'); o = bpy.data.objects['gatehouse_vantaux']
M = o.matrix_world.copy(); me = o.data.copy(); me.transform(M); me.transform(Matrix.Translation((90.0, 0, 0)))
if M.to_3x3().determinant() < 0: me.flip_normals()
n = bpy.data.objects.new('vantaux_ref', me); bpy.context.scene.collection.objects.link(n)
for g in o.vertex_groups: n.vertex_groups.new(name=g.name)
for v in o.data.vertices:
    for ge in v.groups: n.vertex_groups[o.vertex_groups[ge.group].name].add([v.index], ge.weight, 'REPLACE')
for x in list(bpy.data.objects):
    if x != n: bpy.data.objects.remove(x)
c = [v.co for v in me.vertices]; print('vantaux_ref x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(p.x for p in c), max(p.x for p in c), min(p.y for p in c), max(p.y for p in c), min(p.z for p in c), max(p.z for p in c)), [g.name for g in n.vertex_groups], [m.name for m in me.materials])
bpy.ops.wm.save_as_mainfile(filepath='/root/w/geo/kit2/vantaux_ref.blend', compress=True); os._exit(0)

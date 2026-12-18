import bpy, sys
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f)
old=bpy.data.collections['D_reconstruction']; new=bpy.data.collections['D_reconstruction.001']
def kill(c):
    for ch in list(c.children): kill(ch)
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
kill(old); new.name='D_reconstruction'
for c in new.children_recursive: c.name=c.name.replace('.001','')
for o in new.all_objects: o.name=o.name.replace('.001','') if o.name.startswith('gatehouse_') else o.name
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True)
print('OK', [c.name for c in bpy.data.collections['D_reconstruction'].children])
import os; os._exit(0)

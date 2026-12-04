import bpy,os
import numpy as np
bpy.ops.wm.open_mainfile(filepath='/root/w/geo/gh2/gh2_sale.blend')
D=bpy.data.collections['D_reconstruction']
for r in D.children:
    if 'piece02' in r.name:
        print(r.name,[c.name for c in r.children])
        for o in r.all_objects:
            print(' ',o.name,o.type,o.parent.name if o.parent else None,[round(x,2) for x in o.matrix_world.translation],[g.name for g in o.vertex_groups] if o.type=='MESH' else '',[m.type for m in o.modifiers] if o.type=='MESH' else '')
            if o.type=='MESH':
                me=o.data; co=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]); print('    bbox',co.min(0).round(2),co.max(0).round(2),'faces',len(me.polygons),'mats',[m.name for m in me.materials])
                uv=me.uv_layers[0].data; a=np.array([u.uv[:] for u in uv]); print('    uv',a.min(0).round(3),a.max(0).round(3))
                try: print('    rmv2',[ (p.identifier,getattr(o.rmv2,p.identifier)) for p in o.rmv2.bl_rna.properties if p.identifier!='rna_type'][:14])
                except Exception as e: print(e)
for a in bpy.data.armatures: print('armature',a.name,[b.name for b in a.bones])
os._exit(0)

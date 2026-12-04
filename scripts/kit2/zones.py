import bpy,bmesh,sys,os
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath='/root/w/geo/kit2/straight2.blend')
Z=[('P1 parapet',8,248),('P2 corniche',264,376),('P3 cordon',392,440),('P4 claveaux',456,504),('P5 dessus',520,760),('P6 bossage',776,1784),('P7 courtine',1800,3320),('P8 fond',3336,3832),('P9',3848,4088)]
for o in bpy.data.objects:
    if 'pierre' not in o.name: continue
    bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv['UVMap']; A=defaultdict(float); bad=0
    for f in bm.faces:
        px=[(1-l[uv].uv.y)*4096 for l in f.loops]; z=[n for n,a,b in Z if min(px)>=a-0.6 and max(px)<=b+0.6]
        if z: A[z[0]]+=f.calc_area()
        else: bad+=1; print('  hors zone',o.name,round(min(px)),round(max(px)),[round(x,2) for x in f.calc_center_median()])
    print(o.name,{k:round(v,1) for k,v in A.items()},'faces hors zone',bad)
sys.stdout.flush(); os._exit(0)

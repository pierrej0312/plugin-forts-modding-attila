import bpy, os, sys
from PIL import Image, ImageDraw
bpy.ops.wm.open_mainfile(filepath='/root/w/geo/gh2/gh2.blend')
o=bpy.data.objects['gatehouse_pierre']; me=o.data; uv=me.uv_layers['UVMap'].data
im=Image.open('/root/w/atlas/user_v1/jerusalem_citadel_pierre_atlas_diffuse.png').convert('RGB'); W,H=im.size; S=3
im=im.resize((W//2*1,H//2*1)); canvas=Image.new('RGB',(im.width*3,im.height),'white')
for k in range(3): canvas.paste(im,(k*im.width,0))
d=ImageDraw.Draw(canvas); umin=1e9; umax=-1e9
import math
us=[uv[l].uv[0] for p in me.polygons for l in p.loop_indices]; print('u min max',min(us),max(us))
for p in me.polygons:
    pts=[uv[l].uv for l in p.loop_indices]
    # ramene l'ilot dans [0,3) en gardant la continuite de la face
    k=math.floor(min(q[0] for q in pts)); 
    xy=[(((q[0]-k)+1)*im.width,(1-q[1])*im.height) for q in pts]
    d.polygon(xy,outline=(255,0,0))
canvas.crop((im.width,0,im.width*2+im.width//2,im.height)).save('/root/w/geo/gh2/uv_layout.png'); os._exit(0)

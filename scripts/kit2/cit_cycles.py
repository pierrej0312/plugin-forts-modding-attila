# -*- coding: utf-8 -*-
"""Citadel beauty views in Cycles with the physical sky (Sky Texture, Nishita) as only light. Two cameras placed after the author's two reference photos.
usage: python cit_cycles.py -- <preview|final> ; writes citadelle_cycles.blend next to citadelle.blend and the renders in captures/"""
import bpy, sys, os, math
from mathutils import Vector
MODE = sys.argv[-1]; CUR = '/root/w/wm/working_models/citadelle'
bpy.ops.wm.open_mainfile(filepath=f'{CUR}/citadelle.blend'); sc = bpy.context.scene
for n in ('soleil_rendu', 'cam_rendu', 'sol_rendu'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
# ground: bare rocky earth, slightly uneven colour
gm = bpy.data.meshes.new('sol'); gm.from_pydata([(-1500, -1500, 0), (1500, -1500, 0), (1500, 1500, 0), (-1500, 1500, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol', gm); sc.collection.objects.link(go)
ms = bpy.data.materials.new('sol_terre'); ms.use_nodes = True; nt = ms.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.95
tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.03; n1.inputs['Detail'].default_value = 8
n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.5; n2.inputs['Detail'].default_value = 6
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.10, 0.085, 0.06, 1); cr.color_ramp.elements[1].color = (0.24, 0.20, 0.145, 1); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.3
nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n1.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
nt.links.new(n2.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); gm.materials.append(ms)
# sky = only light
w = bpy.data.worlds.new('ciel_physique'); sc.world = w; w.use_nodes = True; wn = w.node_tree; sky = wn.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'
sky.sun_disc = True; sky.sun_size = math.radians(0.545); sky.air_density = 1.0; sky.dust_density = 0.8; sky.ozone_density = 1.0; sky.altitude = 780.0
wn.links.new(sky.outputs['Color'], wn.nodes['Background'].inputs['Color'])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in type(sc.view_settings).bl_rna.properties['view_transform'].enum_items] else sc.view_settings.view_transform
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print('vt', e)
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.film_transparent = False
def sun_from(direction_to_sun_xy_deg, elev):
    """azimuth given as the Blender XY angle (deg, from +X towards +Y) of the horizontal direction pointing TO the sun"""
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(90.0 - direction_to_sun_xy_deg)   # rotation 0 puts the sun towards +Y, positive turns towards +X (checked on a test render)
VUES = {
 'ref1_sud_ouest': dict(loc=(310.9, 630.2, 104.8), at=(-21.3, 89.4, 22.5), lens=148.9, sun=(118, 22), strength=0.13),   # fitted on the reference photo (12 landmarks, distance to the minaret set to 600 m); before: loc=(205, 215, 60), at=(-22, 92, 20), lens=68, sun=(72, 22)
 'ref2_aerienne_ouest': dict(loc=(285.2, 316.8, 254.4), at=(-21.3, 50.5, -1.7), lens=67.2, sun=(110, 42), strength=0.10, res=(1920, 1272)),   # fitted on the reference photo (6 landmarks, free distance), frame in the photo's proportions 800x530; before: loc=(250, 70, 215), at=(-40, 50, 2), lens=58, sun=(60, 48), 1920x1080
}
for k, v in VUES.items():
    cam = bpy.data.objects.new('cam_' + k, bpy.data.cameras.new('cam_' + k)); sc.collection.objects.link(cam); cam.location = v['loc']; cam.data.lens = v['lens']; cam.data.clip_end = 5000; cam.data.sensor_width = 36
    cam.rotation_euler = (Vector(v['at']) - Vector(v['loc'])).to_track_quat('-Z', 'Y').to_euler(); v['cam'] = cam
DIAG = os.environ.get('DIAG', '')
if os.environ.get('ALPHA_NONE'):
    for im in bpy.data.images:
        if 'dirtmask' in im.name.lower() or 'dirtmask' in im.filepath.lower(): im.alpha_mode = 'NONE'
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; N = nt.nodes; L = nt.links; bs = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
    if not bs or m.name == 'sol_terre': continue
    lab = {n.label: n for n in N if n.type == 'TEX_IMAGE'}
    def cut(sock):
        for l in list(sock.links): L.remove(l)
    if DIAG in ('diffuse', 'masque', 'diffuse_salissures'):
        for s_ in ('Metallic', 'Roughness', 'Normal', 'Specular Tint'): cut(bs.inputs[s_])
        cut(out.inputs['Displacement']); bs.inputs['Roughness'].default_value = 0.9; bs.inputs['Metallic'].default_value = 0
        if DIAG == 'diffuse' and 'diffuse' in lab: cut(bs.inputs['Base Color']); L.new(lab['diffuse'].outputs['Color'], bs.inputs['Base Color'])
        if DIAG == 'masque':
            cut(bs.inputs['Base Color'])
            if 'masque de salissures (UV2)' in lab: L.new(lab['masque de salissures (UV2)'].outputs['Color'], bs.inputs['Base Color'])
            else: bs.inputs['Base Color'].default_value = (0.1, 0.3, 0.8, 1)
    if DIAG == 'noncolor':
        for k in ('metalness', 'gloss_map', 'normal', 'roughness'):
            if k in lab: lab[k].image.colorspace_settings.name = 'Non-Color'
        cut(out.inputs['Displacement'])
only = os.environ.get('VUE')
for k, v in VUES.items():
    if only and only not in k: continue
    sc.camera = v['cam']; sun_from(*v['sun']); wn.nodes['Background'].inputs['Strength'].default_value = v['strength']
    rx, ry = v.get('res', (1920, 1080))
    if MODE == 'preview': sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = rx // 2, ry // 2, 12
    else: sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = rx, ry, 96
    sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG' if MODE == 'final' else 'JPEG'
    sc.render.filepath = (f'{CUR}/captures/citadelle_cycles_ciel_{k}.png' if MODE == 'final' else f"/tmp/wm_r/prev_{k}_{DIAG}{os.environ.get('ALPHA_NONE','')}.jpg"); bpy.ops.render.render(write_still=True); print('RENDU', k, flush=True)
if MODE == 'final':
    sc.camera = VUES['ref1_sud_ouest']['cam']; sun_from(*VUES['ref1_sud_ouest']['sun']); wn.nodes['Background'].inputs['Strength'].default_value = VUES['ref1_sud_ouest']['strength']
    sc.render.resolution_x, sc.render.resolution_y = VUES['ref1_sud_ouest'].get('res', (1920, 1080))   # the file opens on the ref1 camera; cam_ref2_aerienne_ouest is framed for 1920 x 1272
    bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/citadelle_cycles.blend', compress=True, relative_remap=False)
open(f'/tmp/wm_r/cyc_{MODE}.done', 'w').write('ok'); os._exit(0)

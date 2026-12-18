# -*- coding: utf-8 -*-
"""working_models/<key>/<key>.blend, rebuilt FROM THE COMPILED FILES of the key (compiles/*.rigid_model_v2, finest level of detail), so the blend shows what the game gets.
One collection per compiled file (piece + state); only the intact state (destruct01, gates closed) is visible, the others are hidden.
Materials imitate the game shader the way the author does in jerusalem.blend (his node set-up, 14 Dec 2026):
  diffuse -> Base Color (+ Alpha) ; metalness -> Metallic ; gloss_map -> Invert -> Roughness ; normal -> Normal Map ; specular -> Specular Tint ;
  roughness -> Displacement height (mid 0.5, scale 0.5).
Added for our wall material (tiled_dirtmap): the dirt = dirt map tiled on UV1, mixed in by the mask of the building on UV2 (white = clean).
Textures are LINKED, not packed: //../Textures/<name>.tga, or //../Textures/a_traiter/... for those the author has not made yet. A map that does not exist is left unplugged.
Then a sheet: outside and city side of the intact state, and the outside of each further state.
usage: python wm_blend.py -- <key> [<key> ...]      env SHEET=0 : no render"""
import sys, os, re, math, glob, json
ADD = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, ADD); sys.path.insert(0, ADD + '/io_scene_rmv2')
args = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import bpy, io_scene_rmv2; io_scene_rmv2.register()
from io_scene_rmv2 import import_rmv2
from mathutils import Vector
WM = os.environ.get('WM', '/root/w/wm/working_models'); TX = WM + '/Textures'
def tex(name, suf):
    """relative path of a map, or None"""
    for sub, s in (('', suf), ('', 'rooughness' if suf == 'roughness' else None), ('a_traiter/', suf)):
        if s is None: continue
        f = f'{sub}{name}_{s}.tga'
        if os.path.exists(f'{TX}/{f}'):
            if sub and suf not in ('diffuse', 'normal'): return None          # trial atlases (a_traiter): their gloss and specular are vanilla-layout placeholders, not plugged
            return '//../Textures/' + f
    return None
def img(rel, cs):
    key = os.path.basename(rel); im = bpy.data.images.get(key)
    if im is None:
        im = bpy.data.images.load(bpy.path.abspath(rel, start=CUR), check_existing=False); im.name = key; im.filepath = rel
    im.colorspace_settings.name = cs; return im
def material(r, mesh_uvs):
    paths = {t.texture_type if t.texture_type != 'OTHER' else 'raw%d' % t.raw_type: t.path for t in r.textures}
    dif = paths.get('Diffuse', ''); base = re.sub(r'_diffuse\.dds$', '', os.path.basename(dif)); mask = paths.get('raw8'); dmap = paths.get('Tiling_dirt_uv2')
    kmask = re.sub(r'^crusader_jerusalem_fort_|_dirtmask$', '', os.path.basename(mask)[:-4]) if mask else ''
    name = (base.replace('jerusalem_fort_', '') + ('+salissures_' + kmask if mask else '') + ('+alpha' if r.alpha_mode != 'OPAQUE' else ''))[:60]          # one material per dirt mask: buildings must not share the mask of another building
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); out.location = (900, 0); bs = N.new('ShaderNodeBsdfPrincipled'); bs.location = (600, 0); ge = N.new('ShaderNodeNewGeometry'); ge.location = (600, 400); tr = N.new('ShaderNodeBsdfTransparent'); tr.location = (600, 250); mxs = N.new('ShaderNodeMixShader'); mxs.location = (750, 150); mxs.label = 'faces vues de dos invisibles (comme dans les fichiers de construction)'; L.new(ge.outputs['Backfacing'], mxs.inputs['Fac']); L.new(bs.outputs['BSDF'], mxs.inputs[1]); L.new(tr.outputs['BSDF'], mxs.inputs[2]); L.new(mxs.outputs['Shader'], out.inputs['Surface'])
    tc = N.new('ShaderNodeTexCoord'); tc.location = (-900, 0); mp = N.new('ShaderNodeMapping'); mp.location = (-700, 0); L.new(tc.outputs['UV'], mp.inputs['Vector'])
    def node(suf, cs, y, label):
        rel = tex(base, suf)
        if rel is None: return None
        n = N.new('ShaderNodeTexImage'); n.image = img(rel, cs); n.location = (-400, y); n.label = label; L.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    d = node('diffuse', 'sRGB', 500, 'diffuse'); me = node('metalness', 'sRGB', 220, 'metalness'); g = node('gloss_map', 'sRGB', -60, 'gloss_map')
    no = node('normal', 'Non-Color', -340, 'normal'); sp = node('specular', 'Non-Color', -620, 'specular'); ro = node('roughness', 'sRGB', -900, 'roughness')
    col = d.outputs['Color'] if d else None
    if d and mask and dmap:                                    # dirt of the wall material
        uv2 = N.new('ShaderNodeUVMap'); uv2.uv_map = mesh_uvs[1] if len(mesh_uvs) > 1 else mesh_uvs[0]; uv2.location = (-700, 900)
        km = os.path.basename(mask)[:-4]; rm = '//../Textures/a_traiter/dirtmasks/' + km + '.tga'
        if os.path.exists(bpy.path.abspath(rm, start=CUR)):
            mk = N.new('ShaderNodeTexImage'); mk.image = img(rm, 'Non-Color'); mk.location = (-400, 900); mk.label = 'masque de salissures (UV2)'; L.new(uv2.outputs['UV'], mk.inputs['Vector'])
            mp2 = N.new('ShaderNodeMapping'); mp2.location = (-700, 1200); mp2.inputs['Scale'].default_value = (4.0, 4.0, 1.0); L.new(tc.outputs['UV'], mp2.inputs['Vector'])
            dm = N.new('ShaderNodeTexImage'); dm.image = img('//../Textures/jerusalem_fort_dirtmap.tga', 'sRGB'); dm.location = (-400, 1200); dm.label = 'carte de salissures'; L.new(mp2.outputs['Vector'], dm.inputs['Vector'])
            mu = N.new('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs['Fac'].default_value = 1.0; mu.location = (0, 900); L.new(dm.outputs['Color'], mu.inputs['Color1']); mu.inputs['Color2'].default_value = (1.0, 1.0, 1.0, 1.0)          # 17 Dec: the author's own dirt map (mean 76/60/53) is used as is ; before, the trial map was darkened x(0.42, 0.38, 0.33)
            mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MIX'; mx.location = (250, 700); L.new(mk.outputs['Color'], mx.inputs['Fac']); L.new(mu.outputs['Color'], mx.inputs['Color1']); L.new(d.outputs['Color'], mx.inputs['Color2']); col = mx.outputs['Color']
    if col: L.new(col, bs.inputs['Base Color'])
    if d and r.alpha_mode != 'OPAQUE':
        L.new(d.outputs['Alpha'], bs.inputs['Alpha'])
        try: m.blend_method = 'CLIP'
        except Exception: pass
    if me: L.new(me.outputs['Color'], bs.inputs['Metallic'])
    if g:
        iv = N.new('ShaderNodeInvert'); iv.location = (100, -60); L.new(g.outputs['Color'], iv.inputs['Color']); L.new(iv.outputs['Color'], bs.inputs['Roughness'])
    if no:
        nm = N.new('ShaderNodeNormalMap'); nm.location = (100, -340); L.new(no.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    if sp: L.new(sp.outputs['Color'], bs.inputs['Specular Tint'])
    if ro:
        dp = N.new('ShaderNodeDisplacement'); dp.location = (600, -500); dp.inputs['Midlevel'].default_value = 0.5; dp.inputs['Scale'].default_value = 0.5; L.new(ro.outputs['Color'], dp.inputs['Height']); L.new(dp.outputs['Displacement'], out.inputs['Displacement'])
    m['cartes_absentes'] = ', '.join(s for s, n_ in (('diffuse', d), ('metalness', me), ('gloss_map', g), ('normal', no), ('specular', sp), ('roughness', ro)) if n_ is None)
    return m
O = {'import_lods': 'FIRST', 'build_materials': False, 'texture_root': '', 'create_attach_empties': False, 'global_scale': 1.0}
REP = {}
for key in args:
    CUR = f'{WM}/{key}'; bpy.ops.wm.read_factory_settings(use_empty=True); io_scene_rmv2.register() if not hasattr(bpy.types.Collection, 'rmv2') else None
    bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/{key}.blend'); sc = bpy.context.scene
    files = sorted(f for f in glob.glob(f'{CUR}/compiles/*.rigid_model_v2') if not f.endswith('_anim.rigid_model_v2'))
    cols = {}; ntri = 0
    for f in files:
        root, _ = import_rmv2.import_file(bpy.context, f, O); short = os.path.basename(f)[len(key) + 1:-len('.rigid_model_v2')]
        obs = [o for o in root.all_objects if o.type == 'MESH']
        c = bpy.data.collections.new(short); sc.collection.children.link(c)
        for o in obs:
            for u in list(o.users_collection): u.objects.unlink(o)
            c.objects.link(o); o.name = short + '_' + o.name.split('_lod')[0][-3:] if False else o.name
            uvs = [l.name for l in o.data.uv_layers]; mat = material(o.rmv2, uvs); o.data.materials.clear(); o.data.materials.append(mat); ntri += len(o.data.polygons)
        for ch in list(root.children_recursive) + [root]:
            if not ch.all_objects:
                try: bpy.data.collections.remove(ch)
                except Exception: pass
        cols[short] = c
    intact = [n for n in cols if 'destruct01' in n and 'gate_open' not in n]
    for n, c in cols.items():
        lc = bpy.context.view_layer.layer_collection.children.get(c.name); hide = n not in intact
        c.hide_render = hide
        if lc: lc.hide_viewport = hide
    bpy.ops.wm.save_as_mainfile(filepath=f'{CUR}/{key}.blend', compress=True, relative_remap=False)
    REP[key] = dict(fichiers=len(files), collections=sorted(cols), materiaux={m.name: m.get('cartes_absentes', '') for m in bpy.data.materials}, images=sorted(i.filepath for i in bpy.data.images))
    print('BLEND', key, len(files), 'fichiers', len(bpy.data.materials), 'materiaux', flush=True)
    if os.environ.get('SHEET', '1') == '0': continue
    # ---- sheet
    P = [o.matrix_world @ Vector(cn) for c in cols.values() for o in c.objects for cn in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); lo.z = max(lo.z, 0.0); ce = (lo + hi) / 2; r = max(hi.x - lo.x, hi.y - lo.y, (hi.z - lo.z) * 1.3)
    gm = bpy.data.meshes.new('sol_rendu'); gm.from_pydata([(ce.x - 300, ce.y - 300, 0), (ce.x + 300, ce.y - 300, 0), (ce.x + 300, ce.y + 300, 0), (ce.x - 300, ce.y + 300, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('sol_rendu', gm); sc.collection.objects.link(go)
    ms = bpy.data.materials.new('sol_rendu'); ms.use_nodes = True; ms.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.33, 0.29, 0.22, 1); gm.materials.append(ms)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('ECH', 12)); sc.cycles.device = 'CPU'; sc.render.resolution_x = 880; sc.render.resolution_y = 550; sc.render.resolution_percentage = 100
    sun = bpy.data.objects.new('soleil_rendu', bpy.data.lights.new('soleil_rendu', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = 0.05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.7, 0.75, 0.85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new('cam_rendu', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 2000
    def shot(tag, az, vis):
        for n, c in cols.items(): c.hide_render = n not in vis
        a = math.radians(az); e = math.radians(24); d = r * 1.25 + 14
        cam.location = (ce.x + d * math.cos(e) * math.cos(a), ce.y + d * math.cos(e) * math.sin(a), ce.z + d * math.sin(e)); cam.rotation_euler = (ce - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (math.radians(50), 0, math.radians(az + 90 + 40)); sc.render.filepath = f'/tmp/wm_r/{key}__{tag}.png'; bpy.ops.render.render(write_still=True)
    states = sorted({m.group(0) for n in cols for m in [re.search(r'destruct\d\d', n)] if m})
    shot('1_intact_exterieur', 65, intact); shot('2_intact_ville', 245, intact)
    for s in states[1:]:
        vis = [n for n in cols if s in n and 'gate_open' not in n]
        shot(f'3_{s}_exterieur', 65, vis)
json.dump(REP, open(f'/tmp/wm_r/rep_{args[0]}.json', 'w'), indent=1); open(f'/tmp/wm_r/{args[0]}.ok', 'w').write('ok')
os._exit(0)

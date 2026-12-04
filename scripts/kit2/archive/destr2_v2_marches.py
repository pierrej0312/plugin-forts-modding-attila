# -*- coding: utf-8 -*-
"""Etats endommage / detruit des MURS (jamais des tours ni des portes), version 2 (doc 21, 7.4) :
- breche EN CUVETTE comme eastern_fort_straight (mesure) : bas a 9,0 m au centre, qui remonte a ~11,9 m vers |x| = 7,4 et
  reste au-dessus de la base des bouts (11,0 m) jusqu'a +-10 -> plus rien ne pend sous piece02 / piece03 ;
- bord en PIERRES ARRACHEES : la coupe est en marches (cellules de 0,9 m, assises de 0,4 m), plus de surface lisse dentelee ;
- plus de croute de gravats etiree sur la breche : la cassure (texture de maconnerie brisee) reste visible ;
- au pied : pans de mur couches (dalles) au lieu de cubes.
L'emprise en plan de la breche (rampe za..zb) n'est PAS changee : le chemin de ronde garde reste le meme.
usage : python destr2.py <cle> [<cle> ...]   -> /root/w/geo/kit2/destr2/<cle>/"""
import sys, os, math, json, random
sys.path.insert(0, '/root/w'); keys = sys.argv[1:]; sys.argv = sys.argv[:1]
import kit_destruction as KD
import bpy, bmesh
from mathutils import Vector
OUT = '/root/w/geo/kit2/destr2'; KD.OUT = OUT
NEW = {'jerusalem_fort_straight': '/root/w/geo/kit2/jeu_test/jerusalem_fort_straight/jerusalem_fort_straight_piece01_destruct01.rigid_model_v2',
       'jerusalem_fort_straight_toit': '/root/w/geo/kit2/jeu_test_straight_toit/jerusalem_fort_straight_toit/jerusalem_fort_straight_toit_piece01_destruct01.rigid_model_v2'}
CELL, CELLZ, COURSE = 0.9, 0.45, 0.4
BC, BE, XI, XO, BOUT = 9.0, 11.9, 2.5, 7.4, 11.0
def height_damaged(B):
    n1 = KD.noise2(B['seed'], 2.5); n2 = KD.noise2(B['seed'] + 7, 0.9); n3 = KD.noise2(B['seed'] + 13, 0.35); wa1, wa2 = B.get('wall_amp', (0.35, 0.15))
    def h(x, z):
        for reg in B['regions']:
            (x0, x1, z0, z1), base, amp = reg[:3]; amp2 = reg[3] if len(reg) > 3 else 0.4; opt = reg[4] if len(reg) > 4 else {}
            if x0 <= x <= x1 and z0 <= z <= z1 and 'ramp' in opt:
                za, zb, top = opt['ramp']
                # cellule de pierre : la hauteur est celle du centre de la cellule, arrondie a l'assise
                cx = (math.floor(x / CELL) + 0.5) * CELL; cz = zb - (math.floor((zb - z) / CELLZ) + 0.5) * CELLZ
                t = min(1.0, max(0.0, (abs(cx) - XI) / (XO - XI))); s = t * t * (3 - 2 * t)
                b = BC + (BE - BC) * s + max(0.0, abs(cx) - XO) * 0.25                 # cuvette
                u = min(1.0, max(0.0, (cz - (za - 0.9)) / (zb - za + 0.9))) ** 1.5; k = 1.0 - u     # fond de breche en gradins, des 0,9 m avant za
                v = b + (top - b) * u + k * (amp * n1(cx, cz) + amp2 * n2(cx, cz))
                v = (round(v / COURSE) + round(1.4 * n3(cx, cz))) * COURSE          # pierres manquantes ou restees : +-1 assise au hasard
                if abs(cx) >= XO: v = max(v, BOUT + 0.4)                                # jamais sous la base des bouts
                return min(v, top)
        return B['wall_cut'] + wa1 * n1(x, z) + wa2 * n2(x, z)
    return h
def cutter(name, H, hfun, top=90.0, step=0.8, zmin=-9.0):
    """comme KD.cutter, mais la grille suit les cellules de pierre : deux lignes a +-2 cm de chaque joint -> marches presque verticales"""
    e = 0.02; zb = 2.6
    def lines(a, b, origin, c):
        k0 = math.floor((a - origin) / c); out = []
        v = origin + k0 * c
        while v <= b + c: out += [v - e, v + e]; v += c
        return [t for t in out if a - c <= t <= b + c]
    xs = lines(-H - 1.5, H + 1.5, 0.0, CELL); zs = [t for t in lines(zmin, 18.0, zb, CELLZ) if t < zb + 0.5] + [t for t in lines(zmin, 18.0, zb, CELL) if t >= zb + 0.5]
    bm = bmesh.new()
    low = [[bm.verts.new(KD.g2b((x, hfun(x, z), z))) for z in zs] for x in xs]; high = [[bm.verts.new(KD.g2b((x, top, z))) for z in zs] for x in xs]
    nx, nz = len(xs), len(zs)
    for i in range(nx - 1):
        for j in range(nz - 1):
            bm.faces.new([low[i][j], low[i][j + 1], low[i + 1][j + 1], low[i + 1][j]]); bm.faces.new([high[i][j], high[i + 1][j], high[i + 1][j + 1], high[i][j + 1]])
    for i in range(nx - 1):
        bm.faces.new([low[i][0], low[i + 1][0], high[i + 1][0], high[i][0]]); bm.faces.new([low[i + 1][-1], low[i][-1], high[i][-1], high[i + 1][-1]])
    for j in range(nz - 1):
        bm.faces.new([low[0][j + 1], low[0][j], high[0][j], high[0][j + 1]]); bm.faces.new([low[-1][j], low[-1][j + 1], high[-1][j + 1], high[-1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
_blocks = KD.blocks_obj
def blocks_obj(name, box, count, seed, yfun, size=(0.5, 1.4)):
    """au pied (etat endommage) : pans de mur couches, 1,2 a 2,6 m de long, 0,35 a 0,6 m d'epaisseur, inclines ; ailleurs : inchange"""
    if name != 'blocs_pied': return _blocks(name, box, count, seed, yfun, size)
    rnd = random.Random(seed); bm = bmesh.new(); x0, x1, z0, z1 = box
    for _ in range(max(8, count * 2 // 3)):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1); a = rnd.uniform(1.2, 2.6); b = rnd.uniform(0.35, 0.6); c = rnd.uniform(0.9, 1.8)
        ang = rnd.uniform(0, math.pi); tilt = rnd.uniform(-0.45, 0.45); y = yfun(x, z) + 0.15
        for v in bmesh.ops.create_cube(bm, size=1.0)['verts']:
            gx, gy, gz = v.co.x * a, v.co.z * b, v.co.y * c
            gx, gy = gx * math.cos(tilt) - gy * math.sin(tilt), gx * math.sin(tilt) + gy * math.cos(tilt)
            rx, rz = gx * math.cos(ang) - gz * math.sin(ang), gx * math.sin(ang) + gz * math.cos(ang)
            v.co = Vector(KD.g2b((x + rx, y + gy + b / 2, z + rz)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.new('UVMap'); bm.loops.layers.uv.new('UVMap_1')
    for f in bm.faces:
        nn = f.normal; ax = max(range(3), key=lambda k: abs(nn[k]))
        for lp in f.loops:
            cc = lp.vert.co; u, v = [cc[k] for k in range(3) if k != ax]; lp[uvl].uv = (u / 2.0, v / 2.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
_split = KD.split_damage
def split_damage(o):
    """comme KD.split_damage, puis UV de la cassure refaits en projection boite avec les VRAIES normales (1 repetition / 2 m) :
    l'ancienne version prenait une normale nulle, d'ou les bandes etirees sur les faces tournees vers l'exterieur"""
    d = _split(o)
    if d is None: return d
    bm = bmesh.new(); bm.from_mesh(d.data); bm.normal_update(); uvl = bm.loops.layers.uv['UVMap']
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda k: abs(n[k]))
        for lp in f.loops:
            c = lp.vert.co; u, v = [c[k] for k in range(3) if k != ax]; lp[uvl].uv = (u / 2.0, v / 2.0)
    bm.to_mesh(d.data); bm.free(); return d
KD.split_damage = split_damage
_bool = KD.boolean; CLOSE = [False]
def boolean(o, cut, op):
    """modeles reconstruits : la pierre est une peau ouverte (dessous enterre supprime, sol du chemin de ronde dans un autre objet).
    Un booleen exact sur une peau ouverte laisse des trous : on soude, on bouche les ouvertures par des faces provisoires
    (materiau 'bouche'), on coupe, puis on retire ce qui reste des faces provisoires."""
    if not CLOSE[0] or len(o.data.polygons) < 20: return _bool(o, cut, op)      # le sol du chemin de ronde (un plan) reste tel quel
    t = o.copy(); t.data = o.data.copy(); bpy.context.scene.collection.objects.link(t)
    if len(t.data.materials) == 0: t.data.materials.append(bpy.data.materials.get('pierre') or bpy.data.materials.new('pierre'))
    mb = bpy.data.materials.get('bouche') or bpy.data.materials.new('bouche')
    if 'bouche' not in [m.name for m in t.data.materials if m]: t.data.materials.append(mb)
    bi = [i for i, m in enumerate(t.data.materials) if m and m.name == 'bouche'][0]
    bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    n0 = set(bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    for f in bm.faces:
        if f not in n0: f.material_index = bi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(t.data); bm.free()
    c = _bool(t, cut, op); bpy.data.objects.remove(t); c.name = o.name
    bi = [i for i, m in enumerate(c.data.materials) if m and m.name == 'bouche']
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bi], context='FACES')
    bm.normal_update()
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30))
    for f in bm.faces: f.smooth = True
    bm.to_mesh(c.data); bm.free(); return c
KD.boolean = boolean
KD.height_damaged = height_damaged; KD.cutter = cutter; KD.blocks_obj = blocks_obj
rep = {}
for key in keys:
    assert 'straight' in key, 'murs seulement (doc 21, 7.2) : ' + key
    B = KD.BUILD[key]; B.pop('crust', None)
    if key in NEW: B['src'] = NEW[key]
    CLOSE[0] = key in NEW
    rep[key] = dict(source=B['src'], **KD.run(key))
json.dump(rep, open(f'{OUT}/rapport_{"_".join(k.replace("jerusalem_","") for k in keys)[:60]}.json', 'w'), indent=1)
sys.stdout.flush(); os._exit(0)

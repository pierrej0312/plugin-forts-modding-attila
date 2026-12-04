# usage : python gh2_main.py -- <base.blend> <out.blend>
import bpy, bmesh, sys, os, math, json
import numpy as np
from collections import defaultdict, Counter
from mathutils import Vector
sys.path.insert(0, '/root/w/geo/gh2'); sys.path.insert(0, '/root/w/geo/clean')
REPO = '/root/w/rmv2_anim_blender_import_export-1.22.4'; sys.path.insert(0, REPO); import io_scene_rmv2; io_scene_rmv2.register()
import gh2_build as G, clean_geo as cg
from PIL import Image
RI, ROLES = G.RI, G.ROLES
BASE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
ATLAS = '/root/w/atlas/user_v1/jerusalem_citadel_pierre_atlas_diffuse.png'
AW, AH = 2048, 4096
bpy.ops.wm.open_mainfile(filepath=BASE)
sc = bpy.context.scene
tmp = bpy.data.collections.new('gh2_tmp'); sc.collection.children.link(tmp)
body, ADD, CUT, SLITS = G.build(tmp)
me = G.boolean(body, ADD, CUT)
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
print('apres booleens : faces', len(bm.faces), 'aretes non manifold', sum(1 for e in bm.edges if len(e.link_faces) != 2), 'roles', Counter(ROLES[f.material_index] for f in bm.faces).most_common())
# dessous enterres (z = -2) : jamais visibles
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 and f.calc_center_median().z < -1.99], context='FACES')
xf = [f for f in bm.faces if ROLES[f.material_index] == 'x']
print('faces de role x restantes', len(xf), [tuple(round(c, 1) for c in f.calc_center_median()) for f in xf[:8]])
bmesh.ops.dissolve_limit(bm, angle_limit=0.004, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
def role(f): return ROLES[f.material_index]
def horiz(f): return abs(f.normal.z) > 0.75
def bisect(faces, co, no):
    faces = [f for f in faces if f.is_valid]
    if not faces: return
    geom = list(set(faces) | {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no, clear_inner=False, clear_outer=False)
bisect([f for f in bm.faces if not horiz(f) and role(f) not in ('voute', 'noir')], (0, 0, 0), (0, 0, 1))          # ligne des fondations
for z in (10.08, 20.16):
    bisect([f for f in bm.faces if role(f) == 'bossage' and not horiz(f)], (0, 0, z), (0, 0, 1))                   # tranches de la zone P6
# dessus / dessous trop larges pour la zone P5 (2,4 m) : coupes tous les 2,4 m sur le petit cote
for f in [f for f in bm.faces if horiz(f) and role(f) not in ('walk', 'noir', 'voute')]:
    if not f.is_valid: continue
    co = np.array([v.co[:] for v in f.verts]); ex = co.max(0) - co.min(0)
    if min(ex[0], ex[1]) > 2.4:
        ax = 0 if ex[0] < ex[1] else 1; t = co[:, ax].min() + 2.4; cur = [f]
        while t < co[:, ax].max() - 1e-3:
            n = [0, 0, 0]; n[ax] = 1; c = [0, 0, 0]; c[ax] = t
            before = set(bm.faces); bisect(cur, c, n); cur = [g for g in bm.faces if g not in before or g in cur]; t += 2.4
bm.normal_update()
# ---------------- decors
uvl = bm.loops.layers.uv.new('UVMap')
n_body = len(bm.faces)
body_faces = set(bm.faces)
D = G.decor(bm)
bm.normal_update()
for nom, fs in D:                      # orientation : vers l'exterieur du mur (reference = bord libre, pose sur le mur)
    fs = [f for f in fs if f.is_valid]
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    bv = [v.co for f in fs for e in f.edges if len(e.link_faces) == 1 for v in e.verts]
    q = sum(bv, Vector()) / max(1, len(bv))
    if sum(f.normal.dot(f.calc_center_median() - q) * f.calc_area() for f in fs) < 0:
        for f in fs: f.normal_flip()
bm.normal_update()
dec_of = {}
for nom, fs in D:
    for f in fs:
        if f.is_valid: dec_of[f] = nom
# ---------------- roles definitifs
RF = {}
for f in bm.faces:
    r = role(f); zmax = max(v.co.z for v in f.verts)
    if r in ('walk', 'noir', 'voute'): RF[f] = r
    elif horiz(f): RF[f] = 'dessus'
    elif zmax <= 0.001 or r == 'fond': RF[f] = 'fond'
    elif r == 'x': RF[f] = 'bossage'
    else: RF[f] = r
# texel le plus sombre de l'atlas (pour les meurtrieres)
im = np.asarray(Image.open(ATLAS).convert('RGBA')).astype(float)
# meurtrieres : zone noire deja presente dans l'atlas = pixels transparents de P9 (RGB ~ noir ; le materiau pierre ignore l'alpha).
# On prend le bloc 64x64 entierement transparent le plus sombre (marge pour les mips) et on y replie tous les UV.
B = 64; best = None
for y in range(3848, 4088 - B + 1, 8):
    for x in range(0, 2048 - B + 1, 8):
        blk = im[y:y + B, x:x + B]
        if blk[..., 3].max() > 2: continue
        m = blk[..., :3].mean()
        if best is None or m < best[0]: best = (m, x, y)
assert best, 'pas de bloc transparent dans P9'
DARK = ((best[1] + B / 2) / AW, 1 - (best[2] + B / 2) / AH)
print('meurtrieres : bloc noir px', best[1], best[2], 'couleur moyenne', im[best[2]:best[2] + B, best[1]:best[1] + B, :3].mean((0, 1)).round(1))
# ---------------- UV
def vpx(px): return 1 - px / AH
def ucoord(f, p):
    n = f.normal
    if abs(n.y) >= abs(n.x): return p.x if n.y > 0 else -p.x
    return -p.y if n.x > 0 else p.y
# voutes : abscisse curviligne par composante
vf = [f for f in bm.faces if RF[f] == 'voute']; seen = set(); VS = {}
for f0 in vf:
    if f0 in seen: continue
    comp = []; st = [f0]; seen.add(f0)
    while st:
        g = st.pop(); comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in seen and RF.get(h) == 'voute': seen.add(h); st.append(h)
    co = np.array([v.co[:] for g in comp for v in g.verts]); ex = co.max(0) - co.min(0)
    nx = np.mean([abs(g.normal.x) for g in comp]); ny = np.mean([abs(g.normal.y) for g in comp])
    ax = 0 if nx < ny else 1; cr = 1 - ax                         # axe de la voute, axe transversal
    pts = sorted({(round(c[cr], 4), round(c[2], 4)) for c in co}); s = [0.0]
    for a, b in zip(pts[:-1], pts[1:]): s.append(s[-1] + math.dist(a, b))
    sm = dict(zip(pts, s))
    for g in comp: VS[g] = (ax, cr, sm)
# U continu autour des angles : on propage le decalage de U de face en face a travers les aretes montantes, tant que
# les deux faces ont la meme regle de V (meme zone, meme tranche). La couture ne reste qu'ou la boucle se referme.
VERT = ('fond', 'bossage', 'courtine', 'parapet', 'corniche', 'cordon', 'claveaux')
def tang(f):
    t = Vector((0, 0, 1)).cross(f.normal); t.z = 0
    return t.normalized() if t.length > 1e-6 else Vector((1, 0, 0))
def vkey(f):
    r = RF[f]; zs = [v.co.z for v in f.verts]; zmin, zmax = min(zs), max(zs)
    if r == 'bossage': return (r, math.floor(((zmin + zmax) / 2) / 10.08))
    if r == 'courtine': return (r,)
    if r == 'fond': return (r, zmax <= 0.001, round(f.normal.z, 2))
    if r == 'parapet': return (r, zmin > 23.9, abs(f.normal.z) > 0.15, round(zmin, 2) if abs(f.normal.z) > 0.15 else 0)
    return (r, round(zmin, 3))
T_ = {}; C_ = {}
cand = [f for f in bm.faces if RF[f] in VERT and not dec_of.get(f, '').startswith('archivolte')]
cs = set(cand)
for f0 in sorted(cand, key=lambda f: -f.calc_area()):
    if f0 in C_: continue
    T_[f0] = tang(f0); C_[f0] = 0.0; st = [f0]
    while st:
        g = st.pop(); kg = vkey(g)
        for e in g.edges:
            d = e.verts[1].co - e.verts[0].co
            if abs(d.z) < 0.3 * d.length: continue
            for h in e.link_faces:
                if h in cs and h not in C_ and vkey(h) == kg:
                    T_[h] = tang(h); pt = e.verts[0].co
                    C_[h] = T_[g].dot(pt) + C_[g] - T_[h].dot(pt); st.append(h)
for f in bm.faces:
    r = RF[f]; zs = [v.co.z for v in f.verts]; zmin, zmax = min(zs), max(zs); nm = dec_of.get(f)
    for l in f.loops:
        p = l.vert.co
        if r == 'noir': l[uvl].uv = DARK; continue
        if r == 'walk': l[uvl].uv = (p.x / 20.48, p.y / 10.24); continue
        if r == 'voute':
            ax, cr, sm = VS[f]; s = sm[(round(p[cr], 4), round(p.z, 4))]
            l[uvl].uv = (p[ax] / 20.48, vpx(3320 - s * 100)); continue
        if r == 'dessus':
            co = np.array([v.co[:] for v in f.verts]); ex = co.max(0) - co.min(0); a = 0 if ex[0] >= ex[1] else 1; b = 1 - a
            l[uvl].uv = (p[a] / 20.48, vpx(760 - (p[b] - co[:, b].min()) * 100)); continue
        u = ((T_[f].dot(p) + C_[f]) if f in C_ else ucoord(f, p)) / 20.48
        if r == 'fond':
            if zmax <= 0.001 or abs(f.normal.z) < 0.05: s = p.z + 2.0
            else: s = 2.0 + p.z / math.sqrt(max(1e-6, 1 - f.normal.z ** 2))
            l[uvl].uv = (u, vpx(3832 - s * 100))
        elif r == 'bossage':
            k = math.floor(((zmin + zmax) / 2) / 10.08); l[uvl].uv = (u, vpx(1784 - (p.z - 10.08 * k) * 100))
        elif r == 'courtine': l[uvl].uv = (u, vpx(3320 - p.z * 100))
        elif r == 'parapet':
            ref = 24.0 if zmin > 23.9 else 15.0
            if abs(f.normal.z) > 0.15: ref = zmin if zmin - ref > 0.5 else ref
            l[uvl].uv = (u, vpx(248 - min(p.z - ref, 2.4) * 100))
        elif r == 'corniche': l[uvl].uv = (u, vpx(376 - (p.z - zmin) * 100))
        elif r == 'cordon': l[uvl].uv = (u, vpx(440 - (p.z - zmin) * 100))
        elif r == 'claveaux': l[uvl].uv = (u, vpx(504 - (p.z - zmin) * 100))
# bandes d'arc : depliees en ligne droite (U = longueur le long de la courbe, V = largeur de l'anneau)
for nom, fs in D:
    if not nom.startswith('archivolte'): continue
    fs = [f for f in fs if f.is_valid]; tri = [fs[i:i + 3] for i in range(0, len(fs), 3)]; s = 0.0
    for face, ext, inn in tri:
        # arete interieure commune a "face" et "inn" : longueur du segment
        def uvset(f, wfun):
            vs = [l.vert for l in f.loops]
            return vs
        ie = [e for e in face.edges if inn in e.link_faces][0]; L = ie.calc_length()
        a, b = ie.verts
        # ordre le long de la bande : a = debut du segment (le plus proche de la fin du segment precedent)
        if tri.index([face, ext, inn]) == 0: prev = None
        if prev is not None and (b.co - prev).length < (a.co - prev).length: a, b = b, a
        elif prev is None:
            nxt = tri[1][0] if len(tri) > 1 else None
            if nxt and min((a.co - v.co).length for v in nxt.verts) < min((b.co - v.co).length for v in nxt.verts): a, b = b, a
        def along(p): return s + max(0.0, min(L, (p - a.co).dot((b.co - a.co).normalized())))
        wmax = max((v.co - a.co).cross(b.co - a.co).length / L for v in face.verts)
        for l in face.loops:
            w = (l.vert.co - a.co).cross(b.co - a.co).length / L
            l[uvl].uv = (along(l.vert.co) / 20.48, vpx(504 - min(w, 0.48) * 100))
        for g in (ext, inn):
            for l in g.loops:
                d = min((l.vert.co - v.co).length for v in face.verts)          # 0 sur l'arete de la face avant, epaisseur sinon
                l[uvl].uv = (along(l.vert.co) / 20.48, vpx(504 - min(d, 0.48) * 100))
        s += L; prev = b.co.copy()
uv2 = bm.loops.layers.uv.new('UVMap_1')
for f in bm.faces:
    for l in f.loops: l[uv2].uv = l[uvl].uv
# ---------------- aretes vives, coutures, ombrage
for e in bm.edges:
    sh = len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(30)
    e.smooth = not sh
for f in bm.faces: f.smooth = True
nseam = cg.mark_seams(bm, [uvl])
# ---------------- separation pierre / chemin
walk = [f for f in bm.faces if RF[f] == 'walk']
bw = bmesh.new(); uvw = bw.loops.layers.uv.new('UVMap'); uvw2 = bw.loops.layers.uv.new('UVMap_1'); vm = {}
for f in walk:
    nf = bw.faces.new([vm.setdefault(v, bw.verts.new(v.co)) for v in f.verts]); nf.smooth = True
    for l, nl in zip(f.loops, nf.loops): nl[uvw].uv = l[uvl].uv; nl[uvw2].uv = l[uvl].uv
bmesh.ops.delete(bm, geom=walk, context='FACES')
json.dump({'slits': SLITS, 'dark_uv': DARK}, open('/root/w/geo/gh2/gh2_info.json', 'w'))
for f in bm.faces: f.material_index = 0
# ---------------- assemblage : collection D a partir de C
C = bpy.data.collections['C_geometrie_nettoyee']
Dc = cg.dup_collection(C, 'D_reconstruction', sc.collection)
p1 = [c for c in Dc.children if 'piece01' in c.name][0]
objs = [o for o in p1.all_objects if o.type == 'MESH']
stone = [o for o in objs if 'chaine' not in o.name and 'pierre' in o.data.materials[0].name][0]
chem = [o for o in objs if 'chemin' in o.data.materials[0].name][0]
def put(o, b, nm):
    M = o.matrix_world.copy(); M.translation.x += 45.0          # C est decalee de -45 m
    m2 = bpy.data.meshes.new(nm); b.to_mesh(m2); m2.transform(M.inverted())
    if M.to_3x3().determinant() < 0: m2.flip_normals()
    mat = [m for m in o.data.materials]; o.data = m2
    for m in mat: m2.materials.append(m)
    o.name = nm
    t = o.modifiers.new('export_triangles', 'TRIANGULATE'); t.min_vertices = 5; t.quad_method = 'BEAUTY'; t.ngon_method = 'BEAUTY'
    try: t.keep_custom_normals = True
    except Exception: pass
print('corps + decors :', cg.stats_bm(bm) if hasattr(cg, 'stats_bm') else '')
put(stone, bm, 'gatehouse_pierre'); put(chem, bw, 'gatehouse_chemin')
for o in Dc.all_objects:
    if o.parent is None: o.location.x += -45.0
for o in list(tmp.all_objects): bpy.data.objects.remove(o)
for c in (ADD, CUT, tmp):
    try: bpy.data.collections.remove(c)
    except Exception: pass
for m in list(bpy.data.materials):
    if m.name.startswith('role_'): bpy.data.materials.remove(m)
print('pierre', cg.stats(stone.data)); print('chemin', cg.stats(chem.data)); print('coutures', nseam)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
sys.stdout.flush(); os._exit(0)

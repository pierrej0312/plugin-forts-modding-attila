# jerusalem_wall_kit.py - generateur Blender du mur jerusalem_fort_straight (etat intact, 5 LOD) - version 2
#
# Blender 4.2 ou plus, extension "Total War RigidModel" (io_scene_rmv2 1.22.4) installee et activee.
#   Scripting > ouvrir ce fichier > regler CONFIG > Run Script
#   ou : blender --background --python jerusalem_wall_kit.py -- --template "<gabarit .rigid_model_v2>" --out "<dossier>"
#
# Repere et gabarit d'eastern_fort_straight (docs/15) : x -10..10, exterieur -z, sol y 0, chemin de ronde y 15
# (z 0.5..9), parapet y 16.8. La logique vanilla reste valable : rien ne depasse l'enveloppe z -2..9.5.
#
# Sources (docs/14, section 7) : courtine 2,5-3,25 m de moellons grossierement equarris (Boas 2001) ; pas de machicoulis
# continus en 1212 (mamelouks) ; merlons, creneaux, archere de merlon, cordon, corniche, gargouilles, arcades = choix de jeu.
#
# UV : atlas en bandes du bas vers le haut (docs/17), 100 px par metre, U = longueur du mur.

import bpy, bmesh, math, os, sys, random

CONFIG = dict(
    template=r"C:\Users\fck-t\Desktop\attila modding\reference\eastern_fort_straight\game_files\eastern_fort_straight_piece01_destruct01.rigid_model_v2",
    out_dir=r"",
    key="jerusalem_fort_straight",
    # gabarit (ne pas changer sans changer la logique)
    length=20.0, walk_y=15.0, inner_z=9.3, outer_z=-0.1, talus_z=-2.0, talus_top_y=2.5, buried_y=-2.0,
    end_strip=2.0, end_strip_low_y=11.0,
    # parapet
    parapet_inner_z=0.6, sill_y=16.0, merlon_top_y=16.8,
    crenel_period=4.0, crenel_width=1.0, crenel_center_offset=2.0,     # NON SOURCE
    merlon_cap_h=0.14, merlon_cap_over=0.04, merlon_jitter=0.06, seed=1212,
    arrow_slit=True, slit_w=0.12, slit_y0=16.15, slit_y1=16.6,          # archere de merlon : choix de jeu
    inner_lip_y=15.2, inner_lip_z=9.0,
    # details exterieurs
    cordon_y0=2.5, cordon_y1=2.8, cordon_proj=0.12,
    corniche_y0=14.75, corniche_proj=0.15,
    gargoyles_x=(-4.0, 4.0), gargoyle_len=0.6,
    # courtine et arcades
    curtain_thickness=3.25, use_arcades=True,
    pier_width=1.2, pier_period=4.0, arch_spring_y=8.0, arch_face_depth=0.6,
    # arcades ouvertes (piece01 citadelle et enceinte _arches, et murs a voutes de la citadelle) : arches de meme ouverture
    # separees par des trumeaux de mur plein (retours du 2026-11-29 : « arches trop serrees », « plus espacees, mur entre ») ;
    # choix de jeu. pier_width / pier_period restent pour l'arcature aveugle de la piece etroite.
    arch_opening=5.5, arch_period_target=9.0, trumeau_min=2.0,
    ring_width=0.35, ring_proj=0.06, impost_h=0.25, impost_proj=0.08,
    slab_bottom_y=14.2, bevel=0.04,
    # UV
    px_per_m=100.0, atlas_w=2048, atlas_h=4096, walk_tile=4.0, uv1_tile=8.0,
)

# Bandes de l'atlas, du bas (v = 0) vers le haut : (debut px, hauteur px). Voir docs/17.
BANDS = {
    "fond":          (0, 512),     # 1 fondations / talus, gros blocs de remploi
    "cordon":        (512, 128),   # 2 cordon
    "courtine_bas":  (640, 768),   # 3a courtine, moellons (bas, plus sale)
    "courtine_haut": (1408, 768),  # 3b courtine, moellons (haut)
    "bossage":       (2176, 512),  # 4 bossage : tours, angles, remplois
    "haut":          (2688, 256),  # 5 haut de mur : corniche, gargouilles
    "parapet":       (2944, 512),  # 6 parapet, merlons
    "arc":           (3456, 256),  # 7 arcs : claveaux, intrados
    "pile":          (3712, 256),  # 8 piles et chaines d'angle
}
# hauteur (m, repere du jeu) ou commence chaque bande sur les faces verticales
BAND_Y0 = {"fond": -2.0, "cordon": 2.5, "courtine_bas": 2.8, "courtine_haut": 8.6, "bossage": 0.0,
           "haut": 14.6, "parapet": 15.0, "arc": 0.0, "pile": -2.0}

LODS = [  # distance, segments d'arc, merlons, arcades, details
    (100.0, 12, True, True, True),
    (200.0, 8, True, True, True),
    (400.0, 4, True, True, False),
    (500.0, 2, False, True, False),
    (1000.0, 0, False, False, False),
]

SINK = 0.02

ROLE_IDS = {r: i for i, r in enumerate(list(BANDS) + ["walk", "bois"])}
ROLE_NAMES = {i: r for r, i in ROLE_IDS.items()}

def g2b(p):  # repere du jeu -> Blender (comme io_scene_rmv2.utils.game_to_blender_v)
    return (-p[0], -p[2], p[1])
def b2g(c):
    return (-c[0], c[2], -c[1])

class Builder:
    def __init__(s):
        s.bm = bmesh.new()
        s.role_layer = s.bm.faces.layers.int.new("role")
        s.hint_layer = s.bm.faces.layers.int.new("sens"); s.hints = [None]
    def poly(s, pts, role, facing=None):
        """facing : direction (repere du jeu) vers laquelle la face doit regarder ; imposee apres le recalcul des normales
        (recalc_face_normals se trompe sur les surfaces ouvertes : voutes, parois de passage)"""
        vs = [s.bm.verts.new(g2b(p)) for p in pts]
        try:
            f = s.bm.faces.new(vs); f[s.role_layer] = ROLE_IDS[role]
            if facing is not None:
                s.hints.append(tuple(facing)); f[s.hint_layer] = len(s.hints) - 1
        except ValueError:
            pass
    def box(s, x0, x1, y0, y1, z0, z1, role, faces="all", bevel=0.0):
        if bevel > 0:
            return s.bevel_box(x0, x1, y0, y1, z0, z1, role, bevel)
        P = lambda x, y, z: (x, y, z)
        F = {
            "-z": [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)],
            "+z": [P(x1, y0, z1), P(x0, y0, z1), P(x0, y1, z1), P(x1, y1, z1)],
            "+y": [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)],
            "-y": [P(x0, y0, z1), P(x1, y0, z1), P(x1, y0, z0), P(x0, y0, z0)],
            "-x": [P(x0, y0, z1), P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1)],
            "+x": [P(x1, y0, z0), P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0)],
        }
        HB = {"-z": (0, 0, -1), "+z": (0, 0, 1), "+y": (0, 1, 0), "-y": (0, -1, 0), "-x": (-1, 0, 0), "+x": (1, 0, 0)}
        for k, f in F.items():
            if faces == "all" or k in faces:
                s.poly(f, role, facing=HB[k])
    def bevel_box(s, x0, x1, y0, y1, z0, z1, role, off):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            gx = x0 if v.co.x < 0 else x1; gy = y0 if v.co.y < 0 else y1; gz = z0 if v.co.z < 0 else z1
            v.co = g2b((gx, gy, gz))
        off = min(off, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
        bmesh.ops.bevel(t, geom=list(t.edges), offset=off, segments=1, affect='EDGES', profile=0.5)
        m = {}
        for v in t.verts:
            m[v] = s.bm.verts.new(v.co)
        for f in t.faces:
            try:
                nf = s.bm.faces.new([m[v] for v in f.verts]); nf[s.role_layer] = ROLE_IDS[role]
            except ValueError:
                pass
        t.free()
    def prism_x(s, x0, x1, prof, roles, caps=True):
        for i in range(len(prof)):
            (ya, za), (yb, zb) = prof[i], prof[(i + 1) % len(prof)]
            s.poly([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], roles[i])
        if caps:
            s.poly([(x0, y, z) for y, z in prof], roles[-1])
            s.poly([(x1, y, z) for y, z in reversed(prof)], roles[-1])
    def prism_z(s, z0, z1, prof, edge_role, cap_role, caps=(True, True)):
        """Profil (x, y) ferme, extrude le long de z (escaliers, rampes, pieces de bois)."""
        for i in range(len(prof)):
            (xa, ya), (xb, yb) = prof[i], prof[(i + 1) % len(prof)]
            s.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], edge_role)
        if caps[0]: s.poly([(x, y, z0) for x, y in reversed(prof)], cap_role)
        if caps[1]: s.poly([(x, y, z1) for x, y in prof], cap_role)
    def finish(s, name, C):
        bm = s.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            h = f[s.hint_layer]
            if h:
                n = b2g(f.normal); w = s.hints[h]
                if n[0] * w[0] + n[1] * w[1] + n[2] * w[2] < 0: f.normal_flip()
        uv0 = bm.loops.layers.uv.new("UVMap"); uv1 = bm.loops.layers.uv.new("UVMap.001")
        W, H, ppm = C["atlas_w"], C["atlas_h"], C["px_per_m"]
        for f in bm.faces:
            role = ROLE_NAMES[f[s.role_layer]]
            n = b2g(f.normal); ax = max(range(3), key=lambda i: abs(n[i]))
            G = [b2g(l.vert.co) for l in f.loops]
            for l, (x, y, z) in zip(f.loops, G):
                l[uv1].uv = (x / C["uv1_tile"], z / C["uv1_tile"]) if ax == 1 else ((x if ax == 2 else z) / C["uv1_tile"], y / C["uv1_tile"])
                if role == "walk":
                    l[uv0].uv = (x / C["walk_tile"], z / C["walk_tile"]); continue
                if role == "bois":  # texture bois provisoire (walkway) : projection simple, 2 m par repetition
                    a, b = [(z, y), (x, z), (x, y)][ax]
                    l[uv0].uv = (a / 2.0, b / 2.0); continue
                v0, hp = BANDS[role]
                if ax == 2:      # face tournee vers +-z : U = x
                    u = (x if n[2] < 0 else -x) * ppm / W; vin = (y - BAND_Y0[role]) * ppm
                elif ax == 0:    # face tournee vers +-x : U = z
                    u = (z if n[0] > 0 else -z) * ppm / W; vin = (y - BAND_Y0[role]) * ppm
                else:            # dessus / dessous : U = x, V = profondeur
                    zmin = min(g[2] for g in G); u = x * ppm / W; vin = (z - zmin) * ppm
                vin = max(0.5, min(hp - 0.5, vin))
                l[uv0].uv = (u, (v0 + vin) / H)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        return bpy.data.objects.new(name, me)

def arch_points(x0, x1, y_spring, segs):
    span = x1 - x0
    if segs <= 1:
        return [(x0, y_spring), (x1, y_spring)]
    half = max(segs // 2, 1); pts = []
    for i in range(half + 1):
        a = math.pi - (math.pi / 3) * i / half
        pts.append((x1 + span * math.cos(a), y_spring + span * math.sin(a)))
    for i in range(half - 1, -1, -1):
        a = (math.pi / 3) * i / half
        pts.append((x0 + span * math.cos(a), y_spring + span * math.sin(a)))
    return pts

# ---------------------------------------------------------------- parapet
def parapet(b, C, x0, x1, merlons, details, rustic=False):
    zo, zi = C["outer_z"], C["parapet_inner_z"]
    b.box(x0, x1, C["walk_y"], C["sill_y"], zo, zi, "parapet")
    if not merlons:
        b.box(x0, x1, C["sill_y"], C["merlon_top_y"], zo, zi, "parapet")
        return
    per, w, off = C["crenel_period"], C["crenel_width"], C["crenel_center_offset"]
    cuts = sorted((off + k * per - w / 2, off + k * per + w / 2) for k in range(-8, 9))
    spans, x = [], x0
    for a, c in cuts:
        if c <= x0 or a >= x1: continue
        if a > x: spans.append((x, min(a, x1)))
        x = max(x, c)
    if x < x1: spans.append((x, x1))
    for a, c in spans:
        centre = round((a + c) / 2, 2)
        jit = random.Random(C["seed"] + int(centre * 100)).uniform(-1, 1) * C["merlon_jitter"] if details else 0.0
        top = C["merlon_top_y"] + jit
        cap0 = top - C["merlon_cap_h"]
        full = (c - a) > 2.0  # merlon entier (pas un bout coupe a la jonction)
        if rustic:
            b.box(a, c, C["sill_y"], top, zo, zi, "parapet")
            continue
        if details and C["arrow_slit"] and full:
            xm = (a + c) / 2; s0, s1 = xm - C["slit_w"] / 2, xm + C["slit_w"] / 2
            b.box(a, s0, C["sill_y"], cap0, zo, zi, "parapet")
            b.box(s1, c, C["sill_y"], cap0, zo, zi, "parapet")
            b.box(s0, s1, C["sill_y"], C["slit_y0"], zo, zi, "parapet")
            b.box(s0, s1, C["slit_y1"], cap0, zo, zi, "parapet")
        else:
            b.box(a, c, C["sill_y"], cap0, zo, zi, "parapet")
        if details:
            o = C["merlon_cap_over"]
            # le chaperon ne deborde pas au-dela des bouts de piece (jonctions)
            b.box(max(a - o, x0), min(c + o, x1), cap0, top, zo - o, zi + o, "parapet", bevel=C["bevel"])
        else:
            b.box(a, c, cap0, top, zo, zi, "parapet")

# ---------------------------------------------------------------- pieces
def build_piece01(C, segs, merlons, arcades, details):
    L = C["length"] / 2; e = L - C["end_strip"]
    stone, walk = Builder(), Builder()
    ci = C["outer_z"] + C["curtain_thickness"]
    arc_on = C["use_arcades"] and arcades
    body_inner = ci if arc_on else C["inner_z"]
    oz = C["outer_z"]
    # profil de la courtine, coupe en bandes du bas vers le haut sur la face exterieure
    prof = [(C["buried_y"], C["talus_z"]), (0.0, C["talus_z"]), (C["talus_top_y"], oz),
            (BAND_Y0["courtine_haut"], oz), (BAND_Y0["haut"], oz), (C["walk_y"], oz),
            (C["walk_y"], C["parapet_inner_z"]), (C["walk_y"] - SINK, C["parapet_inner_z"]),
            (C["walk_y"] - SINK, body_inner), (C["buried_y"], body_inner)]
    # le dessus de la maconnerie est 2 cm sous le chemin de ronde (evite le scintillement avec la surface walkway)
    roles = ["fond", "fond", "courtine_bas", "courtine_haut", "haut", "parapet", "parapet", "parapet", "courtine_bas", "fond", "courtine_bas"]
    stone.prism_x(-L, L, prof, roles)
    if details:
        stone.box(-L, L, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
        stone.box(-L, L, C["corniche_y0"], C["walk_y"], oz - C["corniche_proj"], oz, "haut", bevel=C["bevel"])
        for gx in C["gargoyles_x"]:
            stone.box(gx - 0.13, gx + 0.13, C["corniche_y0"] - 0.22, C["corniche_y0"] - 0.02,
                      oz - C["gargoyle_len"], oz, "haut", bevel=0.02)
    if arc_on:
        stone.box(-L, L, C["slab_bottom_y"], C["walk_y"] - SINK, ci, C["inner_z"], "courtine_haut")
        # arches de meme ouverture, trumeaux de mur plein entre elles ; la piece commence et finit par un demi-trumeau,
        # donc l'espacement reste regulier quand les pieces se suivent (20 m : 2 arches de 5,5 m, trumeaux de 4,5 m)
        OUV = C["arch_opening"]; n = int(round(C["length"] / C["arch_period_target"]))
        while n > 0 and C["length"] / n - OUV < C["trumeau_min"]: n -= 1
        assert OUV <= (C["slab_bottom_y"] - C["arch_spring_y"]) / math.sin(math.pi / 3) - 2 * C["ring_width"] - 0.2  # claveaux sous la dalle
        p = C["length"] / n
        bays = [(-L + (k + 0.5) * p - OUV / 2, -L + (k + 0.5) * p + OUV / 2) for k in range(n)]
        edges = [-L] + [x for ab in bays for x in ab] + [L]
        for a, b in zip(edges[0::2], edges[1::2]):        # trumeaux, textures comme la courtine (bandes de l'atlas)
            fc = ["+z"] + (["-x"] if a > -L else []) + (["+x"] if b < L else [])
            for y0, y1, role in ((C["buried_y"], BAND_Y0["courtine_bas"], "fond"), (BAND_Y0["courtine_bas"], BAND_Y0["courtine_haut"], "courtine_bas"),
                                 (BAND_Y0["courtine_haut"], C["slab_bottom_y"], "courtine_haut")):
                stone.box(a, b, y0, y1, ci, C["inner_z"], role, faces=fc)
        for a, b in bays:
            if details:  # impostes a la naissance, des deux cotes de l'arche, sur toute la profondeur de la baie
                ip = C["impost_proj"]
                for ia, ib in ((max(a - 0.6, -L), a + ip), (b - ip, min(b + 0.6, L))):
                    stone.box(ia, ib, C["arch_spring_y"] - C["impost_h"], C["arch_spring_y"], ci, C["inner_z"] + ip, "pile", bevel=0.02)
            sg = max(segs, 2)
            ap = arch_points(a, b, C["arch_spring_y"], sg)
            top = C["slab_bottom_y"]; z0, z1 = C["inner_z"] - C["arch_face_depth"], C["inner_z"]
            for (xa, ya), (xb, yb) in zip(ap[:-1], ap[1:]):
                stone.poly([(xa, ya, z1), (xb, yb, z1), (xb, top, z1), (xa, top, z1)], "courtine_haut")
                stone.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], "arc")
                stone.poly([(xa, ya, ci), (xb, yb, ci), (xb, yb, z0), (xa, ya, z0)], "arc")
            stone.poly([(a, C["buried_y"], ci), (b, C["buried_y"], ci)] + [(x, y, ci) for x, y in reversed(ap)], "courtine_bas")
            if details:  # rouleau de claveaux en saillie
                rw, rp = C["ring_width"], C["ring_proj"]
                op = arch_points(a - rw, b + rw, C["arch_spring_y"], sg)
                zr = z1 + rp
                for (ia, ja), (ib2, jb), (oa, pa), (ob, pb) in zip(ap[:-1], ap[1:], op[:-1], op[1:]):
                    stone.poly([(ia, ja, zr), (oa, pa, zr), (ob, pb, zr), (ib2, jb, zr)], "arc")
                    stone.poly([(oa, pa, z1), (ob, pb, z1), (ob, pb, zr), (oa, pa, zr)], "arc")
                    stone.poly([(ib2, jb, z1), (ia, ja, z1), (ia, ja, zr), (ib2, jb, zr)], "arc")
    # chemin de ronde (texture walkway), sans les bouts
    wy = C["walk_y"]
    walk.poly([(-e, wy, C["parapet_inner_z"]), (e, wy, C["parapet_inner_z"]), (e, wy, C["inner_lip_z"]), (-e, wy, C["inner_lip_z"])], "walk")
    walk.poly([(-L, wy, 3.0), (-e, wy, 3.0), (-e, wy, C["inner_lip_z"]), (-L, wy, C["inner_lip_z"])], "walk")
    walk.poly([(e, wy, 3.0), (L, wy, 3.0), (L, wy, C["inner_lip_z"]), (e, wy, C["inner_lip_z"])], "walk")
    stone.box(-L, L, wy, C["inner_lip_y"], C["inner_lip_z"], C["inner_z"], "parapet")
    parapet(stone, C, -e, e, merlons, details)
    return stone, walk

def build_end(C, side, merlons, details):
    L = C["length"] / 2; e = L - C["end_strip"]
    x0, x1 = (-L, -e) if side < 0 else (e, L)
    stone, walk = Builder(), Builder()
    stone.box(x0, x1, C["end_strip_low_y"], C["walk_y"], C["outer_z"], C["parapet_inner_z"], "courtine_haut")
    stone.box(x0, x1, C["end_strip_low_y"], C["walk_y"] - SINK, C["parapet_inner_z"], 3.0, "courtine_haut")
    walk.poly([(x0, C["walk_y"], C["parapet_inner_z"]), (x1, C["walk_y"], C["parapet_inner_z"]), (x1, C["walk_y"], 3.0), (x0, C["walk_y"], 3.0)], "walk")
    parapet(stone, C, x0, x1, merlons, details)
    return stone, walk

# ================================================================ ENCEINTE (chemin de ronde etroit, logique jerusalem_wall_logic.py)
# Courtine 3,25 m en moellons (Boas 2001), face exterieure identique au vanilla (talus, parapet, accostage a z 0),
# chemin de ronde z 0.6..3.15, pas de cordon ni de corniche, parapet rustique (merlons sans chaperon).
STAIR = dict(xA0=-7.2, xMid=6.5, landing_x1=9.7, xB1=-6.2, xTop0=-9.5, zB1=12.3, zA1=15.3, y_mid=7.5, y_top=15.0,   # volees de 3 m
             riser=0.25, rail_h=1.0, rail_t=0.3)   # memes valeurs que SW dans jerusalem_wall_logic.py (gabarit vanilla)

def enceinte_body(st, C, ci, x0, x1, low_y=None, caps=True):
    oz, pi, wy = C["outer_z"], C["parapet_inner_z"], C["walk_y"]
    if low_y is None:
        prof = [(C["buried_y"], C["talus_z"]), (0.0, C["talus_z"]), (C["talus_top_y"], oz), (BAND_Y0["courtine_haut"], oz),
                (wy, oz), (wy, pi), (wy - SINK, pi), (wy - SINK, ci), (BAND_Y0["courtine_haut"], ci), (C["buried_y"], ci)]
        roles = ["fond", "fond", "courtine_bas", "courtine_haut", "parapet", "parapet", "parapet", "courtine_haut", "courtine_bas", "fond", "courtine_bas"]
    else:
        prof = [(C["buried_y"], C["talus_z"]), (0.0, C["talus_z"]), (C["talus_top_y"], oz), (BAND_Y0["courtine_haut"], oz),
                (low_y, oz), (low_y, ci), (BAND_Y0["courtine_haut"], ci), (C["buried_y"], ci)]
        roles = ["fond", "fond", "courtine_bas", "courtine_haut", "courtine_haut", "courtine_haut", "courtine_bas", "fond", "courtine_bas"]
    st.prism_x(x0, x1, prof, roles, caps=caps)

def blind_arcade(st, C, ci, segs, details, x0=-8.0, x1=8.0):
    """Arcature aveugle sur la face cote ville (decor : les unites n'y entrent pas)."""
    depth, spring, top = 0.4, 4.0, 8.0
    z1 = ci + depth
    pw, per = C["pier_width"], C["pier_period"]
    xs = [-10.0 + per * k for k in range(6)]
    for xc in xs:
        a, b = max(xc - pw / 2, -10.0), min(xc + pw / 2, 10.0)
        st.box(a, b, C["buried_y"], top, ci, z1, "pile", bevel=C["bevel"] if (details and (b - a) > pw * 0.9) else 0.0)
    for k in range(5):
        a, b = xs[k] + pw / 2, xs[k + 1] - pw / 2
        ap = arch_points(a, b, spring, max(segs, 2))
        for (xa, ya), (xb, yb) in zip(ap[:-1], ap[1:]):
            st.poly([(xa, ya, z1), (xb, yb, z1), (xb, top, z1), (xa, top, z1)], "arc")
            st.poly([(xa, ya, ci), (xb, yb, ci), (xb, yb, z1), (xa, ya, z1)], "arc")
        st.poly([(a, top, ci), (b, top, ci), (b, top, z1), (a, top, z1)], "arc")
        if details:
            rw, rp = C["ring_width"], C["ring_proj"]
            op = arch_points(a - rw, b + rw, spring, max(segs, 2)); zr = z1 + rp
            for (ia, ja), (ib2, jb), (oa, pa), (ob, pb) in zip(ap[:-1], ap[1:], op[:-1], op[1:]):
                st.poly([(ia, ja, zr), (oa, pa, zr), (ob, pb, zr), (ib2, jb, zr)], "arc")
                st.poly([(oa, pa, z1), (ob, pb, z1), (ob, pb, zr), (oa, pa, zr)], "arc")
                st.poly([(ib2, jb, z1), (ia, ja, z1), (ia, ja, zr), (ib2, jb, zr)], "arc")

def stair_profiles(steps):
    """Profils (x, y) des deux volees. Le dessus de chaque marche passe par la pente des plateformes logiques
    (milieu de marche sur la rampe), pour que les unites ne s'enfoncent pas de plus d'une demi-contremarche."""
    s = STAIR
    if steps:
        nA = max(1, int(round(s["y_mid"] / s["riser"]))); nB = max(1, int(round((s["y_top"] - s["y_mid"]) / s["riser"])))
        dxa, dya = (s["xMid"] - s["xA0"]) / nA, s["y_mid"] / nA
        pa = [(s["xA0"], -0.5)]
        for i in range(nA):
            h = (i + 0.5) * dya; pa += [(s["xA0"] + i * dxa, h), (s["xA0"] + (i + 1) * dxa, h)]
        pa += [(s["xMid"], s["y_mid"])]
        dxb, dyb = (s["xMid"] - s["xB1"]) / nB, (s["y_top"] - s["y_mid"]) / nB
        pb = [(s["xTop0"], -0.5), (s["xTop0"], s["y_top"]), (s["xB1"], s["y_top"])]
        for i in range(nB):
            h = s["y_top"] - (i + 0.5) * dyb; pb += [(s["xB1"] + i * dxb, h), (s["xB1"] + (i + 1) * dxb, h)]
        pb += [(s["xMid"], s["y_mid"])]
    else:
        pa = [(s["xA0"], -0.5), (s["xA0"], 0.0), (s["xMid"], s["y_mid"])]
        pb = [(s["xTop0"], -0.5), (s["xTop0"], s["y_top"]), (s["xB1"], s["y_top"]), (s["xMid"], s["y_mid"])]
    pa += [(s["landing_x1"], s["y_mid"]), (s["landing_x1"], -0.5)]
    pb += [(s["landing_x1"], s["y_mid"]), (s["landing_x1"], -0.5)]
    # retirer les points doubles consecutifs
    clean = lambda P: [p for k, p in enumerate(P) if k == 0 or (abs(p[0] - P[k - 1][0]) > 1e-6 or abs(p[1] - P[k - 1][1]) > 1e-6)]
    return clean(pa), clean(pb)

def stairs_stone(st, C, ci, steps, detail):
    s = STAIR
    pa, pb = stair_profiles(steps)
    st.prism_z(ci, s["zB1"], pb, "fond", "courtine_bas", caps=(False, True))
    st.prism_z(s["zB1"], s["zA1"], pa, "fond", "courtine_bas", caps=(False, False))   # flanc couvert par le garde-corps
    # garde-corps maconne cote ville et au bout du palier
    rh, rt = s["rail_h"], s["rail_t"]
    rail = [(s["xA0"], -0.5), (s["xA0"], rh), (s["xMid"], s["y_mid"] + rh), (s["landing_x1"] + 0.25, s["y_mid"] + rh), (s["landing_x1"] + 0.25, -0.5)]
    st.prism_z(s["zA1"], s["zA1"] + rt, rail, "courtine_bas", "courtine_bas")
    st.box(s["landing_x1"], s["landing_x1"] + 0.25, -0.5, s["y_mid"] + rh, ci, s["zA1"], "courtine_bas")
    if detail:  # garde-corps de la volee haute, cote vide (au-dessus de la volee A)
        railb = [(s["xB1"], s["y_top"] + rh), (s["xB1"], s["y_top"]), (s["xMid"], s["y_mid"]), (s["xMid"], s["y_mid"] + rh)]
        st.prism_z(s["zB1"] - 0.25, s["zB1"], railb, "courtine_bas", "courtine_bas")

def sloped_beam(b, xa, ya, xb, yb, h, z0, z1, role="bois"):
    dx, dy = xb - xa, yb - ya; L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * h, dx / L * h
    b.prism_z(z0, z1, [(xa, ya), (xb, yb), (xb + nx, yb + ny), (xa + nx, ya + ny)], role, role)

def stairs_wood(wd, C, ci, steps, detail):
    s = STAIR; t = 0.07
    def flight(x0, y0, x1, y1, za, zb, n):
        sloped_beam(wd, x0, y0 - 0.35, x1, y1 - 0.35, 0.3, za, za + 0.12)   # limons
        sloped_beam(wd, x0, y0 - 0.35, x1, y1 - 0.35, 0.3, zb - 0.12, zb)
        if steps:
            for i in range(n):
                xa = x0 + (x1 - x0) * i / n; xb = x0 + (x1 - x0) * (i + 1) / n
                y = y0 + (y1 - y0) * (i + 0.5) / n + t / 2
                lo, hi = min(xa, xb), max(xa, xb)
                wd.box(lo, hi, y - t, y, za, zb, "bois")
        else:
            sloped_beam(wd, x0, y0, x1, y1, t, za, zb)
    nA = int(round(s["y_mid"] / s["riser"])); nB = int(round((s["y_top"] - s["y_mid"]) / s["riser"]))
    flight(s["xA0"], 0.0, s["xMid"], s["y_mid"], s["zB1"], s["zA1"], nA)
    flight(s["xMid"], s["y_mid"], s["xB1"], s["y_top"], ci, s["zB1"], nB)
    # paliers en planches sur poutres
    wd.box(s["xMid"], s["landing_x1"], s["y_mid"] - 0.25, s["y_mid"], ci, s["zA1"], "bois")
    wd.box(s["xTop0"], s["xB1"], s["y_top"] - 0.25, s["y_top"], ci, s["zB1"], "bois")
    if detail:
        posts = [(s["xMid"] + 0.1, s["y_mid"], s["zA1"] - 0.2), (s["landing_x1"] - 0.2, s["y_mid"], s["zA1"] - 0.2),
                 (s["landing_x1"] - 0.2, s["y_mid"], ci + 0.1), (s["xTop0"] + 0.1, s["y_top"], s["zB1"] - 0.2),
                 (s["xB1"] - 0.2, s["y_top"], s["zB1"] - 0.2), (0.4, 7.5 + (0.4 - s["xMid"]) / (s["xB1"] - s["xMid"]) * 7.5, s["zB1"] - 0.2),
                 (-3.0, (-3.0 - s["xA0"]) / (s["xMid"] - s["xA0"]) * s["y_mid"], s["zA1"] - 0.2),
                 (2.0, (2.0 - s["xA0"]) / (s["xMid"] - s["xA0"]) * s["y_mid"], s["zA1"] - 0.2)]
        for x, ytop, z in posts:
            wd.box(x - 0.1, x + 0.1, -0.3, ytop - 0.25, z - 0.1, z + 0.1, "bois")
        # main courante
        sloped_beam(wd, s["xA0"], 1.0, s["xMid"], s["y_mid"] + 1.0, 0.08, s["zA1"] - 0.08, s["zA1"])
        sloped_beam(wd, s["xMid"], s["y_mid"] + 1.0, s["xB1"], s["y_top"] + 1.0, 0.08, s["zB1"] - 0.08, s["zB1"])
        for x in (s["xA0"], s["xMid"], s["landing_x1"] - 0.05):
            yb = 0.0 if x == s["xA0"] else s["y_mid"]
            wd.box(x - 0.05, x + 0.05, yb, yb + 1.0, s["zA1"] - 0.1, s["zA1"], "bois")

def hoardings(wd, C, lod):
    """Hourds exterieurs sur poutres (decor, sans collision ni plateforme). Choix de jeu : non attestes a Jerusalem."""
    oz = C["outer_z"]; zf = -1.6; yb = 14.75; yf = 15.05; ytop = 17.3; L = C["length"] / 2
    if lod <= 1:
        for k in range(21):  # poutres engagees dans les trous de boulin
            x = -10.0 + k * 1.0
            a, b = max(x - 0.1, -L), min(x + 0.1, L)
            wd.box(a, b, yb - 0.2, yb, zf - 0.1, oz + 0.3, "bois")
        for k in range(11):  # contrefiches
            x = -10.0 + k * 2.0
            a, b = max(x - 0.07, -L), min(x + 0.07, L)
            wd.prism_x(a, b, [(13.2, oz), (13.45, oz), (yb - 0.2, zf + 0.2), (yb - 0.45, zf + 0.2)], ["bois"] * 5)
    if lod <= 3:
        wd.box(-L, L, yb, yf, zf, oz, "bois")                                 # plancher (assommoirs non modelises)
        # bardage avant avec une ouverture de tir face a chaque creneau
        per, off, w = C["crenel_period"], C["crenel_center_offset"], 0.5
        cuts = sorted(off + k * per for k in range(-3, 4))
        x = -L
        for c in cuts:
            a, b = c - w / 2, c + w / 2
            if b <= -L or a >= L: continue
            wd.box(max(x, -L), max(min(a, L), -L), yf, ytop, zf, zf + 0.08, "bois")
            wd.box(max(a, -L), min(b, L), yf, 15.9, zf, zf + 0.08, "bois")
            wd.box(max(a, -L), min(b, L), 16.5, ytop, zf, zf + 0.08, "bois")
            x = b
        if x < L: wd.box(x, L, yf, ytop, zf, zf + 0.08, "bois")
    if lod <= 4:
        # toit en appentis, du bardage jusqu'au-dessus du parapet
        wd.prism_x(-L, L, [(ytop, zf - 0.25), (ytop + 0.1, zf - 0.25), (18.45, 0.75), (18.35, 0.75)], ["bois"] * 5)

def walk_roof(wd, C, lod):
    """Abri en charpente sur le chemin de ronde (reference : decor de Kingdom of Heaven, choix de jeu, non atteste).
    Decor sans collision ni plateforme. Poteaux derriere les merlons (x = 0 mod 4, z 0.8) et sur le bord interieur (z 9.05),
    pour ne pas tomber dans les rangees de lignes de tir (z 1.5 / 2.5 / 3.5)."""
    L = C["length"] / 2; wy = C["walk_y"]
    zo, zi = 0.85, 9.05                 # rangees de poteaux
    yo, yi = 19.2, 18.4                 # hauteur du toit cote parapet / cote ville (pente vers la ville)
    xs = [-8.0, -4.0, 0.0, 4.0, 8.0]
    def yroof(z): return yo + (yi - yo) * (z - zo) / (zi - zo)
    if lod <= 2:
        for x in xs:
            for z in (zo, zi):
                wd.box(x - 0.12, x + 0.12, wy, yroof(z) - 0.25, z - 0.12, z + 0.12, "bois")
            # poutre transversale + contrefiches
            wd.prism_x(x - 0.1, x + 0.1, [(yroof(zo) - 0.25, zo - 0.2), (yroof(zo) - 0.5, zo - 0.2), (yroof(zi) - 0.5, zi + 0.2), (yroof(zi) - 0.25, zi + 0.2)], ["bois"] * 5)
            for z0, z1 in ((zo, zo + 1.2), (zi, zi - 1.2)):
                wd.prism_x(x - 0.06, x + 0.06, [(yroof(z0) - 1.4, z0), (yroof(z0) - 1.2, z0), (yroof(z1) - 0.5, z1), (yroof(z1) - 0.7, z1)], ["bois"] * 5)
        for z in (zo, (zo + zi) / 2, zi):   # pannes
            wd.box(-L, L, yroof(z) - 0.25, yroof(z) - 0.05, z - 0.1, z + 0.1, "bois")
    elif lod == 3:
        for x in xs:
            for z in (zo, zi):
                wd.box(x - 0.12, x + 0.12, wy, yroof(z) - 0.05, z - 0.12, z + 0.12, "bois")
    if lod <= 4:   # couverture en planches, debord de 0.4 m
        za, zb = zo - 0.45, zi + 0.45
        wd.prism_x(-L, L, [(yroof(za), za), (yroof(za) + 0.08, za), (yroof(zb) + 0.08, zb), (yroof(zb), zb)], ["bois"] * 5)

def stairs_door(st, wd, C, ci, steps, detail):
    """Volee en pierre contre le mur jusqu'au palier (y 7.5), porte en arc brise dans le mur ; la montee au chemin de ronde
    se fait par teleportation (tuyaux WallDoorTeleport, logique 'wide_door' de jerusalem_wall_logic.py)."""
    s = STAIR; z1 = s["zB1"]
    pa, _ = stair_profiles(steps)
    st.prism_z(ci, z1, pa, "fond", "courtine_bas", caps=(False, False))
    rh, rt = s["rail_h"], s["rail_t"]
    rail = [(s["xA0"], -0.5), (s["xA0"], rh), (s["xMid"], s["y_mid"] + rh), (s["landing_x1"] + 0.25, s["y_mid"] + rh), (s["landing_x1"] + 0.25, -0.5)]
    st.prism_z(z1, z1 + rt, rail, "courtine_bas", "courtine_bas")
    st.box(s["landing_x1"], s["landing_x1"] + 0.25, -0.5, s["y_mid"] + rh, ci, z1, "courtine_bas")
    # porte : encadrement en arc brise en saillie + vantail en bois
    xc, w, y0, hs = 8.1, 2.0, s["y_mid"], 2.0           # largeur 2 m (6 tuyaux), piedroits 2 m, sommet a ~11.2
    a, b = xc - w / 2, xc + w / 2
    segs = 8 if detail else 4
    ap = arch_points(a, b, y0 + hs, segs)
    outline = [(a, y0)] + ap + [(b, y0)]
    fw, fp = 0.3, 0.15                                   # encadrement : largeur, saillie
    op = arch_points(a - fw, b + fw, y0 + hs, segs)
    outer = [(a - fw, y0)] + op + [(b + fw, y0)]
    zf = ci + fp
    for (ia, ja), (ib, jb), (oa, pa_), (ob, pb) in zip(outline[:-1], outline[1:], outer[:-1], outer[1:]):
        st.poly([(ia, ja, zf), (oa, pa_, zf), (ob, pb, zf), (ib, jb, zf)], "arc")
        st.poly([(oa, pa_, ci), (ob, pb, ci), (ob, pb, zf), (oa, pa_, zf)], "arc")
        st.poly([(ib, jb, ci), (ia, ja, ci), (ia, ja, zf), (ib, jb, zf)], "arc")
    wd.poly([(x, y, ci + 0.03) for x, y in reversed(outline)], "bois")          # vantail
    if detail:
        for k in (1, 2):                                                        # pentures
            yy = y0 + 0.5 * k + 0.2
            wd.box(a + 0.05, b - 0.05, yy, yy + 0.08, ci + 0.03, ci + 0.07, "bois")

def build_enceinte(C, variant, li, segs, merlons, details):
    """Enceinte. Par defaut gabarit vanilla (mur plein jusqu'a z 9.3, chemin de ronde 8.5 m, logique d'eastern_fort_straight) ;
    variant["narrow"] : piece d'essai a chemin de ronde etroit (courtine 3,25 m, logique 'narrow')."""
    L = C["length"] / 2; e = L - C["end_strip"]
    narrow = variant.get("narrow", False)
    if variant.get("arches") and not narrow:
        # arcades ouvertes de la v2 (rouleau de claveaux, impostes, piles chanfreinees), meme logique vanilla
        st, walk = build_piece01(C, segs, merlons, True, details)
        return st, walk, Builder()
    st, walk, wd = Builder(), Builder(), Builder()
    ci = C["outer_z"] + C["curtain_thickness"] if narrow else C["inner_z"]
    pi, wy = C["parapet_inner_z"], C["walk_y"]
    enceinte_body(st, C, ci, -e, e, caps=False)
    if narrow:
        enceinte_body(st, C, ci, -L, -e, low_y=C["end_strip_low_y"])
        enceinte_body(st, C, ci, e, L, low_y=C["end_strip_low_y"])
        walk.poly([(-e, wy, pi), (e, wy, pi), (e, wy, ci), (-e, wy, ci)], "walk")
        st.box(-e, e, wy, wy + 0.3, 3.0, ci, "parapet")
    else:
        # bouts : le mur plein monte jusqu'a y 11 ; au-dessus, piece01 garde z 3..9.3 et les bouts (piece02/03) z -0.1..3 (comme le vanilla)
        for a, b in ((-L, -e), (e, L)):
            enceinte_body(st, C, ci, a, b, low_y=C["end_strip_low_y"])
            st.box(a, b, C["end_strip_low_y"], wy - SINK, 3.0, ci, "courtine_haut")
            walk.poly([(a, wy, 3.0), (b, wy, 3.0), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
        walk.poly([(-e, wy, pi), (e, wy, pi), (e, wy, C["inner_lip_z"]), (-e, wy, C["inner_lip_z"])], "walk")
        st.box(-L, L, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
    parapet(st, C, -e, e, merlons, details)          # merlons a chaperon et archere, comme la v2
    if details and not variant.get("hourds"):         # cordon, corniche, gargouilles de la v2 (sous les hourds : le plancher les remplace)
        oz = C["outer_z"]
        st.box(-L, L, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
        st.box(-L, L, C["corniche_y0"], wy, oz - C["corniche_proj"], oz, "haut", bevel=C["bevel"])
        for gx in C["gargoyles_x"]:
            st.box(gx - 0.13, gx + 0.13, C["corniche_y0"] - 0.22, C["corniche_y0"] - 0.02, oz - C["gargoyle_len"], oz, "haut", bevel=0.02)
    if variant.get("arches") and li <= 3:
        blind_arcade(st, C, ci, segs, details)
    stairs = variant.get("stairs")
    if stairs == "pierre":
        if li <= 3: stairs_stone(st, C, ci, steps=(li <= 1), detail=details)
        else: st.box(STAIR["xA0"], STAIR["landing_x1"], -0.5, 7.5, ci, STAIR["zA1"], "courtine_bas")
    elif stairs == "porte":
        if li <= 3: stairs_door(st, wd, C, ci, steps=(li <= 1), detail=details)
        else: st.box(STAIR["xA0"], STAIR["landing_x1"], -0.5, 7.5, ci, STAIR["zB1"], "courtine_bas")
    elif stairs == "bois":
        if li <= 3: stairs_wood(wd, C, ci, steps=(li <= 1), detail=details)
        elif li == 4: sloped_beam(wd, STAIR["xA0"], 0, STAIR["xMid"], 7.5, 0.3, STAIR["zB1"], STAIR["zA1"])
    if variant.get("hourds"):
        hoardings(wd, C, li)
    if variant.get("toit"):
        walk_roof(wd, C, li)
    return st, walk, wd

def build_enceinte_end(C, side, merlons, details, narrow=False):
    L = C["length"] / 2; e = L - C["end_strip"]
    x0, x1 = (-L, -e) if side < 0 else (e, L)
    back = C["outer_z"] + C["curtain_thickness"] if narrow else 3.0
    st, walk, wd = Builder(), Builder(), Builder()
    oz, pi, wy = C["outer_z"], C["parapet_inner_z"], C["walk_y"]
    st.box(x0, x1, C["end_strip_low_y"], wy, oz, pi, "courtine_haut")
    st.box(x0, x1, C["end_strip_low_y"], wy - SINK, pi, back, "courtine_haut")
    walk.poly([(x0, wy, pi), (x1, wy, pi), (x1, wy, back), (x0, wy, back)], "walk")
    if narrow:
        st.box(x0, x1, wy, wy + 0.3, 3.0, back, "parapet")
    parapet(st, C, x0, x1, merlons, details)
    return st, walk, wd

# ================================================================ PORTE (logique d'eastern_fort_gateway_e, style porte de Jaffa)
# Contours au sol vanilla respectes : passage x -4.5..4.5 (z -0.35..9.7), avancees x +-(5.27..9.35) jusqu'a z -2.5,
# jambages cote ville x +-(4.5..5.25) jusqu'a z 12.15. Vantaux : piece02 (modeles vanilla en attendant).
# Bretèche : piece05 (la piece "huile bouillante" du vanilla, collision vanilla inchangee).
GATE = dict(px=4.5, ph=8.5, proj_x0=5.27, proj_x1=9.35, proj_z=-2.5, jamb_x1=5.25, jamb_z1=12.15, proj_top=16.0)

def drop_arch(x0, x1, ys, segs, k=0.6):
    """Arc brise surbaisse a deux centres : rayon k * portee (k > 0.5)."""
    span = x1 - x0; r = k * span; c = r - span / 2.0
    hy = math.sqrt(r * r - c * c)
    pts = []
    n = max(segs // 2, 1)
    a0 = math.atan2(0.0, span / 2 + c); a1 = math.atan2(hy, c)
    for i in range(n + 1):        # cote gauche : centre a (xm + c)
        a = math.pi - (a0 + (a1 - a0) * i / n)
        pts.append((x0 + span / 2 + c + r * math.cos(a), ys + r * math.sin(a)))
    for i in range(n - 1, -1, -1):
        a = a0 + (a1 - a0) * i / n
        pts.append((x0 + span / 2 - c + r * math.cos(a), ys + r * math.sin(a)))
    return pts

def arch_ring(b, inner, outer, z0, z1, role):
    for (ia, ja), (ib, jb), (oa, pa), (ob, pb) in zip(inner[:-1], inner[1:], outer[:-1], outer[1:]):
        b.poly([(ia, ja, z1), (oa, pa, z1), (ob, pb, z1), (ib, jb, z1)], role)
        b.poly([(oa, pa, z0), (ob, pb, z0), (ob, pb, z1), (oa, pa, z1)], role)
        b.poly([(ib, jb, z0), (ia, ja, z0), (ia, ja, z1), (ib, jb, z1)], role)

def octagon_disc(b, xc, yc, z0, z1, rad, role):
    pts = [(xc + rad * math.cos(math.pi / 8 + k * math.pi / 4), yc + rad * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    b.prism_z(z0, z1, pts, role, role, caps=(False, True))

def segmental_arch(x0, x1, ys, rise, segs):
    """Arc segmentaire (portion de cercle) de x0 a x1, naissance ys, fleche rise."""
    half = (x1 - x0) / 2; R = (half * half + rise * rise) / (2 * rise); yc = ys + rise - R; xm = (x0 + x1) / 2
    a0 = math.asin(half / R); pts = []
    for i in range(segs + 1):
        a = -a0 + 2 * a0 * i / segs
        pts.append((xm + R * math.sin(a), yc + R * math.cos(a)))
    return pts

def build_gateway(C, li, segs, merlons, details):
    L = C["length"] / 2; e = L - C["end_strip"]
    st, walk, wd = Builder(), Builder(), Builder()
    g = GATE; ci = C["inner_z"]; oz = C["outer_z"]; pi, wy = C["parapet_inner_z"], C["walk_y"]
    px, ph = g["px"], g["ph"]
    # maconnerie : deux massifs pleins de chaque cote du passage + linteau au-dessus (profil du mur, coupe sous 8.5)
    for a, b in ((-e, -px), (px, e)):
        enceinte_body(st, C, ci, a, b)
    for a, b in ((-L, -e), (e, L)):
        enceinte_body(st, C, ci, a, b, low_y=C["end_strip_low_y"])
        st.box(a, b, C["end_strip_low_y"], wy - SINK, 3.0, ci, "courtine_haut")
        walk.poly([(a, wy, 3.0), (b, wy, 3.0), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
    lint = [(ph, oz), (BAND_Y0["courtine_haut"] if BAND_Y0["courtine_haut"] > ph else ph + 0.01, oz), (wy, oz), (wy, pi),
            (wy - SINK, pi), (wy - SINK, ci), (ph, ci)]
    lint = [(ph, oz), (wy, oz), (wy, pi), (wy - SINK, pi), (wy - SINK, ci), (ph, ci)]
    st.prism_x(-px, px, lint, ["courtine_haut", "parapet", "parapet", "parapet", "courtine_haut", "arc", "courtine_haut"], caps=False)
    walk.poly([(-e, wy, pi), (e, wy, pi), (e, wy, C["inner_lip_z"]), (-e, wy, C["inner_lip_z"])], "walk")
    st.box(-L, L, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
    parapet(st, C, -e, e, merlons, details)
    # jambages cote ville (emprise vanilla x +-4.5..5.25 jusqu'a z 12.15 ; modele vanilla : maconnerie jusqu'a ~11.6 m)
    # relies par un arc segmentaire : le passage voute se prolonge cote ville
    jh = 11.6; jx = 5.6; jz = g["jamb_z1"]
    for s in (-1, 1):
        a, b = sorted((s * px, s * jx))
        st.box(a, b, -0.5, jh, ci, jz, "pile", bevel=C["bevel"] if details else 0.0)
    sp = segmental_arch(-px, px, ph, 1.6, max(segs, 4))
    for (xa, ya), (xb, yb) in zip(sp[:-1], sp[1:]):
        st.poly([(xa, ya, jz), (xb, yb, jz), (xb, jh, jz), (xa, jh, jz)], "pile")          # front cote ville
        st.poly([(xb, yb, ci), (xa, ya, ci), (xa, ya, jz), (xb, yb, jz)], "arc")          # intrados
    st.poly([(-px, jh, jz), (px, jh, jz), (px, jh, ci), (-px, jh, ci)], "pile")            # dessus
    if details:
        so = segmental_arch(-px - 0.4, px + 0.4, ph, 1.6 + 0.25, max(segs, 4))
        arch_ring(st, [(x, y) for x, y in sp], so, jz, jz + 0.15, "arc")
    # bloc de la porte (facon porte de Jaffa) : deux avancees + porche voute en arc brise entre elles.
    # Au sol, rien ne change : le porche est ouvert (contours vanilla : avancees x +-(5.27..9.35), z -2.5).
    pz = g["proj_z"]; top = g["proj_top"]; xa0, xa1 = g["proj_x0"], g["proj_x1"]
    bev = C["bevel"] if details else 0.0
    for s in (-1, 1):
        a, b = sorted((s * xa0, s * xa1))
        st.box(a, b, C["buried_y"], top, pz, oz + 0.01, "bossage", bevel=bev)
    # porche : arc brise surbaisse de x -5.27 a 5.27, sommet ~12.7
    ka = 0.6; spr = 6.5
    pa = drop_arch(-xa0, xa0, spr, max(segs, 4), ka)
    for (xa, ya), (xb, yb) in zip(pa[:-1], pa[1:]):
        st.poly([(xb, yb, pz), (xa, ya, pz), (xa, top, pz), (xb, top, pz)], "bossage")      # front au-dessus de l'arc
        st.poly([(xa, ya, pz), (xb, yb, pz), (xb, yb, oz), (xa, ya, oz)], "arc")             # intrados du porche
    st.poly([(-xa0, top, pz), (xa0, top, pz), (xa0, top, oz), (-xa0, top, oz)], "parapet")     # dessus du bloc
    if details:
        po = drop_arch(-xa0 - 0.45, xa0 + 0.45, spr, max(segs, 4), ka)
        arch_ring(st, pa, po, pz - 0.2, pz, "arc")                                          # encadrement du porche
        for x0_, x1_ in ((-xa0 - 0.45, -xa0), (xa0, xa0 + 0.45)):
            st.box(x0_, x1_, 0.0, spr, pz - 0.2, pz, "arc")
    # couronnement crenele sur tout le front du bloc (merlons a chaperon)
    if merlons:
        xs = [-xa1 + 0.0 + k * 1.6 for k in range(12)]
        for xq in xs:
            if xq + 0.9 > xa1: break
            if -1.7 < xq + 0.45 < 1.7: continue                       # place de la bretèche
            st.box(xq, xq + 0.9, top, top + 0.8, pz, pz + 0.6, "parapet", bevel=bev)
    if details:
        for s in (-1, 1):
            a, b = sorted((s * xa0, s * xa1)); xm = (a + b) / 2
            nw = 2.2; ap2 = arch_points(xm - nw / 2, xm + nw / 2, 3.2, max(segs, 2))     # niche aveugle
            op2 = arch_points(xm - nw / 2 - 0.3, xm + nw / 2 + 0.3, 3.2, max(segs, 2))
            arch_ring(st, ap2, op2, pz - 0.12, pz, "arc")
            for x0_, x1_ in ((xm - nw / 2 - 0.3, xm - nw / 2), (xm + nw / 2, xm + nw / 2 + 0.3)):
                st.box(x0_, x1_, 0.0, 3.2, pz - 0.12, pz, "arc")
            octagon_disc(st, xm, 10.6, pz - 0.15, pz, 0.45, "arc")                       # rosace
            for yy in (7.5, 13.2):                                                        # archeres
                st.box(xm - 0.06, xm + 0.06, yy, yy + 1.3, pz - 0.02, pz, "pile")
    # cadre interieur du passage (au fond du porche) : arc brise au-dessus du passage rectangulaire 9 x 8.5
    k = 0.6; inner_span = 2 * (px + 0.2)
    rr = k * inner_span; cc = rr - inner_span / 2
    spring = ph - math.sqrt(max(rr * rr - (px + cc) ** 2, 0.0)) + 0.05
    ap = drop_arch(-px - 0.2, px + 0.2, spring, max(segs, 4), k)
    op = drop_arch(-px - 0.6, px + 0.6, spring, max(segs, 4), k)
    zf = oz - 0.2
    if details:
        arch_ring(st, ap, op, zf, oz, "arc")
        for x0_, x1_ in ((-px - 0.6, -px - 0.2), (px + 0.2, px + 0.6)):
            st.box(x0_, x1_, -0.5, spring, zf, oz, "arc")
    st.box(-px - 0.2, px + 0.2, ph, ph + 0.45, oz - 0.15, oz, "arc")                      # linteau
    if details:
        st.box(-2.2, 2.2, ph + 0.8, ph + 1.8, oz - 0.06, oz, "bossage")                     # plaque d'inscription
        st.box(-L, -xa1, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
        st.box(xa1, L, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
    return st, walk, wd

def build_breteche(C, li, details):
    """piece05 : bretèche au-dessus de l'arc (remplace le coffre a huile bouillante vanilla, meme piece, meme collision)."""
    st, walk, wd = Builder(), Builder(), Builder()
    oz = GATE["proj_z"]; x0, x1 = -1.5, 1.5; y0, y1 = 13.6, 15.7; zf = oz - 1.2   # sur le front du bloc de la porte
    if li <= 3:
        for xc in (-1.1, 0.0, 1.1):                         # consoles
            st.prism_x(xc - 0.18, xc + 0.18, [(y0 - 0.9, oz), (y0, oz), (y0, zf), (y0 - 0.15, zf)], ["haut"] * 5)
    st.box(x0, x1, y0, y1, zf, oz, "haut", bevel=C["bevel"] if details else 0.0)
    st.prism_x(x0 - 0.1, x1 + 0.1, [(y1, zf - 0.1), (y1, oz), (y1 + 0.8, oz), (y1 + 0.25, zf - 0.1)], ["parapet"] * 5)   # chaperon
    if details:
        for xc in (-0.8, 0.0, 0.8):                          # fentes de tir
            st.box(xc - 0.05, xc + 0.05, y0 + 0.5, y0 + 1.6, zf - 0.02, zf, "pile")
        st.box(-1.2, 1.2, y0 - 0.05, y0, zf + 0.2, oz, "pile")   # ouverture d'assommoir (dessous)
    return st, walk, wd

# ================================================================ TOUR-PORTE 40 m (massif plus haut que les murs)
# Largeur 40 m = 2 modules de mur : bouts de chemin de ronde a x +-18..20, y 15, z 0.5..3 (meme gabarit que tout le kit).
# Principe vanilla (roman/sassanid_fort_tower_c_straight_with_extension, lu dans leur logique) : la tour haute occupe l'avant,
# le chemin de ronde (y 15) passe DERRIERE elle (z 5.55..9) ; le haut de la tour n'est pas jouable (decor).
# Passage, vantaux et collision des vantaux : ceux de la porte vanilla (9 x 8.5 m), inchanges.
def vprism(b, pts, y0, y1, role, top=True, bottom=False):
    """Prisme vertical : contour (x, z) dans le sens horaire vu de dessus (repere du jeu), de y0 a y1."""
    n = len(pts); cx_ = sum(p[0] for p in pts) / n; cz_ = sum(p[1] for p in pts) / n
    for i in range(n):
        (xa, za), (xb, zb) = pts[i], pts[(i + 1) % n]
        nx, nz = zb - za, -(xb - xa)
        if ((xa + xb) / 2 - cx_) * nx + ((za + zb) / 2 - cz_) * nz < 0: nx, nz = -nx, -nz
        b.poly([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], role, facing=(nx, 0, nz))
    if top: b.poly([(x, y1, z) for x, z in reversed(pts)], role, facing=(0, 1, 0))
    if bottom: b.poly([(x, y0, z) for x, z in pts], role, facing=(0, -1, 0))


def prism_z_hint(b, z0, z1, prof, edge_role, cap_role, caps=(True, True)):
    """comme Builder.prism_z, avec le sens de chaque face impose (profil (x, y) quelconque, concave admis)"""
    A = sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1] for i in range(len(prof)))
    sg_ = 1.0 if A > 0 else -1.0
    for i in range(len(prof)):
        (xa, ya), (xb, yb) = prof[i], prof[(i + 1) % len(prof)]
        b.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], edge_role, facing=(sg_ * (yb - ya), -sg_ * (xb - xa), 0))
    if caps[0]: b.poly([(x, y, z0) for x, y in reversed(prof)], cap_role, facing=(0, 0, -1))
    if caps[1]: b.poly([(x, y, z1) for x, y in prof], cap_role, facing=(0, 0, 1))

def tower_door(st, wd, xm, zb, yb, details, w=1.3, spring=2.6, segs=8):
    """porte d'acces a une tour depuis le chemin de ronde, sur une face z = zb tournee vers la ville (+z) :
    vantail en bois (texture bois provisoire), encadrement en arc brise, seuil"""
    da = arch_points(xm - w, xm + w, yb + spring, segs if details else 4)
    wd.poly([(xm - w, yb, zb + 0.03), (xm + w, yb, zb + 0.03)] + [(x, y, zb + 0.03) for x, y in reversed(da)], "bois", facing=(0, 0, 1))
    if details:
        dr = arch_points(xm - w - 0.35, xm + w + 0.35, yb + spring, segs)
        arch_ring(st, da, dr, zb, zb + 0.18, "arc")
        for x0_, x1_ in ((xm - w - 0.35, xm - w), (xm + w, xm + w + 0.35)):
            st.box(x0_, x1_, yb, yb + spring, zb, zb + 0.18, "arc")
        st.box(xm - w - 0.45, xm + w + 0.45, yb - 0.02, yb + 0.06, zb, zb + 0.22, "pile")                   # seuil (ne deborde que de 22 cm)
        for k in (-1, 1):                                                                                    # pentures
            wd.poly([(xm - w + 0.15, yb + spring * (0.5 + 0.3 * k) - 0.06, zb + 0.05), (xm + w - 0.15, yb + spring * (0.5 + 0.3 * k) - 0.06, zb + 0.05),
                     (xm + w - 0.15, yb + spring * (0.5 + 0.3 * k) + 0.06, zb + 0.05), (xm - w + 0.15, yb + spring * (0.5 + 0.3 * k) + 0.06, zb + 0.05)], "bois", facing=(0, 0, 1))

def fake_stairs(st, xb, xt, z0, y_top, details, w=1.0, rail=0.2, rh=0.9):
    """escalier de DECOR contre la face arriere z = z0 (cote ville) : du sol en xb au chemin de ronde en xt, largeur w,
    garde-corps maconne cote ville. Pas de plateforme ni de tuyau : les troupes ne l'utilisent pas (demande du 29/11)."""
    if details:
        n = max(2, int(round(y_top / 0.25))); dx = (xt - xb) / n; dy = y_top / n
        prof = [(xb, -0.5)]
        for i in range(n):
            prof += [(xb + dx * i, dy * (i + 1)), (xb + dx * (i + 1), dy * (i + 1))]
        prof += [(xt, -0.5)]
    else:
        prof = [(xb, -0.5), (xb, 0.0), (xt, y_top), (xt, -0.5)]
    prism_z_hint(st, z0, z0 + w, prof, "fond", "courtine_bas", caps=(False, True))
    prism_z_hint(st, z0 + w, z0 + w + rail, [(xb, -0.5), (xb, rh), (xt, y_top + rh), (xt, -0.5)], "courtine_bas", "courtine_bas")


def inner_stair(st, xb, xt, z0, z1, y0, y1, details, rail=0.2, rh=0.9):
    """escalier de DECOR dans une cage creusee dans une tour : du chemin de ronde (y0, en xb) au toit (y1, en xt), marches de z0 a
    z1 - rail, garde-corps maconne cote chemin de ronde (z1 - rail .. z1). Pas de plateforme : les troupes ne l'utilisent pas."""
    if details:
        n = max(2, int(round((y1 - y0) / 0.25))); dx = (xt - xb) / n; dy = (y1 - y0) / n
        prof = [(xb, y0)]
        for i in range(n):
            prof += [(xb + dx * i, y0 + dy * (i + 1)), (xb + dx * (i + 1), y0 + dy * (i + 1))]
    else:
        prof = [(xb, y0), (xt, y1)]
    prof += [(xt, y0)]
    prism_z_hint(st, z0, z1 - rail, prof, "fond", "courtine_bas", caps=(False, True))
    prism_z_hint(st, z1 - rail, z1, [(xb, y0), (xb, y0 + rh), (xt, y1 + rh), (xt, y0)], "courtine_bas", "courtine_bas")


def clip_half(poly, a, b, c):
    """polygone convexe (x, z) coupe par le demi-plan a*x + b*z + c <= 0 (Sutherland-Hodgman)"""
    out = []
    for i in range(len(poly)):
        P, Q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * P[0] + b * P[1] + c, a * Q[0] + b * Q[1] + c
        if fp <= 1e-9: out.append(P)
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            t = fp / (fp - fq); out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out

def open_door(st, xm, zb, yb, w, h, details, segs=8):
    """encadrement d'une baie ouverte (couloir derriere) sur une face z = zb tournee vers +z : jambages, linteau, arc de decharge"""
    if not details: return
    for x0_, x1_ in ((xm - w - 0.3, xm - w), (xm + w, xm + w + 0.3)):
        st.box(x0_, x1_, yb, yb + h, zb, zb + 0.15, "arc")
    st.box(xm - w - 0.3, xm + w + 0.3, yb + h, yb + h + 0.45, zb, zb + 0.15, "arc")
    ri = arch_points(xm - w, xm + w, yb + h + 0.45, segs); ro = arch_points(xm - w - 0.3, xm + w + 0.3, yb + h + 0.45, segs)
    arch_ring(st, ri, ro, zb, zb + 0.1, "arc")
    st.poly([(xm - w, yb + h + 0.45, zb + 0.02), (xm + w, yb + h + 0.45, zb + 0.02)] + [(x, y, zb + 0.02) for x, y in reversed(ri)], "pile", facing=(0, 0, 1))

GATE_VAULT = dict(k=0.6, portal_top=14.6)
GATE_VAULT_TOP = 13.8   # sommet de la voute du passage (drop_arch(-4,5, 4,5, 8,5, k 0,6))   # voute du passage : arc brise surbaisse (sommet 13,8 m), portail arriere jusqu'a 14,6 m

def cwise(pts):
    """contour (x, z) remis dans le sens de vprism (aire signee negative, comme octa)"""
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(pts) if a < 0 else list(pts)[::-1]

def out_normal(a, b, centre):
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); nx, nz = dz / L, -dx / L
    if ((a[0] + b[0]) / 2 - centre[0]) * nx + ((a[1] + b[1]) / 2 - centre[1]) * nz < 0: nx, nz = -nx, -nz
    return (nx, nz), (dx / L, dz / L)

def line_x(p0, u0, p1, u1):
    den = u0[0] * u1[1] - u0[1] * u1[0]
    if abs(den) < 1e-9: return p1
    t = ((p1[0] - p0[0]) * u1[1] - (p1[1] - p0[1]) * u1[0]) / den
    return (p0[0] + u0[0] * t, p0[1] + u0[1] * t)

def offset_poly(pts, dists):
    """polygone convexe (x, z) ; dists[i] = decalage vers l'exterieur du cote pts[i] -> pts[i + 1]"""
    n = len(pts); c = (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n); L = []
    for i in range(n):
        (nx, nz), u = out_normal(pts[i], pts[(i + 1) % n], c)
        L.append(((pts[i][0] + nx * dists[i], pts[i][1] + nz * dists[i]), u))
    return [line_x(L[i - 1][0], L[i - 1][1], L[i][0], L[i][1]) for i in range(n)]

def offset_polyline(pts, d, centre):
    """polyligne ouverte decalee de d vers l'exterieur (loin de centre), angles en onglet"""
    segs = [out_normal(pts[i], pts[i + 1], centre) for i in range(len(pts) - 1)]
    lines = [((pts[i][0] + n[0] * d, pts[i][1] + n[1] * d), u) for i, (n, u) in enumerate(segs)]
    out = [lines[0][0]]
    for i in range(1, len(pts) - 1): out.append(line_x(lines[i - 1][0], lines[i - 1][1], lines[i][0], lines[i][1]))
    n, u = segs[-1]; out.append((pts[-1][0] + n[0] * d, pts[-1][1] + n[1] * d))
    return out

def talus_polyline(b, pts, centre, out=0.5, ytop=2.0, role="fond"):
    """talus a la base le long d'une polyligne de faces (meme profil que les talus du kit : 0,5 m, haut a 2 m)"""
    o = offset_polyline(pts, out, centre)
    for i in range(len(pts) - 1):
        (wa, wb), (oa, ob) = (pts[i], pts[i + 1]), (o[i], o[i + 1])
        (nx, nz), _ = out_normal(wa, wb, centre)
        b.poly([(oa[0], -0.5, oa[1]), (ob[0], -0.5, ob[1]), (ob[0], 0.0, ob[1]), (oa[0], 0.0, oa[1])], role, facing=(nx, 0, nz))
        b.poly([(oa[0], 0.0, oa[1]), (ob[0], 0.0, ob[1]), (wb[0], ytop, wb[1]), (wa[0], ytop, wa[1])], role, facing=(nx, 0.25, nz))
    for (w, q, w2) in ((pts[0], o[0], pts[1]), (pts[-1], o[-1], pts[-2])):
        tx_, tz_ = w[0] - w2[0], w[1] - w2[1]
        b.poly([(w[0], -0.5, w[1]), (q[0], -0.5, q[1]), (q[0], 0.0, q[1]), (w[0], ytop, w[1])], role, facing=(tx_, 0, tz_))

def pyramid_q(b, q, yb, yt, role):
    cx_, cz_ = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; ap = (cx_, yt, cz_)
    for i in range(4):
        b.poly([(q[i][0], yb, q[i][1]), (q[(i + 1) % 4][0], yb, q[(i + 1) % 4][1]), ap], role)

def merlons_seg(b, P, Q, y0, nin, th, details, step=1.7, inset=0.3):
    """merlons ottomans le long d'un bord quelconque P -> Q, epaisseur th vers l'interieur nin"""
    L = math.dist(P, Q); ux, uz = (Q[0] - P[0]) / L, (Q[1] - P[1]) / L
    L2 = L - 2 * inset; n = max(1, int(L2 / step)); off = inset + (L2 - n * step) / 2
    def quad(cx_, cz_, hw):
        return [(cx_ - ux * hw, cz_ - uz * hw), (cx_ + ux * hw, cz_ + uz * hw),
                (cx_ + ux * hw + nin[0] * th, cz_ + uz * hw + nin[1] * th), (cx_ - ux * hw + nin[0] * th, cz_ - uz * hw + nin[1] * th)]
    for k in range(n):
        c = off + (k + 0.5) * step; cx_, cz_ = P[0] + ux * c, P[1] + uz * c
        parts = [(0.5, 0.0, 1.1), (0.25, 1.1, 1.45)] if details else [(0.5, 0.0, 1.3)]
        for hw, ya, yb in parts: vprism(b, cwise(quad(cx_, cz_, hw)), y0 + ya, y0 + yb, "parapet")
        if details: pyramid_q(b, quad(cx_, cz_, 0.25), y0 + 1.45, y0 + 1.95, "parapet")

def thin_on_face(b, P, n, u, w, y0, y1, depth, role):
    """petite plaque (archere, fente) posee sur une face de normale n en P"""
    q = [(P[0] - u[0] * w, P[1] - u[1] * w), (P[0] + u[0] * w, P[1] + u[1] * w),
         (P[0] + u[0] * w + n[0] * depth, P[1] + u[1] * w + n[1] * depth), (P[0] - u[0] * w + n[0] * depth, P[1] - u[1] * w + n[1] * depth)]
    vprism(b, cwise(q), y0, y1, role)

def corner_machicolation(b, A, Cc, B, centre, d, y0, y1, details, slits=(1, 1), role="haut"):
    """breteche d'angle en encorbellement : bande de profondeur d le long de A -> Cc puis Cc -> B (deux faces d'une tour)"""
    (n1, u1), (n2, u2) = out_normal(A, Cc, centre), out_normal(Cc, B, centre)
    def outer(dd):
        a = (A[0] + n1[0] * dd, A[1] + n1[1] * dd); bb = (B[0] + n2[0] * dd, B[1] + n2[1] * dd)
        c = line_x((Cc[0] + n1[0] * dd, Cc[1] + n1[1] * dd), u1, (Cc[0] + n2[0] * dd, Cc[1] + n2[1] * dd), u2)
        return a, c, bb
    Ao, Co, Bo = outer(d); Ar, Cr, Br = outer(d + 0.12)
    for q in ([A, Cc, Co, Ao], [Cc, B, Bo, Co]):
        vprism(b, cwise(q), y0, y1, role, top=True, bottom=True)
    for (wa, wb), (oa, ob), (ra, rb), (n, u) in (((A, Cc), (Ao, Co), (Ar, Cr), (n1, u1)), ((Cc, B), (Co, Bo), (Cr, Br), (n2, u2))):
        b.poly([(oa[0], y1, oa[1]), (ob[0], y1, ob[1]), (rb[0], y1, rb[1]), (ra[0], y1, ra[1])], "parapet", facing=(0, -1, 0))   # dessous du larmier
        b.poly([(ra[0], y1, ra[1]), (rb[0], y1, rb[1]), (rb[0], y1 + 0.2, rb[1]), (ra[0], y1 + 0.2, ra[1])], "parapet", facing=(n[0], 0, n[1]))
        b.poly([(ra[0], y1 + 0.2, ra[1]), (rb[0], y1 + 0.2, rb[1]), (wb[0], y1 + 0.7, wb[1]), (wa[0], y1 + 0.7, wa[1])], "parapet", facing=(n[0] * 0.4, 1, n[1] * 0.4))
    for w, r, u in ((A, Ar, (-u1[0], -u1[1])), (B, Br, u2)):
        b.poly([(w[0], y1, w[1]), (r[0], y1, r[1]), (r[0], y1 + 0.2, r[1]), (w[0], y1 + 0.7, w[1])], "parapet", facing=(u[0], 0, u[1]))
    if details:
        for (P, Q), (n, u) in (((A, Cc), (n1, u1)), ((Cc, B), (n2, u2))):                # consoles
            L = math.dist(P, Q); k = max(2, int(round(L / 1.1)) + 1)
            for i in range(k):
                t = 0.25 + (L - 0.5) * i / (k - 1); base = (P[0] + u[0] * t, P[1] + u[1] * t)
                prof = [(0.0, y0 - 1.0), (0.0, y0), (d - 0.05, y0), (d - 0.05, y0 - 0.18)]
                pts = [[(base[0] + n[0] * s_ + u[0] * tt, y, base[1] + n[1] * s_ + u[1] * tt) for s_, y in prof] for tt in (-0.16, 0.16)]
                b.poly(pts[0][::-1], role); b.poly(pts[1], role)
                for j in range(4):
                    b.poly([pts[0][j], pts[0][(j + 1) % 4], pts[1][(j + 1) % 4], pts[1][j]], role)
        for (P, Q), (n, u), ns in (((Ao, Co), (n1, u1), slits[0]), ((Co, Bo), (n2, u2), slits[1])):   # fentes de tir
            L = math.dist(P, Q)
            for i in range(ns):
                t = L * (i + 1) / (ns + 1); M = (P[0] + u[0] * t, P[1] + u[1] * t)
                thin_on_face(b, M, n, u, 0.05, y0 + 0.5, y1 - 0.4, 0.02, "pile")

def gate_passage(st, C, z0, sg, details, bev, role_wall="courtine_bas"):
    """passage des portes : murs x +-4,5, VOUTE en arc brise surbaisse sur toute la profondeur (z0 -> portail arriere),
    fond de lunette derriere le tympan, portail cote ville a la meme voute, mur arriere ferme au-dessus du portail.
    Vantaux vanilla (9 x 8,5 m, z 1,5..2) sous la naissance de la voute (8,5 m)."""
    g = GATE; px, ph = g["px"], g["ph"]; ci, wy = C["inner_z"], C["walk_y"]
    jz, jx, jh = g["jamb_z1"], 5.6, GATE_VAULT["portal_top"]
    V = drop_arch(-px, px, ph, sg, GATE_VAULT["k"])
    for s in (-1, 1):                                                                       # parois (regardent le passage)
        xw = s * px
        q = [(xw, -0.5, z0), (xw, ph, z0), (xw, ph, ci), (xw, -0.5, ci)]
        st.poly(q if s > 0 else q[::-1], role_wall, facing=(-s, 0, 0))
    yc_ = ph + 1.0
    for (xa, ya), (xb, yb) in zip(V[:-1], V[1:]):
        xm, ym = (xa + xb) / 2, (ya + yb) / 2
        st.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, jz), (xa, ya, jz)], "arc", facing=(-xm, yc_ - ym, 0))   # voute (vers l'axe)
        st.poly([(xa, ya, z0), (xb, yb, z0), (xb, ph, z0), (xa, ph, z0)], "courtine_haut", facing=(0, 0, 1))   # fond de la lunette
        st.poly([(xa, ya, jz), (xb, yb, jz), (xb, jh, jz), (xa, jh, jz)], "pile", facing=(0, 0, 1))            # face du portail
    for s in (-1, 1):                                                                       # jambages du portail
        a, b = sorted((s * px, s * jx))
        st.box(a, b, -0.5, jh, ci, jz, "pile", bevel=bev)
    st.poly([(-px, jh, jz), (px, jh, jz), (px, jh, ci), (-px, jh, ci)], "pile", facing=(0, 1, 0))
    st.poly([(px, jh, ci), (-px, jh, ci), (-px, wy - SINK, ci), (px, wy - SINK, ci)], "courtine_haut", facing=(0, 0, 1))   # mur arriere ferme
    if details:
        Vo = drop_arch(-px - 0.45, px + 0.45, ph, sg, GATE_VAULT["k"])
        arch_ring(st, V, Vo, jz, jz + 0.15, "arc")
        for s in (-1, 1):
            a, b = sorted((s * px, s * (px + 0.45)))
            st.box(a, b, -0.5, ph, jz, jz + 0.15, "arc")
    return V

TH = dict(half=20.0, tx=11.0, fz=-6.0, zc=4.6,       # tour traversante (30/11) : symetrique autour du milieu du mur (z 4,6) -> face arriere z 15,2
          top=23.0, crown=24.0, merlon_h=1.4,
          a2=(4.5, 8.5), a1=(5.4, 8.0), recess=1.2, niche_x=8.2,
          wz0=2.0, wz1=7.0, wspring=18.0, wk=0.6)      # passage voute du chemin de ronde (memes cotes que la tour traversante TW)

def pyramid(b, x0, x1, z0, z1, yb, yt, role):
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    ap = (xm, yt, zm); c = [(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]
    for i in range(4):
        b.poly([c[i], c[(i + 1) % 4], ap], role)

def corbelled_box(b, xc, w, y0, y1, zf, proj, slits, details, role="haut"):
    """Echauguette / breteche rectangulaire sur consoles, devant la face z = zf (exterieur -z)."""
    x0, x1 = xc - w / 2, xc + w / 2; zb = zf - proj
    n = max(2, int(round(w / 1.1)) + 1)
    if details:
        for k in range(n):
            xk = x0 + 0.2 + (w - 0.4) * k / (n - 1)
            b.prism_x(xk - 0.16, xk + 0.16, [(y0 - 1.0, zf), (y0, zf), (y0, zb + 0.05), (y0 - 0.18, zb + 0.05)], [role] * 5)
    b.box(x0, x1, y0, y1, zb, zf, role, bevel=0.04 if details else 0.0)
    b.prism_x(x0 - 0.12, x1 + 0.12, [(y1, zb - 0.12), (y1, zf), (y1 + 0.7, zf), (y1 + 0.2, zb - 0.12)], ["parapet"] * 5)
    if details:
        for k in range(slits):
            xs = x0 + w * (k + 1) / (slits + 1)
            b.box(xs - 0.05, xs + 0.05, y0 + 0.5, y1 - 0.4, zb - 0.02, zb, "pile")

class MirrorZ:
    """meme interface que Builder ; tout est reflechi par rapport au plan z = zc (facade avant -> facade arriere)"""
    SW = {"-z": "+z", "+z": "-z"}
    def __init__(s, b, zc): s.b, s.k = b, 2.0 * zc
    def poly(s, pts, role, facing=None):
        s.b.poly([(x, y, s.k - z) for x, y, z in reversed(pts)], role, facing=None if facing is None else (facing[0], facing[1], -facing[2]))
    def box(s, x0, x1, y0, y1, z0, z1, role, faces="all", bevel=0.0):
        f = faces if faces == "all" else tuple(s.SW.get(k, k) for k in faces)
        s.b.box(x0, x1, y0, y1, s.k - z1, s.k - z0, role, faces=f, bevel=bevel)
    def prism_x(s, x0, x1, prof, roles, caps=True):
        s.b.prism_x(x0, x1, [(y, s.k - z) for y, z in prof], roles, caps=caps)
    def prism_z(s, z0, z1, prof, edge_role, cap_role, caps=(True, True)):
        s.b.prism_z(s.k - z1, s.k - z0, prof, edge_role, cap_role, caps=(caps[1], caps[0]))

def gh_facade(b, C, li, segs, details, bev):
    """face avant de la tour-porte (z = fz -> oz) : arc a deux rouleaux, tympan, niches, oculus, lancettes, echauguettes, breteche,
    talus, cordons, consoles du couronnement. Appelee deux fois : telle quelle (avant) et reflechie (arriere, MirrorZ)."""
    g, T = GATE, TH
    tx, fz = T["tx"], T["fz"]; oz = C["outer_z"]; ph = g["ph"]; sg = max(segs, 4)
    (x2, s2), (x1, s1) = T["a2"], T["a1"]
    if details:   # talus a la base des piles
        for s in (-1, 1):
            a, c = sorted((s * x1, s * tx))
            b.prism_x(a, c, [(-0.5, fz - 0.6), (0.0, fz - 0.6), (2.5, fz), (-0.5, fz)], ["fond"] * 5)
    # massif au-dessus des arcs
    zr = fz + T["recess"]
    o1 = arch_points(-x1, x1, s1, sg); o2 = arch_points(-x2, x2, s2, sg)
    for (xa, ya), (xb, yb) in zip(o1[:-1], o1[1:]):
        b.poly([(xb, yb, fz), (xa, ya, fz), (xa, T["top"], fz), (xb, T["top"], fz)], "bossage", facing=(0, 0, -1))   # front
        b.poly([(xa, ya, fz), (xb, yb, fz), (xb, yb, zr), (xa, ya, zr)], "arc", facing=(-(xa + xb) / 2, s1 + 1.0 - (ya + yb) / 2, 0))   # intrados 1er rouleau
    for (ia, ja), (ib, jb), (oa, pa), (ob, pb) in zip(o2[:-1], o2[1:], o1[:-1], o1[1:]):           # ressaut entre les deux arcs
        b.poly([(ib, jb, zr), (ia, ja, zr), (oa, pa, zr), (ob, pb, zr)], "arc", facing=(0, 0, -1))
    for s in (-1, 1):
        q = [(s * x2, -0.5, zr), (s * x1, -0.5, zr), (s * x1, s1, zr), (s * x2, s2, zr)]
        b.poly(q if s < 0 else q[::-1], "arc", facing=(0, 0, -1))
    for (xa, ya), (xb, yb) in zip(o2[:-1], o2[1:]):
        b.poly([(xa, ya, zr), (xb, yb, zr), (xb, yb, oz), (xa, ya, oz)], "arc", facing=(-(xa + xb) / 2, s2 + 1.0 - (ya + yb) / 2, 0))   # voute du 2e rouleau
        b.poly([(xb, yb, oz - 0.02), (xa, ya, oz - 0.02), (xa, ph, oz - 0.02), (xb, ph, oz - 0.02)], "courtine_haut", facing=(0, 0, -1))  # tympan
    for s in (-1, 1):
        xw = s * x2
        q = [(xw, -0.5, zr), (xw, s2, zr), (xw, s2, oz), (xw, -0.5, oz)]
        b.poly(q if s > 0 else q[::-1], "courtine_bas", facing=(-s, 0, 0))
    if details:
        ro = arch_points(-x1 - 0.45, x1 + 0.45, s1, sg)
        arch_ring(b, o1, ro, fz - 0.2, fz, "arc")                                                  # archivolte
        for s in (-1, 1):
            a, c = sorted((s * x1, s * (x1 + 0.45)))
            b.box(a, c, 0.0, s1, fz - 0.2, fz, "arc")
            b.box(a - 0.1 if s < 0 else a, c + 0.1 if s > 0 else c, s1 - 0.3, s1, fz - 0.3, fz, "pile", bevel=0.02)   # impostes
        b.box(-x2, x2, ph, ph + 0.45, oz - 0.15, oz, "arc")                                        # linteau
    # niches laterales (arcs aveugles), oculus, lancettes
    nx = T["niche_x"]
    for s in (-1, 1):
        xm = s * nx
        if li <= 3:
            na = arch_points(xm - 1.5, xm + 1.5, 4.8, max(segs, 2)); nz = fz + 0.8
            for (xa, ya), (xb, yb) in zip(na[:-1], na[1:]):
                b.poly([(xa, ya, fz - 0.01), (xb, yb, fz - 0.01), (xb, yb, nz), (xa, ya, nz)], "arc")
            b.poly([(xm - 1.5, -0.5, nz), (xm + 1.5, -0.5, nz)] + [(x, y, nz) for x, y in reversed(na)], "courtine_bas")
            for xw in (xm - 1.5, xm + 1.5):
                q = [(xw, -0.5, fz - 0.01), (xw, 4.8, fz - 0.01), (xw, 4.8, nz), (xw, -0.5, nz)]
                b.poly(q if xw > xm else q[::-1], "arc")
            if details:
                nr = arch_points(xm - 1.85, xm + 1.85, 4.8, max(segs, 2))
                arch_ring(b, na, nr, fz - 0.15, fz, "arc")
                b.box(xm - 0.06, xm + 0.06, 1.8, 3.6, nz - 0.02, nz, "pile")                          # archere au fond
        if details:
            octagon_disc(b, xm, 11.6, fz - 0.15, fz, 0.55, "arc")
            for xs in (xm - 0.9, xm + 0.9):                                                        # lancettes
                b.box(xs - 0.09, xs + 0.09, 14.0, 16.6, fz - 0.02, fz, "pile")
                pyramid(b, xs - 0.2, xs + 0.2, fz - 0.06, fz, 16.6, 17.0, "arc")
    # echauguettes sur les piles, breteche centrale (l'ancienne piece05, fondue dans piece01 comme dans le kit final)
    if li <= 3:
        for s in (-1, 1):
            corbelled_box(b, s * nx, 2.0, 17.6, 20.4, fz, 1.0, 1, details)
    corbelled_box(b, 0.0, 3.4, 18.6, 21.2, fz, 1.3, 3, details)
    # consoles du couronnement sur la face
    over = 0.35; ct0 = T["top"]
    if details:
        for k in range(int(2 * tx / 1.1) + 1):
            xk = -tx + 0.3 + k * 1.1
            if xk > tx - 0.3: break
            b.prism_x(xk - 0.14, xk + 0.14, [(ct0 - 0.7, fz), (ct0, fz), (ct0, fz - over), (ct0 - 0.15, fz - over)], ["haut"] * 5)
        b.box(-tx, -x1 - 0.45, C["cordon_y0"], C["cordon_y1"], fz - C["cordon_proj"], fz, "cordon", bevel=C["bevel"])
        b.box(x1 + 0.45, tx, C["cordon_y0"], C["cordon_y1"], fz - C["cordon_proj"], fz, "cordon", bevel=C["bevel"])
        xa_ = x1 + 0.45; xc_ = math.sqrt((2 * xa_) ** 2 - (15.0 - s1) ** 2) - xa_ + 0.02   # |x| du bord de l'archivolte a y 15 (3,55 m)
        b.box(-tx - 0.12, -xc_, 15.0, 15.3, fz - 0.12, fz, "cordon", bevel=C["bevel"])     # bandeau y 15 sur la face (coupe par l'archivolte)
        b.box(xc_, tx + 0.12, 15.0, 15.3, fz - 0.12, fz, "cordon", bevel=C["bevel"])

def gh_gate_tunnel(st, C, sg):
    """passage de la porte entre les deux tympans (z oz -> inner_z) : parois x +-4,5, voute en arc brise surbaisse (sommet 13,8 m),
    fonds de lunette aux deux bouts. Vantaux vanilla (9 x 8,5 m, z 1,5..2) sous la naissance de la voute (8,5 m)."""
    g = GATE; px, ph = g["px"], g["ph"]; z0, z1 = C["outer_z"], C["inner_z"]
    V = drop_arch(-px, px, ph, sg, GATE_VAULT["k"])
    for s in (-1, 1):
        xw = s * px
        q = [(xw, -0.5, z0), (xw, ph, z0), (xw, ph, z1), (xw, -0.5, z1)]
        st.poly(q if s > 0 else q[::-1], "courtine_bas", facing=(-s, 0, 0))
    yc_ = ph + 1.0
    for (xa, ya), (xb, yb) in zip(V[:-1], V[1:]):
        xm, ym = (xa + xb) / 2, (ya + yb) / 2
        st.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], "arc", facing=(-xm, yc_ - ym, 0))
        st.poly([(xa, ya, z0), (xb, yb, z0), (xb, ph, z0), (xa, ph, z0)], "courtine_haut", facing=(0, 0, 1))
        st.poly([(xa, ya, z1), (xb, yb, z1), (xb, ph, z1), (xa, ph, z1)], "courtine_haut", facing=(0, 0, -1))
    return V

def build_gatehouse(C, li, segs, merlons, details):
    """Tour-porte traversante (30/11) : la tour deborde devant (z -6) et derriere (z 15,2), symetrique autour du milieu du mur ;
    le chemin de ronde la traverse dans un passage voute (z 2..7, naissance 18 m, comme la tour traversante) au-dessus de la
    voute du passage de la porte (sommet 13,8 m) ; face arriere = face avant reflechie (arc, tympan, niches, oculus, lancettes,
    echauguettes, breteche, talus, cordons)."""
    g, T = GATE, TH
    st, walk, wd = Builder(), Builder(), Builder()
    H, tx, fz = T["half"], T["tx"], T["fz"]; zc = T["zc"]; bz = 2 * zc - fz
    e = H - C["end_strip"]; ci = C["inner_z"]; oz = C["outer_z"]; pi, wy = C["parapet_inner_z"], C["walk_y"]
    (x2, s2), (x1, s1) = T["a2"], T["a1"]; z0, z1 = T["wz0"], T["wz1"]
    bev = C["bevel"] if details else 0.0
    sg = max(segs, 4)
    # ---- courtines de raccord x +-(11..18) et bouts x +-(18..20) : profil du mur de l'enceinte
    for a, b in ((-e, -tx), (tx, e)):
        enceinte_body(st, C, ci, a, b)
        walk.poly([(a, wy, pi), (b, wy, pi), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
        parapet(st, C, a, b, merlons, details)
        if details:
            st.box(a, b, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
            st.box(a, b, C["corniche_y0"], wy, oz - C["corniche_proj"], oz, "haut", bevel=C["bevel"])
    for a, b in ((-H, -e), (e, H)):
        enceinte_body(st, C, ci, a, b, low_y=C["end_strip_low_y"])
        st.box(a, b, C["end_strip_low_y"], wy - SINK, 3.0, ci, "courtine_haut")
        walk.poly([(a, wy, 3.0), (b, wy, 3.0), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
    for a, b in ((-H, -tx), (tx, H)):
        st.box(a, b, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
    # ---- passage de la porte, voute sur toute l'epaisseur du mur
    gh_gate_tunnel(st, C, sg)
    # ---- piles x +-(5.4..11) de z fz a bz, interrompues par le passage du chemin de ronde (z0..z1)
    for s in (-1, 1):
        a, b = sorted((s * x1, s * tx))
        st.box(a, b, C["buried_y"], T["top"], fz, z0, "bossage")             # blocs fermes (coupe booleenne de l'etat endommage) ; sans chanfrein :
        st.box(a, b, C["buried_y"], T["top"], z1, bz, "bossage")             # il laissait une rainure le long du massif central et du passage
        st.box(a, b, C["buried_y"], wy - SINK, z0, z1, "bossage")                      # socle sous le passage du chemin de ronde
        if details:   # talus le long des cotes
            st.prism_z(fz, bz, [(s * tx, -0.5), (s * tx, 2.5), (s * (tx + 0.6), 0.0), (s * (tx + 0.6), -0.5)][::(1 if s > 0 else -1)], "fond", "fond", caps=(False, False))
    st.poly([(-x1, T["top"], fz), (x1, T["top"], fz), (x1, T["top"], bz), (-x1, T["top"], bz)], "parapet", facing=(0, 1, 0))
    for s in (-1, 1):                                                                         # dessus au-dessus du passage (sous le couronnement)
        a, b = sorted((s * x1, s * tx))
        st.poly([(a, T["top"], z0), (b, T["top"], z0), (b, T["top"], z1), (a, T["top"], z1)], "parapet", facing=(0, 1, 0))
    st.box(-x1, x1, GATE_VAULT_TOP + 0.05, wy - SINK, z0, z1, "courtine_haut")                # dalle sous le passage, au-dessus de la voute de la porte
    # ---- passage voute du chemin de ronde (traverse la tour en x)
    walk.poly([(-tx, wy, z0), (tx, wy, z0), (tx, wy, z1), (-tx, wy, z1)], "walk")
    va = drop_arch(z0, z1, T["wspring"], sg, T["wk"])                # profil (z, y) de la voute
    for (za, ya), (zb, yb) in zip(va[:-1], va[1:]):
        zm_, ym_ = (za + zb) / 2, (ya + yb) / 2
        st.poly([(-tx, ya, za), (tx, ya, za), (tx, yb, zb), (-tx, yb, zb)], "arc", facing=(0, T["wspring"] + 1.0 - ym_, (z0 + z1) / 2 - zm_))
        for s in (-1, 1):                                                                     # tympans des faces laterales
            xw = s * tx
            q = [(xw, ya, za), (xw, yb, zb), (xw, T["top"], zb), (xw, T["top"], za)]
            st.poly(q if s > 0 else q[::-1], "bossage", facing=(s, 0, 0))
    for zz, s in ((z0, 1), (z1, -1)):                                                         # piedroits (au-dessus du massif central ; les piles ont leur face)
        q = [(-x1, wy - SINK, zz), (x1, wy - SINK, zz), (x1, T["wspring"], zz), (-x1, T["wspring"], zz)]
        st.poly(q if s > 0 else q[::-1], "courtine_haut", facing=(0, 0, s))
    if details:
        for s in (-1, 1):                                                                     # rouleaux d'arc des deux entrees
            ro = drop_arch(z0 - 0.45, z1 + 0.45, T["wspring"], sg, T["wk"])
            xa_, xb_ = (s * tx, s * tx + 0.18) if s > 0 else (s * tx - 0.18, s * tx)
            arch_ring_x(st, va, ro, xa_, xb_, "arc")
            for za, zb in ((z0 - 0.45, z0), (z1, z1 + 0.45)):
                st.box(xa_, xb_, wy, T["wspring"], za, zb, "arc")
    # ---- faces avant et arriere
    gh_facade(st, C, li, segs, details, bev)
    gh_facade(MirrorZ(st, zc), C, li, segs, details, bev)
    # ---- couronnement : consoles des cotes, bandeau en encorbellement, merlons a archere et pyramides
    over = 0.35; ct0 = T["top"]
    if details:
        for s in (-1, 1):
            for k in range(int((bz - fz) / 1.1) + 1):
                zk = fz + 0.3 + k * 1.1
                if zk > bz - 0.3: break
                st.prism_z(zk - 0.14, zk + 0.14, [(s * tx, ct0 - 0.7), (s * tx, ct0), (s * (tx + over), ct0), (s * (tx + over), ct0 - 0.15)][::(1 if s > 0 else -1)], "haut", "haut")
            for za, zb in ((fz - 0.12, z0 - 0.45), (z1 + 0.45, bz + 0.12)):                  # bandeau y 15 sur les cotes (coupe par le passage)
                a, b = sorted((s * tx, s * (tx + 0.12)))
                st.box(a, b, 15.0, 15.3, za, zb, "cordon", bevel=C["bevel"])
    st.box(-tx - over, tx + over, ct0, T["crown"], fz - over, bz + over, "haut", bevel=bev)
    if merlons:
        mh = T["merlon_h"]; y0 = T["crown"]; th = 0.6
        def row(x0_, x1_, fixed, axis_z, inward):
            L_ = x1_ - x0_; n = max(1, int(round(L_ / 2.2)))
            w = L_ / n
            for k in range(n):
                a = x0_ + k * w + 0.45; b = x0_ + (k + 1) * w - 0.45
                f0, f1 = (fixed, fixed + th) if inward > 0 else (fixed - th, fixed)
                if axis_z:
                    st.box(a, b, y0, y0 + mh, f0, f1, "parapet", bevel=bev)
                    if details: pyramid(st, (a + b) / 2 - 0.3, (a + b) / 2 + 0.3, f0, f1, y0 + mh, y0 + mh + 0.9, "parapet")
                else:
                    st.box(f0, f1, y0, y0 + mh, a, b, "parapet", bevel=bev)
                    if details: pyramid(st, f0, f1, (a + b) / 2 - 0.3, (a + b) / 2 + 0.3, y0 + mh, y0 + mh + 0.9, "parapet")
        X0, X1, Z0, Z1 = -tx - over, tx + over, fz - over, bz + over
        row(X0 + 1.2, X1 - 1.2, Z0, True, 1)          # front
        row(X0 + 1.2, X1 - 1.2, Z1, True, -1)         # arriere
        row(Z0 + 1.2, Z1 - 1.2, X0, False, 1)         # cotes
        row(Z0 + 1.2, Z1 - 1.2, X1, False, -1)
        for cx in (X0, X1 - 1.2):                     # merlons d'angle plus hauts
            for cz in (Z0, Z1 - 1.2):
                st.box(cx, cx + 1.2, y0, y0 + mh + 0.4, cz, cz + 1.2, "parapet", bevel=bev)
                if details: pyramid(st, cx + 0.15, cx + 1.05, cz + 0.15, cz + 1.05, y0 + mh + 0.4, y0 + mh + 1.6, "parapet")
    return st, walk, wd

def build_breteche_tour(C, li, details):
    st, walk, wd = Builder(), Builder(), Builder()
    corbelled_box(st, 0.0, 3.4, 18.6, 21.2, TH["fz"], 1.3, 3, details)
    return st, walk, wd

def build_gatehouse_end(C, side, merlons, details):
    return build_enceinte_end(dict(C, length=2 * TH["half"]), side, merlons, details)

# ================================================================ PORTE DE DAMAS 60 m (porte speciale)
# Etat ottoman (1537-1538, Soliman ; Sinan selon l'Autorite des antiquites d'Israel) : choix de style, comme la porte de Jaffa.
# Aucune cote publiee trouvee : proportions estimees sur les photos et la lithographie de D. Roberts. 60 m = 3 modules de mur.
# Meme principe que la tour-porte : chemin de ronde y 15 derriere les tours (z 5.4..9), haut des tours = decor,
# passage et vantaux vanilla (9 x 8.5 m), bouts x +-28..30 au gabarit du kit.
DM = dict(half=30.0, cx=10.0, tw=28.0, fz_t=-15.0, fx=15.0, fz_c=-2.5, back=0.6,   # back 0,6 (29/11) : chemin de ronde de 8,5 m
          top_t=22.5, top_c=19.5, deck=0.8,
          arch=(6.2, 8.5), recess=0.6, outer_ring=0.7,
          # retours du 29/11 (croquis sur vue de dessous) : tours avancees jusqu'a z -15 ; face avant x 15..28 ; flanc oblique
          # cote porte de (15, -15) a (10, -2,5) (angle du bloc central) ; breteche d'angle sur la face avant et le flanc
          mach=dict(front=3.3, flank=4.2, proj=1.6, y0=16.4, y1=18.6),
          # couloirs de teleportation (29/11, nuit) : entree au sol cote ville de chaque cote de la porte (impasse), porte ouverte + couloir
          # en impasse dans chaque tour au niveau du chemin de ronde (les unites apparaissent dedans)
          door_corr=dict(xm=19.0, w=1.2, h=3.0, d=4.0), ground_corr=dict(xm=7.6, w=1.2, h=3.0, z_end=4.3))   # meme hauteur que la breteche au-dessus de la porte

def dm_tower(s, D=None):
    """contour (x, z) de la tour de Damas du cote s (-1 gauche, +1 droite), sens de vprism"""
    D = D or DM
    pts = [(D["tw"], D["back"]), (D["tw"], D["fz_t"]), (D["fx"], D["fz_t"]), (D["cx"], D["fz_c"]), (D["cx"], D["back"])]
    return cwise([(s * x, z) for x, z in pts])

def octa(xc, zc, r):
    return [(xc + r * math.cos(math.pi / 8 + k * math.pi / 4), zc + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)][::-1]

def ottoman_merlons(b, x0, x1, y0, zo, th, details, along="x", step=1.7):
    """Merlons ottomans (corps, gradin, pointe) le long d'un bord. along="x" : bord a z = zo ; "z" : bord a x = zo."""
    L = x1 - x0; n = max(1, int(L / step)); off = (L - n * step) / 2
    for k in range(n):
        c = x0 + off + (k + 0.5) * step
        parts = [(0.5, 0.0, 1.1), (0.25, 1.1, 1.45)] if details else [(0.5, 0.0, 1.3)]
        for hw, ya, yb in parts:
            if along == "x": b.box(c - hw, c + hw, y0 + ya, y0 + yb, zo, zo + th, "parapet")
            else: b.box(zo, zo + th, y0 + ya, y0 + yb, c - hw, c + hw, "parapet")
        if details:
            if along == "x": pyramid(b, c - 0.25, c + 0.25, zo, zo + th, y0 + 1.45, y0 + 1.95, "parapet")
            else: pyramid(b, zo, zo + th, c - 0.25, c + 0.25, y0 + 1.45, y0 + 1.95, "parapet")

def round_turret(b, xc, zf, r, y0, y1, details):
    """Echauguette octogonale en encorbellement sur la face z = zf."""
    zc = zf - r + 0.1
    if details:
        for k, (rr, ya) in enumerate(((r * 0.45, y0 - 1.2), (r * 0.75, y0 - 0.6))):
            vprism(b, octa(xc, zf - rr + 0.1, rr), ya, ya + 0.6, "haut")
    vprism(b, octa(xc, zc, r), y0, y1, "haut")
    vprism(b, octa(xc, zc, r + 0.12), y1, y1 + 0.2, "parapet")
    ap = (xc, y1 + 1.0, zc); ring = [(x, y1 + 0.2, z) for x, z in octa(xc, zc, r + 0.12)]
    for i in range(8):
        b.poly([ring[i], ring[(i + 1) % 8], ap], "parapet")
    if details:
        b.box(xc - 0.05, xc + 0.05, y0 + 0.6, y1 - 0.5, zc - r - 0.02, zc - r + 0.05, "pile")

def build_damascus(C, li, segs, merlons, details):
    g, D = GATE, DM
    st, walk, wd = Builder(), Builder(), Builder()
    H, cx, tw, ft, fc, bk = D["half"], D["cx"], D["tw"], D["fz_t"], D["fz_c"], D["back"]
    e = H - C["end_strip"]; ci = C["inner_z"]; oz = C["outer_z"]; pi, wy = C["parapet_inner_z"], C["walk_y"]
    px, ph = g["px"], g["ph"]; bev = C["bevel"] if details else 0.0; sg = max(segs, 4)
    # ---- bouts x +-(28..30)
    for a, b in ((-H, -e), (e, H)):
        enceinte_body(st, C, ci, a, b, low_y=C["end_strip_low_y"])
        st.box(a, b, C["end_strip_low_y"], wy - SINK, 3.0, ci, "courtine_haut")
        walk.poly([(a, wy, 3.0), (b, wy, 3.0), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
    st.box(-H, H, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
    # ---- cote ville sous le chemin de ronde (entrees des couloirs de teleportation de chaque cote de la porte), chemin de ronde derriere les tours
    GC = D["ground_corr"]; gh_, gz_ = GC["h"], GC["z_end"]
    for s in (-1, 1):
        g0, g1 = sorted((s * (GC["xm"] - GC["w"]), s * (GC["xm"] + GC["w"])))
        for a, b in sorted([sorted((s * px, s * (GC["xm"] - GC["w"]))), sorted((s * (GC["xm"] + GC["w"]), s * tw))]):
            st.box(a, b, C["buried_y"], wy - SINK, bk, ci, "courtine_bas", faces=("+z",))
        st.box(g0, g1, gh_, wy - SINK, bk, ci, "courtine_bas", faces=("+z",))                  # au-dessus de l'entree
        st.poly([(g0, -0.5, gz_), (g0, gh_, gz_), (g0, gh_, ci), (g0, -0.5, ci)], "courtine_bas", facing=(1, 0, 0))      # parois
        st.poly([(g1, -0.5, ci), (g1, gh_, ci), (g1, gh_, gz_), (g1, -0.5, gz_)], "courtine_bas", facing=(-1, 0, 0))
        st.poly([(g0, gh_, gz_), (g1, gh_, gz_), (g1, gh_, ci), (g0, gh_, ci)], "courtine_bas", facing=(0, -1, 0))        # plafond
        st.poly([(g0, -0.5, gz_), (g1, -0.5, gz_), (g1, gh_, gz_), (g0, gh_, gz_)], "courtine_bas", facing=(0, 0, 1))     # fond de l'impasse
        st.poly([(g0, 0.02, gz_), (g1, 0.02, gz_), (g1, 0.02, ci), (g0, 0.02, ci)], "fond", facing=(0, 1, 0))             # sol
        open_door(st, s * GC["xm"], ci, 0.0, GC["w"], gh_, details)
    walk.poly([(-tw, wy, bk), (tw, wy, bk), (tw, wy, C["inner_lip_z"]), (-tw, wy, C["inner_lip_z"])], "walk")
    zr = fc + D["recess"]
    # passage voute sur toute la profondeur + portail arriere a la meme voute + mur arriere ferme (retour du 29/11 : trou au-dessus du portail)
    gate_passage(st, C, zr, sg, details, bev)
    # ---- tours x +-(10..28), avancees jusqu'a z -15, flanc oblique cote porte
    fx = D["fx"]
    DC = D["door_corr"]; zc = bk - DC["d"]
    for s in (-1, 1):
        T = dm_tower(s); cen = (s * (tw + cx) / 2, (ft + bk) / 2)
        x0c, x1c = sorted((s * (DC["xm"] - DC["w"]), s * (DC["xm"] + DC["w"])))
        vprism(st, T, C["buried_y"], wy, "bossage", top=False)                                 # sous le chemin de ronde
        UB = clip_half(T, 0, -1, zc)                                                           # au-dessus : bande arriere z >= zc
        vprism(st, cwise(clip_half(T, 0, 1, -zc)), wy, D["top_t"], "bossage", top=False)       # avant du couloir (fond de l'impasse)
        vprism(st, cwise(clip_half(UB, 1, 0, -x0c)), wy, D["top_t"], "bossage", top=False)     # de part et d'autre du couloir
        vprism(st, cwise(clip_half(UB, -1, 0, x1c)), wy, D["top_t"], "bossage", top=False)
        vprism(st, cwise([(x0c, zc), (x1c, zc), (x1c, bk), (x0c, bk)]), wy + DC["h"], D["top_t"], "bossage", top=False, bottom=True)   # linteau, plafond
        walk.poly([(x0c, wy, zc), (x1c, wy, zc), (x1c, wy, bk), (x0c, wy, bk)], "walk", facing=(0, 1, 0))                             # sol du couloir
        if details:
            talus_polyline(st, [(s * tw, -2.0), (s * tw, ft), (s * fx, ft), (s * cx, fc)], cen)
    # ---- bloc central x +-(6.2..10) + massif au-dessus de l'arc
    ax, asp = D["arch"]
    for s in (-1, 1):
        a, b = sorted((s * ax, s * cx))
        st.box(a, b, C["buried_y"], D["top_c"], fc, bk, "courtine_haut", bevel=bev)
        if details:
            st.prism_x(a, b, [(-0.5, fc - 0.5), (0.0, fc - 0.5), (2.0, fc), (-0.5, fc)], ["fond"] * 5)
    da = drop_arch(-ax, ax, asp, sg, 0.6)
    for (xa, ya), (xb, yb) in zip(da[:-1], da[1:]):
        st.poly([(xb, yb, fc), (xa, ya, fc), (xa, D["top_c"], fc), (xb, D["top_c"], fc)], "courtine_haut", facing=(0, 0, -1))
        st.poly([(xa, ya, fc), (xb, yb, fc), (xb, yb, zr), (xa, ya, zr)], "arc", facing=(-(xa + xb) / 2, asp + 1.0 - (ya + yb) / 2, 0))
        st.poly([(xb, yb, zr - 0.02), (xa, ya, zr - 0.02), (xa, ph, zr - 0.02), (xb, ph, zr - 0.02)], "courtine_haut", facing=(0, 0, -1))   # tympan
    st.poly([(-ax, D["top_c"], fc), (ax, D["top_c"], fc), (ax, D["top_c"], bk), (-ax, D["top_c"], bk)], "parapet")
    st.poly([(ax, wy, bk), (-ax, wy, bk), (-ax, D["top_c"], bk), (ax, D["top_c"], bk)], "courtine_haut")
    # jambages du portail en assises alternees (ablaq, lithographie de Roberts) : bandes "arc" / "pile"
    hb = 0.75; n = int(math.ceil((ph + 0.5) / hb))
    for s in (-1, 1):
        a, b = sorted((s * px, s * ax))
        for k in range(n):
            y0 = -0.5 + k * hb; y1 = min(ph, y0 + hb)
            st.poly([(a, y0, zr), (b, y0, zr), (b, y1, zr), (a, y1, zr)], "arc" if k % 2 else "pile", facing=(0, 0, -1))
    if details:
        ro = drop_arch(-ax - D["outer_ring"], ax + D["outer_ring"], asp, sg, 0.6)
        arch_ring(st, da, ro, fc - 0.25, fc, "arc")                                               # archivolte moulee
        for s in (-1, 1):
            a, b = sorted((s * ax, s * (ax + D["outer_ring"])))
            st.box(a, b, 0.0, asp, fc - 0.25, fc, "arc")
        nv = 9                                                                                   # linteau a claveaux alternes
        for k in range(nv):
            xa = -px - 0.3 + (2 * px + 0.6) * k / nv; xb = -px - 0.3 + (2 * px + 0.6) * (k + 1) / nv
            st.box(xa, xb, ph, ph + 0.9, zr - 0.12, zr, "arc" if k % 2 else "pile")
        st.prism_x(-3.4, 3.4, [(ph + 1.1, zr), (ph + 1.1, zr - 0.15), (ph + 2.6, zr - 0.15), (ph + 2.6, zr)], ["arc"] * 5)  # fronton plat
        st.box(-2.2, 2.2, ph + 3.0, ph + 4.3, zr - 0.06, zr, "bossage")                          # inscription
    # ---- decor des tours : breteche d'angle cote porte (face avant + flanc), medaillons, archeres
    M = D["mach"]
    for s in (-1, 1):
        cen = (s * (tw + cx) / 2, (ft + bk) / 2)
        Cc = (s * fx, ft); A = (s * (fx + M["front"]), ft)
        fl = (s * (cx - fx), fc - ft); fL = math.hypot(*fl); B = (Cc[0] + fl[0] / fL * M["flank"], Cc[1] + fl[1] / fL * M["flank"])
        if li <= 3:
            corner_machicolation(st, A, Cc, B, cen, M["proj"], M["y0"], M["y1"], details, slits=(1, 1))
        if details:
            for xx, yy in ((s * 24.5, 9.0), (s * 19.5, 9.0)):
                octagon_disc(st, xx, yy, ft - 0.15, ft, 0.5, "arc")
            for xx, yy in ((s * 8.1, 11.5), (s * 8.1, 6.0)):
                octagon_disc(st, xx, yy, fc - 0.15, fc, 0.5, "arc")
            for xx, y0 in ((s * 24.5, 12.0), (s * 19.5, 12.0), (s * 21.8, 18.8)):
                st.box(xx - 0.06, xx + 0.06, y0, y0 + 1.4, ft - 0.02, ft, "pile")
            st.box(s * 8.1 - 0.06, s * 8.1 + 0.06, 15.0, 16.4, fc - 0.02, fc, "pile")
            (nf, uf) = out_normal(Cc, (s * cx, fc), cen)[0], out_normal(Cc, (s * cx, fc), cen)[1]
            for t, y0 in ((0.55, 9.0), (0.55, 18.8), (0.8, 12.0)):                       # archeres sur le flanc (tir vers la porte)
                P = (Cc[0] + (s * cx - Cc[0]) * t, Cc[1] + (fc - Cc[1]) * t)
                thin_on_face(st, P, nf, uf, 0.06, y0, y0 + 1.4, 0.02, "pile")
    # ---- haut du bloc central : petite breteche a fenetre, deux echauguettes octogonales, tourelle sur la porte
    if li <= 3:
        corbelled_box(st, 0.0, 2.0, 16.4, 18.6, fc, 0.9, 1, details)
        for s in (-1, 1):
            round_turret(st, s * 4.6, fc, 0.75, 16.2, 18.9, details)
    # ---- couronnement : bandeau, merlons ottomans
    dk = D["deck"]
    decks = {}
    for s in (-1, 1):
        T = dm_tower(s); raw = [(s * x, z) for x, z in [(tw, bk), (tw, ft), (fx, ft), (cx, fc), (cx, bk)]]
        Dk = offset_poly(raw, [0.25, 0.25, 0.25, 0.0, 0.0])                  # larmier : cote exterieur, face avant, flanc
        decks[s] = Dk
        vprism(st, cwise(Dk), D["top_t"], D["top_t"] + dk, "haut", top=True, bottom=True)
    st.box(-cx, cx, D["top_c"], D["top_c"] + dk, fc - 0.2, bk, "haut", bevel=bev)
    if merlons:
        yt, yc = D["top_t"] + dk, D["top_c"] + dk
        for s in (-1, 1):
            Dk = decks[s]; n = len(Dk); cen = (sum(p[0] for p in Dk) / n, sum(p[1] for p in Dk) / n)
            for i in range(n):                                               # tous les bords du sommet de la tour (bord arriere coupe par la cage)
                P, Q = Dk[i], Dk[(i + 1) % n]
                (nx_, nz_), _ = out_normal(P, Q, cen)
                merlons_seg(st, P, Q, yt, (-nx_, -nz_), 0.6, details)
        ottoman_merlons(st, -cx + 0.3, cx - 0.3, yc, fc - 0.2, 0.6, details)
        # tourelle couronnee au-dessus de la porte (restituee en 2011 ; presente avant 1967)
        st.box(-1.8, 1.8, yc, yc + 2.4, fc - 0.2, fc + 3.0, "haut", bevel=bev)
        ottoman_merlons(st, -1.7, 1.7, yc + 2.4, fc - 0.2, 0.5, details, step=1.15)
    for s in (-1, 1):                                                                          # portes ouvertes des couloirs des tours (chemin de ronde)
        open_door(st, s * D["door_corr"]["xm"], bk, wy, D["door_corr"]["w"], D["door_corr"]["h"], details)
    return st, walk, wd

def build_damascus_end(C, side, merlons, details):
    return build_enceinte_end(dict(C, length=2 * DM["half"]), side, merlons, details)

# ================================================================ TOUR TRAVERSANTE 20 m (demande 2026-11-28)
# Contrairement aux tower_c vanilla (tour a l'avant, chemin de ronde derriere), la tour prend toute l'epaisseur du mur,
# deborde devant et derriere, et le chemin de ronde (y 15) la traverse par un passage voute.
# Module de 20 m : bouts x +-8..10 au gabarit du kit ; courtines x +-(6..8) ; tour x -6..6.
TW = dict(tx=6.0, fz=-4.5, bz=13.8, top=24.0, crown=25.0, pz0=2.0, pz1=7.0, spring=18.0, k=0.6)

def arch_ring_x(b, inner, outer, x0, x1, role):
    """Rouleau d'arc dans le plan (z, y), epaisseur de x0 a x1 (x0 < x1) ; inner/outer : listes (z, y)."""
    for (ia, ja), (ib, jb), (oa, pa), (ob, pb) in zip(inner[:-1], inner[1:], outer[:-1], outer[1:]):
        b.poly([(x0, ja, ia), (x0, pa, oa), (x0, pb, ob), (x0, jb, ib)], role)
        b.poly([(x1, jb, ib), (x1, pb, ob), (x1, pa, oa), (x1, ja, ia)], role)
        b.poly([(x0, pa, oa), (x1, pa, oa), (x1, pb, ob), (x0, pb, ob)], role)

def build_tower(C, li, segs, merlons, details):
    T = TW; st, walk, wd = Builder(), Builder(), Builder()
    L = C["length"] / 2; e = L - C["end_strip"]; tx, fz, bz = T["tx"], T["fz"], T["bz"]
    ci = C["inner_z"]; oz = C["outer_z"]; pi, wy = C["parapet_inner_z"], C["walk_y"]
    bev = C["bevel"] if details else 0.0; sg = max(segs, 4)
    # ---- courtines x +-(6..8) et bouts x +-(8..10)
    for a, b in ((-e, -tx), (tx, e)):
        enceinte_body(st, C, ci, a, b)
        walk.poly([(a, wy, pi), (b, wy, pi), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
        parapet(st, C, a, b, merlons, details)
        st.box(a, b, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
        if details:
            st.box(a, b, C["cordon_y0"], C["cordon_y1"], oz - C["cordon_proj"], oz, "cordon", bevel=C["bevel"])
            st.box(a, b, C["corniche_y0"], wy, oz - C["corniche_proj"], oz, "haut", bevel=C["bevel"])
    for a, b in ((-L, -e), (e, L)):
        enceinte_body(st, C, ci, a, b, low_y=C["end_strip_low_y"])
        st.box(a, b, C["end_strip_low_y"], wy - SINK, 3.0, ci, "courtine_haut")
        walk.poly([(a, wy, 3.0), (b, wy, 3.0), (b, wy, C["inner_lip_z"]), (a, wy, C["inner_lip_z"])], "walk")
        st.box(a, b, wy, C["inner_lip_y"], C["inner_lip_z"], ci, "parapet")
    # ---- tour : bloc avant, bloc arriere, socle sous le passage, voute
    z0, z1 = T["pz0"], T["pz1"]
    st.box(-tx, tx, C["buried_y"], T["top"], fz, z0, "bossage", bevel=bev)
    st.box(-tx, tx, C["buried_y"], T["top"], z1, bz, "bossage", bevel=bev)
    st.box(-tx, tx, C["buried_y"], wy - SINK, z0, z1, "bossage")
    walk.poly([(-tx, wy, z0), (tx, wy, z0), (tx, wy, z1), (-tx, wy, z1)], "walk")
    va = drop_arch(z0, z1, T["spring"], sg, T["k"])                 # profil (z, y) de la voute
    for (za, ya), (zb, yb) in zip(va[:-1], va[1:]):
        zm_, ym_ = (za + zb) / 2, (ya + yb) / 2
        st.poly([(-tx, ya, za), (tx, ya, za), (tx, yb, zb), (-tx, yb, zb)], "arc",
                facing=(0, T["spring"] + 1.0 - ym_, (z0 + z1) / 2 - zm_))                              # intrados (vers le passage)
        for s in (-1, 1):                                                                     # tympans des faces laterales
            xw = s * tx
            q = [(xw, ya, za), (xw, yb, zb), (xw, T["top"], zb), (xw, T["top"], za)]
            st.poly(q if s > 0 else q[::-1], "bossage", facing=(s, 0, 0))
    for zz, s in ((z0, 1), (z1, -1)):                                                         # piedroits du passage (au-dessus du socle)
        q = [(-tx, wy - SINK, zz), (tx, wy - SINK, zz), (tx, T["spring"], zz), (-tx, T["spring"], zz)]
        st.poly(q if s > 0 else q[::-1], "courtine_haut", facing=(0, 0, s))
    st.poly([(-tx, T["top"], z0), (tx, T["top"], z0), (tx, T["top"], z1), (-tx, T["top"], z1)], "parapet")
    if details:
        for s in (-1, 1):                                                                     # rouleaux d'arc des deux entrees
            ro = drop_arch(z0 - 0.45, z1 + 0.45, T["spring"], sg, T["k"])
            x0, x1 = (s * tx, s * tx + 0.18) if s > 0 else (s * tx - 0.18, s * tx)
            arch_ring_x(st, va, ro, x0, x1, "arc")
            for za, zb in ((z0 - 0.45, z0), (z1, z1 + 0.45)):
                st.box(x0, x1, wy, T["spring"], za, zb, "arc")
        # talus devant et derriere, cordon, archeres
        st.prism_x(-tx, tx, [(-0.5, fz - 0.6), (0.0, fz - 0.6), (2.5, fz), (-0.5, fz)], ["fond"] * 5)
        st.prism_x(-tx, tx, [(-0.5, bz), (2.5, bz), (0.0, bz + 0.6), (-0.5, bz + 0.6)], ["fond"] * 5)
        st.box(-tx - 0.12, tx + 0.12, C["cordon_y0"], C["cordon_y1"], fz - 0.12, bz + 0.12, "cordon", bevel=C["bevel"])
        for zf, sgn in ((fz, -1), (bz, 1)):
            for xx in (-3.0, 0.0, 3.0):
                for y0 in (7.0, 18.5):
                    if y0 == 7.0 and xx != 0.0: continue
                    st.box(xx - 0.07, xx + 0.07, y0, y0 + 1.5, zf - 0.02 if sgn < 0 else zf, zf if sgn < 0 else zf + 0.02, "pile")
        for s in (-1, 1):                                                                     # archeres laterales (parties qui depassent)
            xw = s * tx
            for zz in (fz + 2.0, bz - 2.0):
                st.box(xw - 0.02 if s > 0 else xw, xw if s > 0 else xw + 0.02, 18.5, 20.0, zz - 0.07, zz + 0.07, "pile") if False else \
                st.box(min(xw, xw + s * 0.02), max(xw, xw + s * 0.02), 18.5, 20.0, zz - 0.07, zz + 0.07, "pile")
    if li <= 3:
        corbelled_box(st, 0.0, 2.6, 19.6, 22.0, fz, 1.1, 2, details)                           # breteche sur le front
    # ---- couronnement : consoles, bandeau en encorbellement, parapet a merlons et archeres
    over = 0.35; ct = T["top"]
    if details:
        for k in range(int(2 * tx / 1.1) + 1):
            xk = -tx + 0.35 + k * 1.1
            if xk > tx - 0.3: break
            for zf, sgn in ((fz, -1), (bz, 1)):
                prof = [(ct - 0.7, zf), (ct, zf), (ct, zf - over), (ct - 0.15, zf - over)] if sgn < 0 else \
                       [(ct - 0.7, zf), (ct - 0.15, zf + over), (ct, zf + over), (ct, zf)]
                st.prism_x(xk - 0.14, xk + 0.14, prof, ["haut"] * 5)
    X0, X1, Z0, Z1 = -tx - over, tx + over, fz - over, bz + over
    st.box(X0, X1, ct, T["crown"], Z0, Z1, "haut", bevel=bev)
    if merlons:
        y0 = T["crown"]; mh = 1.5; th = 0.6
        def edge(a0, a1, fixed, along_x, inward):
            n = max(1, int(round((a1 - a0) / 2.4))); w = (a1 - a0) / n
            for k in range(n):
                a = a0 + k * w + 0.5; b = a0 + (k + 1) * w - 0.5
                f0, f1 = (fixed, fixed + th) if inward > 0 else (fixed - th, fixed)
                if along_x: st.box(a, b, y0, y0 + mh, f0, f1, "parapet", bevel=bev)
                else: st.box(f0, f1, y0, y0 + mh, a, b, "parapet", bevel=bev)
                if details:
                    m = (a + b) / 2
                    if along_x: st.box(m - 0.06, m + 0.06, y0 + 0.3, y0 + 1.1, f0 - 0.01, f0, "pile")
                    else: st.box(f0 - 0.01, f0, y0 + 0.3, y0 + 1.1, m - 0.06, m + 0.06, "pile")
        edge(X0 + 0.6, X1 - 0.6, Z0, True, 1); edge(X0 + 0.6, X1 - 0.6, Z1, True, -1)
        edge(Z0 + 0.6, Z1 - 0.6, X0, False, 1); edge(Z0 + 0.6, Z1 - 0.6, X1, False, -1)
        for cx_ in (X0, X1 - 1.0):
            for cz_ in (Z0, Z1 - 1.0):
                st.box(cx_, cx_ + 1.0, y0, y0 + mh, cz_, cz_ + 1.0, "parapet", bevel=bev)
    return st, walk, wd

VARIANTS = [
    ("jerusalem_citadel_straight", "citadelle", {}),
    ("jerusalem_wall_straight", "enceinte", {}),
    ("jerusalem_wall_straight_arches", "enceinte", {"arches": True}),
    ("jerusalem_wall_straight_stairs_stone", "enceinte", {"stairs": "pierre"}),
    ("jerusalem_wall_straight_stairs_wood", "enceinte", {"stairs": "bois"}),
    ("jerusalem_wall_straight_hourds", "enceinte", {"hourds": True}),
    ("jerusalem_wall_straight_stairs_door", "enceinte", {"stairs": "porte"}),   # mi-hauteur + porte + teleportation
    ("jerusalem_wall_straight_toit", "enceinte", {"toit": True}),
    ("jerusalem_wall_straight_stairs_door_toit", "enceinte", {"stairs": "porte", "toit": True}),      # abri en charpente sur le chemin de ronde
    ("jerusalem_wall_straight_narrow", "enceinte", {"narrow": True}),
    ("jerusalem_wall_gateway", "porte", {}),
    ("jerusalem_wall_gatehouse", "tour_porte", {}),
    ("jerusalem_wall_gate_damascus", "damas", {}),
    ("jerusalem_wall_tower", "tour", {}),                            # tour traversante : passage voute du chemin de ronde                    # porte speciale : porte de Damas, 60 m                   # tour-porte 40 m plus haute que les murs                          # porte standard, style porte de Jaffa   # essai : chemin de ronde etroit
]

# ---------------------------------------------------------------- reglages Total War
def copy_pg(src, dst):
    for p in src.bl_rna.properties:
        k = p.identifier
        if k in ("rna_type", "name") or (p.is_readonly and p.type != "COLLECTION"):
            continue
        if p.type == "COLLECTION":
            dc = getattr(dst, k); dc.clear()
            for it in getattr(src, k): copy_pg(it, dc.add())
        elif p.type == "POINTER":
            copy_pg(getattr(src, k), getattr(dst, k))
        else:
            try: setattr(dst, k, getattr(src, k))
            except (AttributeError, TypeError): pass

def load_template(path):
    from io_scene_rmv2 import import_rmv2
    root, _ = import_rmv2.import_file(bpy.context, path, {"import_lods": "ALL", "build_materials": True, "texture_root": "",
                                                          "create_attach_empties": False, "global_scale": 1.0})
    lod0 = sorted(root.children, key=lambda c: c.rmv2.camera_distance)[0]
    objs = list(lod0.objects)
    stone = next(o for o in objs if any("stonewall" in t.path for t in o.rmv2.textures))
    walk = next(o for o in objs if any("walkway" in t.path for t in o.rmv2.textures))
    return root, stone, walk

def run(C, only=None):
    troot, tstone, twalk = load_template(C["template"])
    allroots = {}
    for key, family, variant in VARIANTS:
        if only and key not in only: continue
        for c in list(bpy.data.collections):
            if c.name.startswith(key + "_piece"):
                for o in list(c.all_objects): bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
        roots = {}
        pnames = ("piece01", "piece03", "piece04", "piece05") if family == "porte" else ("piece01", "piece03", "piece04") if family == "tour_porte" else ("piece01", "piece03", "piece04") if family == "damas" else ("piece01", "piece02", "piece03") if family == "tour" else ("piece01", "piece02", "piece03")
        for pname in pnames:
            root = bpy.data.collections.new(f"{key}_{pname}_destruct01"); bpy.context.scene.collection.children.link(root)
            copy_pg(troot.rmv2, root.rmv2); root.rmv2.is_rmv2_root = True; root.rmv2.skeleton_name = ""; roots[pname] = root
            for li, (dist, segs, merl, arc, det) in enumerate(LODS):
                lc = bpy.data.collections.new(f"{key}_{pname}_lod{li + 1:02d}"); root.children.link(lc)
                lc.rmv2.lod_level = li; lc.rmv2.camera_distance = dist; lc.rmv2.quality_level = 0
                if hasattr(lc.rmv2, "lod_values_set"): lc.rmv2.lod_values_set = True
                side = -1 if pname == "piece02" else 1
                if family == "tour":
                    if pname == "piece01": s, w, wd = build_tower(C, li, segs, merl, det)
                    else: s, w, wd = build_enceinte_end(C, side, merl, det)
                elif family == "damas":
                    if pname == "piece01": s, w, wd = build_damascus(C, li, segs, merl, det)
                    else: s, w, wd = build_damascus_end(C, -1 if pname == "piece04" else 1, merl, det)
                elif family == "tour_porte":
                    if pname == "piece01": s, w, wd = build_gatehouse(C, li, segs, merl, det)
                    elif pname == "piece05": s, w, wd = build_breteche_tour(C, li, det)
                    else: s, w, wd = build_gatehouse_end(C, -1 if pname == "piece04" else 1, merl, det)
                elif family == "porte":
                    if pname == "piece01": s, w, wd = build_gateway(C, li, segs, merl, det)
                    elif pname == "piece05": s, w, wd = build_breteche(C, li, det)
                    else: s, w, wd = build_enceinte_end(C, -1 if pname == "piece04" else 1, merl, det)
                elif family == "citadelle":
                    s, w = build_piece01(C, segs, merl, arc, det) if pname == "piece01" else build_end(C, side, merl, det)
                    wd = None
                else:
                    s, w, wd = build_enceinte(C, variant, li, segs, merl, det) if pname == "piece01" else build_enceinte_end(C, side, merl, det, narrow=variant.get("narrow", False))
                for b, tmpl in ((s, tstone), (w, twalk), (wd, twalk)):
                    if b is None or len(b.bm.faces) == 0:
                        if b is not None: b.bm.free()
                        continue
                    nm = f"{pname}_destruct01_lod{li + 1:02d}"
                    o = b.finish(nm, C); lc.objects.link(o)
                    copy_pg(tmpl.rmv2, o.rmv2); o.rmv2.model_name = nm
                    if tmpl.data.materials: o.data.materials.append(tmpl.data.materials[0])
                if li > 0:
                    bpy.context.view_layer.layer_collection.children[root.name].children[lc.name].hide_viewport = True
        allroots[key] = roots
        if C["out_dir"]:
            export_all(C, roots, key)
    for o in list(troot.all_objects): bpy.data.objects.remove(o)
    for c in list(troot.children_recursive) + [troot]: bpy.data.collections.remove(c)
    return allroots

def export_all(C, roots, key):
    from io_scene_rmv2 import export_rmv2
    os.makedirs(C["out_dir"], exist_ok=True)
    for pname, root in roots.items():
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[root.name]
        for o in bpy.context.selected_objects: o.select_set(False)
        for o in root.all_objects: o.select_set(True)
        path = os.path.join(C["out_dir"], key, f"{key}_{pname}_destruct01.rigid_model_v2")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        st, warn = export_rmv2.export_file(bpy.context, path, {"source": "AUTO", "version": "6", "skeleton_name": "",
                                                               "apply_modifiers": True, "high_precision": True,
                                                               "write_attach_points": True, "global_scale": 1.0})
        print("export", path, st, warn or "")

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for i, a in enumerate(argv):
        if a == "--template": CONFIG["template"] = argv[i + 1]
        if a == "--out": CONFIG["out_dir"] = argv[i + 1]
    run(CONFIG)

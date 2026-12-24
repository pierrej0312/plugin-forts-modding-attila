# -*- coding: utf-8 -*-
"""Conversion des exports Photoshop (PNG/TGA) en DDS au format des textures de batiments Attila (lu sur eastern_fort_*) :
  _diffuse    DXT1, chaine de mips complete ; transparence 1 bit dans les zones alpha (P9 chaine d'angle), comme les DXT1 a decoupe du vanilla ;
              atlas de calques (alpha=True) : DXT5, transparence progressive (la suie en a besoin ; rendu du jeu a tester)
  _normal     DXT5, R = 255, G = Y, B = 0, A = X, convention DirectX (vert vers le bas de l'image), mips renormalises
  _specular   DXT1 (taille reduite, 1/4 par defaut ; vanilla 1/8)
  _gloss_map  DXT1, R = gloss, G = 0,48 x R (rapport median mesure sur le vanilla, role de G non verifie), B = 0
En-tete DDS recopie du vanilla : flags 0xA1007, caps 0x401008, pixel format FOURCC (+0x80000000 pour la normal map).
Les marges des bandes (atlas_layout_mk1212) sont remplies automatiquement : raccord (champs) ou recopie du bord (bords).
Usage : python3 mk1212_dds.py <dossier_entree> <dossier_sortie> [atlas ...]
  entree : <nom_atlas>_diffuse.png, <nom_atlas>_hauteur.png (ou _normal_directx.png), <nom_atlas>_gloss.png, <nom_atlas>_specular.png
"""
import sys, os, struct, glob
import numpy as np
from PIL import Image
import etcpak
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atlas_layout_mk1212 import ATLAS, zone_px
from bc1a import fix_alpha_blocks

GLOSS_G_RATIO = 0.482          # mesure : mediane G/R de eastern_fort_stonewall_atlas_gloss_map (a confirmer en jeu)
RELIEF_M = 0.08                # hauteur (m) d'un ecart noir -> blanc dans le calque HAUTEUR (reglable)

def fill_margins(a, img):
    """img : (H, W, C) float. Remplit les marges de chaque bande selon son type."""
    out = img.copy()
    for z in a["zones"]:
        (x0, y0, x1, y1), (u0, u1) = zone_px(a, z)
        if u0 == y0: continue
        h = u1 - u0; m0 = u0 - y0; m1 = y1 - u1
        if z["type"] == "chaine":  # V : recopie du bord ; U : raccord a l'interieur de chaque variante (tranche de 10,08 m)
            out[y0:u0, x0:x1] = out[u0:u0 + 1, x0:x1]
            out[u1:y1, x0:x1] = out[u1 - 1:u1, x0:x1]
            mu = z["marge_u"]
            for vx0, vx1 in z["variantes"]:
                out[y0:y1, vx0:vx0 + mu] = out[y0:y1, vx1 - 2 * mu:vx1 - mu]
                out[y0:y1, vx1 - mu:vx1] = out[y0:y1, vx0 + mu:vx0 + 2 * mu]
            continue
        if z["type"] == "champ":   # raccord haut/bas : la marge du haut recopie le bas de la zone utile et inversement
            out[y0:u0, x0:x1] = out[u1 - m0:u1, x0:x1]
            out[u1:y1, x0:x1] = out[u0:u0 + m1, x0:x1]
        else:                       # bord : on prolonge la premiere / derniere ligne
            out[y0:u0, x0:x1] = out[u0:u0 + 1, x0:x1]
            out[u1:y1, x0:x1] = out[u1 - 1:u1, x0:x1]
    return out

def mip_chain(img, normal=False):
    lv = [img]
    while lv[-1].shape[0] > 1 or lv[-1].shape[1] > 1:
        p = lv[-1]; h, w = p.shape[:2]
        if h > 1: p = (p[0::2] + p[1::2]) / 2 if h % 2 == 0 else p
        if w > 1: p = (p[:, 0::2] + p[:, 1::2]) / 2 if w % 2 == 0 else p
        if normal:   # renormalisation de (X, Y, Z) puis repack
            n = p[..., :3]; n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); p = p.copy(); p[..., :3] = n
        lv.append(p)
    return lv

def compress(rgba8, fmt):
    h, w = rgba8.shape[:2]
    H, W = max(4, (h + 3) // 4 * 4), max(4, (w + 3) // 4 * 4)
    if (H, W) != (h, w):
        pad = np.zeros((H, W, 4), np.uint8); pad[:h, :w] = rgba8
        pad[h:, :w] = rgba8[-1:, :]; pad[:, w:] = pad[:, w - 1:w]; rgba8 = pad
    fn = etcpak.compress_bc1 if fmt == "DXT1" else etcpak.compress_bc3
    data = fn(np.ascontiguousarray(rgba8).tobytes(), W, H)
    if fmt == "DXT1" and (rgba8[..., 3] < 128).any():
        data = fix_alpha_blocks(data, rgba8)
    return data

def write_dds(path, levels_rgba8, fmt, normal=False):
    h, w = levels_rgba8[0].shape[:2]
    blocks = [compress(l, fmt) for l in levels_rgba8]
    bs = 8 if fmt == "DXT1" else 16
    linear = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * bs
    hdr = struct.pack("<4s7I", b"DDS ", 124, 0xA1007, h, w, linear, 0, len(blocks)) + b"\0" * 44
    hdr += struct.pack("<2I4s5I", 32, 0x80000004 if normal else 0x4, fmt.encode(), 0, 0, 0, 0, 0)
    hdr += struct.pack("<4I", 0x401008, 0, 0, 0) + b"\0" * 4
    assert len(hdr) == 128
    with open(path, "wb") as f:
        f.write(hdr)
        for b in blocks: f.write(b)

def load(path, size, mode):
    im = Image.open(path).convert(mode)
    if im.size != size: raise SystemExit(f"{path} : taille {im.size}, attendu {size}")
    return np.asarray(im, np.float32) / 255.0

def to8(x): return np.clip(np.rint(x * 255.0), 0, 255).astype(np.uint8)

def normal_from_height(a, hgt):
    """hgt (H, W) 0..1 -> normale DirectX (nx droite, ny bas de l'image), raccord horizontal par enroulement"""
    ppm = a["ppm"] or 100
    hm = hgt * RELIEF_M
    dx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) / 2 * ppm       # dh/dx (m/m), x vers la droite
    dr = np.gradient(hm, axis=0) * ppm                               # dh/dr, r vers le bas
    n = np.stack([-dx, -dr, np.ones_like(hm)], -1)                   # DirectX : ny = -dh/dr (verifie sur la normal map vanilla)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)

def pack_normal(n):
    """(X, Y, Z) -> RGBA rangee Attila"""
    h, w = n.shape[:2]; out = np.zeros((h, w, 4), np.float32)
    out[..., 0] = 1.0; out[..., 1] = n[..., 1] * 0.5 + 0.5; out[..., 2] = 0.0; out[..., 3] = n[..., 0] * 0.5 + 0.5
    return to8(out)

def convert(a, src, dst, secondary_div=4):
    W, H, nom = a["w"], a["h"], a["nom"]; done = []
    f = os.path.join(src, nom + "_diffuse.png")
    if os.path.exists(f):
        simg = load(f, (W, H), "RGBA")
        keep = np.zeros((H, W), bool)
        if a.get("alpha"): keep[:] = True          # atlas de calques : transparence partout
        for z in a["zones"]:
            if z.get("alpha"):
                (x0, y0, x1, y1), _ = zone_px(a, z); keep[y0:y1, x0:x1] = True
        simg[..., 3] = np.where(keep, simg[..., 3], 1.0)
        if (simg[..., 3] < 0.5).any():   # couleur des pixels transparents = pierre la plus proche (evite un liseré sombre aux mips)
            from scipy.ndimage import distance_transform_edt
            _, (iy, ix) = distance_transform_edt(simg[..., 3] < 0.5, return_indices=True)
            simg[..., :3] = simg[iy, ix, :3]
        d = fill_margins(a, simg)
        lv = []
        for l in mip_chain(d):   # alpha moyenne a chaque niveau puis seuil 0,5 (decoupe 1 bit) ; calques : alpha progressif (DXT5)
            l = l.copy()
            if not a.get("alpha"): l[..., 3] = (l[..., 3] >= 0.5).astype(np.float32)
            lv.append(to8(l))
        write_dds(os.path.join(dst, nom + (".dds" if nom.endswith("dirtmap") else "_diffuse.dds")), lv, "DXT5" if a.get("alpha") else "DXT1"); done.append("diffuse")  # salete : nom sans suffixe, comme greek_fort_test_dirtmap.dds
    fh, fn_ = os.path.join(src, nom + "_hauteur.png"), os.path.join(src, nom + "_normal_directx.png")
    if os.path.exists(fh) or os.path.exists(fn_):
        if os.path.exists(fn_):
            nn = load(fn_, (W, H), "RGB") * 2 - 1; nn[..., 2] = np.sqrt(np.clip(1 - nn[..., 0] ** 2 - nn[..., 1] ** 2, 0, 1))
            n = fill_margins(a, nn)
        else:
            n = normal_from_height(a, fill_margins(a, load(fh, (W, H), "L")))
        lv = [pack_normal(l[..., :3]) for l in mip_chain(n, normal=True)]
        write_dds(os.path.join(dst, nom + "_normal.dds"), lv, "DXT5", normal=True); done.append("normal")
    for key, out in (("gloss", "_gloss_map"), ("specular", "_specular")):
        f = os.path.join(src, nom + f"_{key}.png")
        if not os.path.exists(f): continue
        g = fill_margins(a, load(f, (W, H), "L")[..., None])[..., 0]
        g = np.asarray(Image.fromarray(to8(g)).resize((W // secondary_div, H // secondary_div), Image.BOX), np.float32) / 255
        rgb = np.stack([g, g * GLOSS_G_RATIO, np.zeros_like(g)], -1) if key == "gloss" else np.stack([g, g, g], -1)
        lv = [to8(np.concatenate([l, np.ones(l.shape[:2] + (1,), np.float32)], -1)) for l in mip_chain(rgb)]
        write_dds(os.path.join(dst, nom + out + ".dds"), lv, "DXT1"); done.append(key)
    return done

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
    want = sys.argv[3:]
    for a in ATLAS:
        if want and a["nom"] not in want: continue
        print(a["nom"], convert(a, src, dst))

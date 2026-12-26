"""Blocs DXT1 avec transparence 1 bit (mode 3 couleurs : c0 <= c1, index 3 = transparent), comme les textures
vanilla a decoupe (roman_ivy, western_alpha... : DXT1, 55 a 64 % de blocs transparents). Seuls les blocs qui
contiennent un pixel transparent sont re-encodes ; les autres gardent le codage etcpak."""
import numpy as np

def _565(c):  # c : (..., 3) float 0..255 -> uint16
    r = np.clip(np.rint(c[..., 0] * 31 / 255), 0, 31).astype(np.uint16)
    g = np.clip(np.rint(c[..., 1] * 63 / 255), 0, 63).astype(np.uint16)
    b = np.clip(np.rint(c[..., 2] * 31 / 255), 0, 31).astype(np.uint16)
    return (r << 11) | (g << 5) | b

def _rgb(u):  # uint16 -> (..., 3) float
    r = (u >> 11) & 31; g = (u >> 5) & 63; b = u & 31
    return np.stack([r * 255 / 31, g * 255 / 63, b * 255 / 31], -1).astype(np.float32)

def fix_alpha_blocks(blocks, rgba8):
    """blocks : bytes DXT1 de l'image rgba8 (H, W, 4) aux dimensions multiples de 4. Retourne bytes."""
    h, w = rgba8.shape[:2]; bh, bw = h // 4, w // 4
    px = rgba8.reshape(bh, 4, bw, 4, 4).transpose(0, 2, 1, 3, 4).reshape(bh * bw, 16, 4).astype(np.float32)
    transp = px[..., 3] < 128
    sel = np.flatnonzero(transp.any(1))
    if len(sel) == 0: return blocks
    out = np.frombuffer(blocks, np.uint8).reshape(-1, 8).copy()
    for i in sel:
        p = px[i, :, :3]; t = transp[i]; op = ~t
        if not op.any():
            out[i] = [0, 0, 0, 0, 255, 255, 255, 255]; continue   # tout transparent : index 3 partout
        o = p[op]; ax = o.max(0) - o.min(0)
        proj = o @ (ax if ax.any() else np.ones(3))
        a, b = o[proj.argmin()], o[proj.argmax()]
        c0, c1 = int(_565(a)), int(_565(b))
        if c0 > c1: c0, c1 = c1, c0
        pal = np.stack([_rgb(np.uint16(c0)), _rgb(np.uint16(c1)), (_rgb(np.uint16(c0)) + _rgb(np.uint16(c1))) / 2])
        idx = np.argmin(((p[:, None, :] - pal[None]) ** 2).sum(-1), 1)
        idx[t] = 3
        bits = 0
        for k in range(16): bits |= int(idx[k]) << (2 * k)
        out[i, 0:2] = [c0 & 255, c0 >> 8]; out[i, 2:4] = [c1 & 255, c1 >> 8]
        out[i, 4:8] = [bits & 255, (bits >> 8) & 255, (bits >> 16) & 255, (bits >> 24) & 255]
    return out.tobytes()

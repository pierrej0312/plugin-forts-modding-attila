# masque de salissures (png gris du calcul) -> png RGBA au format de l'auteur : meme gris dans RVB et dans l'alpha, texel UV (0,0) blanc.
# usage: python3 mk_mask.py <png gris> <png RGBA> <tga>   (le tga est ecrit avec PIL : convert le retourne ; le dds se fait ensuite avec convert DXT5)
import sys, numpy as np
from PIL import Image
g = np.array(Image.open(sys.argv[1]).convert('L')); g[-4:, :4] = 255
im = Image.fromarray(np.dstack([g, g, g, g]), 'RGBA'); im.save(sys.argv[2]); im.save(sys.argv[3])

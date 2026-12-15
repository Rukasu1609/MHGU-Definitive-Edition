"""title.py : the title splash (the Press A screen's picture) as GU's HD_title01 holds it: a 2048 x 2048 BC1 texture,
one mip, the 1920 x 1080 picture in its top-left corner (the title .gui's rect 0,0 - 1920,1080). Source: module/title.png
(the key art under the logo and DEFINITIVE EDITION line, Capcom's copyright line). module/title.c swaps it in for
HD_title01 in every language, so GU's and the HD UI's title arcs stay untouched."""
import os
import numpy as np
from PIL import Image
import tex

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'module', 'title.png')
FILES = ['title.tex']     # romfs nativeNX/mhgu_de, module/title.c TITLE_PATH
SIZE, W, H = 2048, 1920, 1080


def build(out_dir):
    img = Image.open(SRC).convert('RGBA')
    if img.size != (W, H): raise SystemExit('%s is %dx%d, the splash must be %dx%d' % (SRC, *img.size, W, H))
    full = np.zeros((SIZE, SIZE, 4), np.uint8)
    full[:H, :W] = np.asarray(img)
    with open(os.path.join(out_dir, FILES[0]), 'wb') as f:
        f.write(tex.encode_gu(full, 'bc1', mips=1))
    return FILES

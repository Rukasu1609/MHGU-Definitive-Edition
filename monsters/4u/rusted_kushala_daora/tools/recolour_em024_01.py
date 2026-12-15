"""recolour_em024_01.py : Rusted Kushala Daora's albedo at GU's size, for build_em024_01_arc.py: its own 4U colours with GU
Kushala Daora's painted detail where the two paintings agree (Plum Daimyo Hermitaur's way,
monsters/4u/plum_daimyo_hermitaur/tools/recolour_em019_01.py; the user's rule 2026-12-10: the 4U look, GU detail only where
the result still looks like 4U).

  recolour_em024_01.py PNG     write a preview (4U picture | result) and print the numbers

Premises (C, 2026-12-10): GU em024_00_BM (1024 x 1024) is 4U em031_01_BM's atlas at GU's size (luminance at 4U's size
r >= LAYOUT_MIN, asserted). 4U em082_01_BM (its only albedo, the body, wings, tail and eyes) is em031_01's atlas
repainted (r 0.74: the same islands, rust brown, some islands painted anew). Colour: its 4U texel (lightly blurred
against 4U's ETC1 block noise, bilinear up to GU's size) x GU's detail (tools/recolour_gu.py recolour), EXCEPT where its
4U picture has structure em031's has not (guard(): 8-texel windows whose high-pass luminance correlates below GUARD_R
with em031's, Plum's numbers): there it is its own 4U picture (bicubic), feathered in.
Alpha: its OWN 4U alpha (bilinear up), not GU's: in 4U em082 the albedo alpha is the cutout of its torn wings (wing
material alpha test, reference 0x80; mean 244) and its specular mask sits in the normal map (mask type 2), while GU's
alpha is Kushala's specular mask and wing cutout in one (reference 0x1e). The arc builder writes its own specular map.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, recolour_gu, tex

T_TEX = 0x241F5DEB
GU_ARC = '/nativeNX/arc/enemy/em024_00.arc'
GU_BM = 'enemy\\em024\\em024_00\\mod\\em024_00_BM'
BM_031 = ('em031', 'enemy\\em031\\mod\\em031_01_BM')
BM_082 = ('em082', 'enemy\\em082\\mod\\em082_01_BM')
LAYOUT_MIN = 0.9                 # GU's atlas vs 4U em031_01 luminance at 4U's size
WIN = 8                          # guard window, 4U texels
GUARD_R = 0.5                    # high-pass correlation below this: its own painting
FLAT = 3.0                       # high-pass std below this (both pictures): no structure to judge, GU's detail kept


def tex4u(em, path):
    S = {p: d for p, t, d in arcpack.read(open(os.path.join(ROOT, 'dump/4u/romfs/data/%s.arc' % em), 'rb').read())[1]
         if t == T_TEX}
    return tex.decode(S[path])


def corr(x, y):
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d else 1.0


def guard(t31, t82):
    """(mask 0..1 at 4U size of its own painting, windows flagged, windows)"""
    hp = lambda t: recolour_gu.luma(t.astype(np.float64)) - recolour_gu.blur(recolour_gu.luma(t.astype(np.float64)), 1.5)
    a, b = hp(t31), hp(t82)
    H, W = a.shape
    m = np.zeros((H // WIN, W // WIN))
    for i in range(H // WIN):
        for j in range(W // WIN):
            p, q = a[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN], b[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN]
            if q.std() < FLAT and p.std() < FLAT: continue
            m[i, j] = corr(p, q) < GUARD_R
    full = np.kron(m, np.ones((WIN, WIN)))
    return np.clip(recolour_gu.blur(full, 2.0) * 1.5, 0, 1), int(m.sum()), m.size


def gu_atlas(rom):
    """GU em024_00_BM (RGBA uint8), checked against 4U em031_01's layout"""
    from PIL import Image
    g = tex.decode({p: d for p, t, d in arcpack.read(rom.read(GU_ARC))[1] if t == T_TEX}[GU_BM])
    t31 = tex4u(*BM_031)
    assert g.shape[0] * t31.shape[1] == g.shape[1] * t31.shape[0], 'GU atlas and 4U em031_01 differ in aspect'
    gl = np.asarray(Image.fromarray(np.ascontiguousarray(g[..., :3])).convert('L').resize(t31.shape[1::-1],
                                                                                            Image.BILINEAR), np.float64)
    r = corr(gl, recolour_gu.luma(t31.astype(np.float64)))
    assert r >= LAYOUT_MIN, ("GU Kushala Daora's atlas is not 4U em031_01's layout", r)
    return g, r


def build(rom, notes):
    """the albedo (GU's size, RGBA uint8; alpha = its 4U alpha)"""
    from PIL import Image
    g, r = gu_atlas(rom)
    t31, t82 = tex4u(*BM_031), tex4u(*BM_082)
    assert t31.shape == t82.shape, (t31.shape, t82.shape)
    H, W = g.shape[:2]
    c4 = np.stack([recolour_gu.blur(t82[..., k], 0.5) for k in range(3)], -1)
    v, u = np.meshgrid((np.arange(H) + 0.5) / H, (np.arange(W) + 0.5) / W, indexing='ij')
    colour = recolour_gu.sample(c4, u.ravel(), v.ravel()).reshape(H, W, 3)
    sharp = recolour_gu.recolour(g, colour, W / t82.shape[1])
    mask, n, of = guard(t31, t82)
    m = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float64)[..., None] / 255
    own = np.asarray(Image.fromarray(np.ascontiguousarray(t82[..., :3])).resize((W, H), Image.BICUBIC), np.float64)
    out = sharp.copy()
    out[..., :3] = np.clip(np.round(sharp[..., :3] * (1 - m) + own * m), 0, 255).astype(np.uint8)
    out[..., 3] = np.asarray(Image.fromarray(np.ascontiguousarray(t82[..., 3])).resize((W, H), Image.BILINEAR))
    notes.append('albedo: its 4U colours (em082_01_BM, %d x %d) x GU Kushala Daora\'s detail (em024_00_BM) at %d x %d '
                 '(layout r %.3f vs em031_01), its own 4U picture where it paints what em031 does not (%d of %d 8-texel '
                 'windows); alpha = its 4U alpha (the wing cutout)' % (t82.shape[1], t82.shape[0], W, H, r, n, of))
    return out


if __name__ == '__main__':
    from PIL import Image
    from romfs import RomFS
    notes = []
    img = build(RomFS(paths.GU_ROMFS), notes)
    t82 = tex4u(*BM_082)
    up = np.asarray(Image.fromarray(np.ascontiguousarray(t82[..., :3])).resize(img.shape[1::-1], Image.NEAREST))
    Image.fromarray(np.concatenate([up, img[..., :3]], 1)).save(sys.argv[1])
    print('\n'.join(notes))

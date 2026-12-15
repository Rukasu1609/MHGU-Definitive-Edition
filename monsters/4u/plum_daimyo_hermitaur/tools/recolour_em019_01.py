"""recolour_em019_01.py : Plum Daimyo Hermitaur's body albedo at GU's size, for build_em019_01_arc.py: its own 4U colours
with GU Daimyo Hermitaur's painted detail where the two paintings agree (Emerald Congalala's way,
monsters/4u/emerald_congalala/tools/recolour_em021_01.py; the user's rule 2026-12-10: the 4U look, GU detail only where the
result still looks like 4U).

  recolour_em019_01.py PNG     write a preview (4U picture | result) and print the numbers

Premises (C, 2026-12-10): GU em019_00_BM (1024 x 1024) is ONE atlas where 4U has two maps: its top half (1024 x 512)
is 4U em107_01_BM's layout at 2x (luminance at 512 x 256 vs 4U em107_01_BM r 0.97), its bottom-left quarter is 4U
em107_02_BM's (the shell, r 0.91). 4U em108_01_BM (the body) is em107_01's atlas repainted (r 0.68: the same islands,
Plum's purple with white stripes in some of them), so the body takes the top half; the shell map em108_02_BM is another
painting altogether (r 0.15 against em107_02, 0.15 against GU's quarter): it keeps its own 4U textures (the arc
builder), no GU detail. Body: the 4U colour is read texel for texel (lightly blurred against 4U's ETC1 block noise,
bilinear up to 1024 x 512) and multiplied by GU's detail (tools/recolour_gu.py recolour), EXCEPT where its 4U picture
has structure em107's has not (guard(): 8-texel windows whose high-pass luminance correlates below GUARD_R with
em107's, Emerald's numbers): there it is its own 4U picture (bicubic), feathered in. GU's alpha is kept, as recolour()
does.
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
GU_ARC = '/nativeNX/arc/enemy/em019_00.arc'
GU_BM = 'enemy\\em019\\em019_00\\mod\\em019_00_BM'
BM_107 = ('em107', 'enemy\\em107\\mod\\em107_01_BM')
BM_108 = ('em108', 'enemy\\em108\\mod\\em108_01_BM')
LAYOUT_MIN = 0.9                 # GU's top half vs 4U em107_01 luminance at 4U's size
WIN = 8                          # guard window, 4U texels
GUARD_R = 0.5                    # high-pass correlation below this: Plum's own painting
FLAT = 3.0                       # high-pass std below this (both pictures): no structure to judge, GU's detail kept


def tex4u(em, path):
    S = {p: d for p, t, d in arcpack.read(open(os.path.join(ROOT, 'dump/4u/romfs/data/%s.arc' % em), 'rb').read())[1]
         if t == T_TEX}
    return tex.decode(S[path])


def corr(x, y):
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d else 1.0


def guard(t7, t8):
    """(mask 0..1 at 4U size of Plum's own painting, windows flagged, windows)"""
    hp = lambda t: recolour_gu.luma(t.astype(np.float64)) - recolour_gu.blur(recolour_gu.luma(t.astype(np.float64)), 1.5)
    a, b = hp(t7), hp(t8)
    H, W = a.shape
    m = np.zeros((H // WIN, W // WIN))
    for i in range(H // WIN):
        for j in range(W // WIN):
            p, q = a[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN], b[i * WIN:(i + 1) * WIN, j * WIN:(j + 1) * WIN]
            if q.std() < FLAT and p.std() < FLAT: continue
            m[i, j] = corr(p, q) < GUARD_R
    full = np.kron(m, np.ones((WIN, WIN)))
    return np.clip(recolour_gu.blur(full, 2.0) * 1.5, 0, 1), int(m.sum()), m.size


def gu_top(rom):
    """GU em019_00_BM's top half (RGBA uint8), checked against 4U em107_01's layout"""
    from PIL import Image
    g = tex.decode({p: d for p, t, d in arcpack.read(rom.read(GU_ARC))[1] if t == T_TEX}[GU_BM])
    H, W = g.shape[:2]
    assert (H, W) == (1024, 1024), (H, W)
    top = g[:H // 2]
    t7 = tex4u(*BM_107)
    assert top.shape[0] * t7.shape[1] == top.shape[1] * t7.shape[0], 'GU top half and 4U em107_01 differ in aspect'
    gl = np.asarray(Image.fromarray(np.ascontiguousarray(top[..., :3])).convert('L').resize(t7.shape[1::-1],
                                                                                              Image.BILINEAR), np.float64)
    r = corr(gl, recolour_gu.luma(t7.astype(np.float64)))
    assert r >= LAYOUT_MIN, ("GU Daimyo Hermitaur's top half is not 4U em107_01's layout", r)
    return top, r


def build(rom, notes):
    """the body albedo (1024 x 512 RGBA uint8)"""
    from PIL import Image
    top, r = gu_top(rom)
    t7, t8 = tex4u(*BM_107), tex4u(*BM_108)
    assert t7.shape == t8.shape, (t7.shape, t8.shape)
    H, W = top.shape[:2]
    c4 = np.stack([recolour_gu.blur(t8[..., k], 0.5) for k in range(3)], -1)
    v, u = np.meshgrid((np.arange(H) + 0.5) / H, (np.arange(W) + 0.5) / W, indexing='ij')
    colour = recolour_gu.sample(c4, u.ravel(), v.ravel()).reshape(H, W, 3)
    sharp = recolour_gu.recolour(top, colour, W / t8.shape[1])
    mask, n, of = guard(t7, t8)
    m = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float64)[..., None] / 255
    own = np.asarray(Image.fromarray(np.ascontiguousarray(t8[..., :3])).resize((W, H), Image.BICUBIC), np.float64)
    out = sharp.copy()
    out[..., :3] = np.clip(np.round(sharp[..., :3] * (1 - m) + own * m), 0, 255).astype(np.uint8)
    notes.append('body albedo: its 4U colours (em108_01_BM) x GU Daimyo Hermitaur\'s detail (top half of em019_00_BM) at '
                 '%d x %d (layout r %.3f vs em107_01), its own 4U picture where it paints what em107 does not (%d of %d '
                 '8-texel windows)' % (W, H, r, n, of))
    return out


if __name__ == '__main__':
    from PIL import Image
    from romfs import RomFS
    notes = []
    img = build(RomFS(paths.GU_ROMFS), notes)
    t8 = tex4u(*BM_108)
    up = np.asarray(Image.fromarray(np.ascontiguousarray(t8[..., :3])).resize(img.shape[1::-1], Image.NEAREST))
    Image.fromarray(np.concatenate([up, img[..., :3]], 0)).save(sys.argv[1])
    print('\n'.join(notes))

"""recolour_em003_01.py : Red Khezu's albedo maps = his 4U colours on GU Khezu's (em003_00) sharp maps, through
tools/recolour_gu.py (Black Diablos' and Blue Yian Kut-Ku's method; the user, 2026-11-29: "genauso bei Red Khezu").

Why it fits (C, 2026-11-29, scratch rk/): 4U em037's model is em036's (one mesh 579 -> 582 vertices, seam duplicates;
the same materials and texture slots, his MRL differs only in texture indexes, one map fewer), his normal map RGB
equals Khezu's (only its alpha differs), and of his albedo maps 01_BM (body) and 03_BM (veins) differ from Khezu's,
02_BM (the veins' blend map) is Khezu's byte for byte. GU em003_00 keeps 4U's materials: its body map em003_00_BM
(1024 x 1024, GU repainted) serves body, body_d and body_alpha, and its vein map em003_00_03_BM is 4U Khezu's
em036_03_BM at twice the size (C: mean difference 3 / 255 after a 2 x 2 average, alpha 5 / 255).
  body: his 4U em037_01_BM carried per triangle into GU's layout x GU's luminance detail (recolour_gu.build);
  veins: his 4U em037_03_BM (grey, as Khezu's, brighter: mean 25 vs 14) at GU's size x GU's detail (recolour_gu.
         recolour; the blood meshes have no triangle to carry: their 4U vertex format 0x866b6018 is not read, and the
         layout is the same, C);
  02_BM, normal and specular maps: GU em003_00's.
Lost on the way (S): his 4U normal map's alpha (GU's material reads GU's own maps) and the frenzy look (group 50).

  recolour_em003_01.py PREVIEW_DIR     write the recoloured maps as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
GU_DIR = BS.join(['enemy', 'em003', 'em003_00', 'mod', ''])
U4_ARC = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em037.arc')
BODY = ('XfB_N__E_m01_body', 'XfBAN__E0__m02_body_d', 'XfBAN__E0__m50_body_alpha')
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em003_00.arc',
    gu_dir=GU_DIR,
    gu_models=('em003_00',),
    gu_maps={'em003_00_BM': BODY},
    u4_arc=U4_ARC,
    u4_models=(BS.join(['enemy', 'em037', 'mod', 'em037']),),
    mat_4u={k: (k,) for k in BODY},      # the same material names in both games (his blood meshes are not read)
    unmatched_gu=('XfBA_A0__m03_blood',),   # GU's blood meshes: their vein map is recoloured whole (veins())
    skip_groups=(50,),                   # 4U's frenzy look (XfB__m00_Virus): not on GU's model
)
VEINS_GU, VEINS_4U = 'em003_00_03_BM', BS.join(['enemy', 'em037', 'mod', 'em037_03_BM'])


def veins(rom, notes):
    """GU em003_00_03_BM with his 4U em037_03_BM as the colour (same layout at half the size, asserted on Khezu's)"""
    sys.path.insert(0, paths.GU_PY)
    import arcpack, tex
    G = {p: d for p, t, d in arcpack.read(rom.read(SPEC['gu_arc']))[1] if t == recolour_gu.T_TEX}
    S = {p: d for p, t, d in arcpack.read(open(U4_ARC, 'rb').read())[1] if t == recolour_gu.T_TEX}
    K = {p: d for p, t, d in arcpack.read(open(U4_ARC.replace('em037', 'em036'), 'rb').read())[1]
         if t == recolour_gu.T_TEX}
    g = tex.decode(G[GU_DIR + VEINS_GU])
    mine = tex.decode(S[VEINS_4U]).astype(np.float64)
    khezu = tex.decode(K[VEINS_4U.replace('em037', 'em036')]).astype(np.float64)
    f = g.shape[0] // mine.shape[0]
    assert g.shape[:2] == (f * mine.shape[0], f * mine.shape[1]) and khezu.shape == mine.shape, (g.shape, mine.shape)
    down = g.astype(np.float64).reshape(mine.shape[0], f, mine.shape[1], f, 4).mean((1, 3))
    err = np.abs(down[..., :3] - khezu[..., :3]).mean()
    assert err < 6, ('GU\'s vein map is no longer 4U Khezu\'s at %d x: %.1f' % (f, err))
    colour = np.repeat(np.repeat(recolour_gu.blur(mine[..., :3], 0.6), f, 0), f, 1)
    out = recolour_gu.recolour(g, colour, f)
    notes.append('recolour: %s %s from 4U em037_03_BM x %d (GU = 4U Khezu\'s at that size: mean difference %.1f)' % (
        VEINS_GU, g.shape[:2], f, err))
    return out


def build(rom, notes):
    """{GU em003_00 albedo file name: his recoloured RGBA image}"""
    out = recolour_gu.build(rom, SPEC, notes)
    out[VEINS_GU] = veins(rom, notes)
    return out


if __name__ == '__main__':
    sys.path.insert(0, paths.GU_PY)
    from romfs import RomFS
    from PIL import Image
    notes = []
    res = build(RomFS(paths.GU_ROMFS), notes)
    os.makedirs(sys.argv[1], exist_ok=True)
    for k, v in res.items():
        Image.fromarray(np.ascontiguousarray(v[..., :3])).save(os.path.join(sys.argv[1], k + '.png'))
    for n in notes: print(n)

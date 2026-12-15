"""recolour_em032_01.py : Brute Tigrex's albedo maps = his 4U colours on GU Tigrex's (em032_00) sharp maps, through
tools/recolour_gu.py (Black Diablos' / Blue Yian Kut-Ku's method; the porting guide's recolour lesson).

Why it fits (C, 2026-12-14, scratch mesh.py): 4U em012's model is em011's: the same 25 + 2 meshes, the same groups,
materials and 41 bones, every vertex of every em012 mesh at distance 0 of an em011 vertex of its group. So in 4U Brute
Tigrex is Tigrex's model with other maps: em012_01_BM (body, eyes, wings, tail), em012_02_BM (the rage layer
XfBA_A0__m01_angry) and em012_01_NM_MIRROR differ from em011's; em012_03_BM (the frenzy virus) is em011's byte for
byte (C, scratch compare). GU em032_00's model is 4U em011's with GU's 1024 x 1024 maps (one body atlas for body, eyes,
wings and tail; the rage layer on em032_00_blood_BM). So his colours come from his own 4U maps, carried per triangle
into GU's layout, and the detail from GU Tigrex's maps.
DEVIATION (G, a look point for the user): his 4U normal map differs from Tigrex's (C: the RGB of em012_01_NM_MIRROR is
not em011's), but GU's sharp normal and specular maps are Tigrex's; his fine relief is GU Tigrex's (the porting guide's
sharpness rule: 4U's 256-pixel maps look blurred in GU).

  recolour_em032_01.py PREVIEW_DIR     write the recoloured maps as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em032_00.arc',
    gu_dir=BS.join(['enemy', 'em032', 'em032_00', 'mod', '']),
    gu_models=('em032_00', 'em032_00_tail'),
    # the rage layer's em032_00_blood_BM stays GU's: 4U em012_02_BM is nearly em011_02_BM (per-channel correlation
    # 0.988, means within 1.2 of 255, C, 2026-12-14), and its mesh's 4U vertex format 0x866b6018 is one
    # mod4u2gu.read_4u_vertices does not read (S: no visible difference)
    gu_maps={'em032_00_BM': ('XfB_N__E_m00_body', 'XfB__m02_eye', 'XfBAN__E1__m50_wing')},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em012.arc'),
    u4_models=(BS.join(['enemy', 'em012', 'mod', 'em012']), BS.join(['enemy', 'em012', 'mod', 'em012_tail'])),
    # GU material -> his 4U materials (4U's tail model has its own material on the same body map)
    mat_4u={'XfB_N__E_m00_body': ('XfB_N__E_m00_body', 'XfB_N__E0__m00_tail'),
            'XfB__m02_eye': ('XfB__m02_eye',),
            'XfBAN__E1__m50_wing': ('XfBAN__E1__m50_wing',)},
    unmatched_gu=('XfBA_A0__m01_angry',),
    skip_groups=(50,),           # 4U's frenzy look (the virus material, not on GU's model; frenzy_model adds it)
)


def build(rom, notes):
    """{GU em032_00 albedo file name: his recoloured RGBA image}"""
    return recolour_gu.build(rom, SPEC, notes)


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

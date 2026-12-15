"""recolour_em007_02.py : Black Diablos' albedo maps = his 4U colours on GU Diablos' (em007_00) sharp maps, through
tools/recolour_gu.py (the user, 2026-11-29: "könnte man die normalen Texturen aus MHGU nehmen und schwarz färben?").

Why it fits (C, scratch t2/): 4U em100's model is em099's (every mesh has a twin with the same positions, UVs and
normals; two only reorder or repeat vertices), and em100_01_NM_MIRROR is em099_01_NM_MIRROR's RGB byte for byte: in 4U
Black Diablos is Diablos' model with other albedo maps. GU em007_00's model is 4U em099's (positions within 5e-5 of 4U's
on 23 of 28 meshes, within 0.018 on GU's reshaped horn / tail stumps); GU repainted it at 1024 x 1024 and moved 4U's
body02 parts into its one body atlas. So his colours come from his own 4U maps (em100_01 / 02 / 03_BM, the tail's
too), carried per triangle into GU's layout, and the detail from GU Diablos' maps.
History: 0.2.3 multiplied GU's albedo by the 4U Diablos -> Black Diablos colour change; GU's sand yellow then showed
on his tail club ("fast gelblich", the user's screenshot of 0.2.4), so 0.2.5 takes the colour from his own 4U maps.

  recolour_em007_02.py PREVIEW_DIR     write the recoloured maps as PNG without building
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
    gu_arc='/nativeNX/arc/enemy/em007_00.arc',
    gu_dir=BS.join(['enemy', 'em007', 'em007_00', 'mod', '']),
    gu_models=('em007_00', 'em007_00_tail'),
    gu_maps={'em007_00_BM': ('XfB_N__E_m00_body01', 'XfB_0__m01_eye'), 'em007_00_wing_BM': ('XfBAN__E0__m50_wing',)},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em100.arc'),
    u4_models=(BS.join(['enemy', 'em100', 'mod', 'em100']), BS.join(['enemy', 'em100', 'mod', 'em100_tail'])),
    # GU material -> his 4U materials (GU merged body02 into body01; 4U's tail model has its own material)
    mat_4u={'XfBAN__E0__m50_wing': ('XfBAN__E0__m50_wing',),
            'XfB_N__E_m00_body01': ('XfB_N__E_m00_body01', 'XfB_N__E_m00_body02', 'XfB_N__E_m00_tail'),
            'XfB_0__m01_eye': ('XfB_0__m01_eye',)},
    skip_groups=(50, 51),        # 4U's frenzy look (a second eye on the same spot, other UVs): not on GU's model
)


def build(rom, notes):
    """{GU em007_00 albedo file name: his recoloured RGBA image}"""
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

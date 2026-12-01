"""recolour_em009_01.py : Purple Gypceros' albedo map = his 4U colours on GU Gypceros' (em009_00) sharp map, through
tools/recolour_gu.py (Black Diablos' and Blue Yian Kut-Ku's method; the user, 2026-11-29: "genauso bei ... Purple
Gypceros").

Why it fits (C, 2026-11-29, scratch rk/): 4U em010's model is em009's (the same meshes and materials), his normal map
em010_01_NM_MIRROR is Gypceros' byte for byte and only his albedo em010_01_BM differs: in 4U Purple Gypceros is
Gypceros' model with another albedo map. GU em009_00 keeps 4U's materials on one 1024 x 1024 map em009_00_BM (body,
wing, light, eye, and GU's added eye_add, which sits where 4U's eye meshes are). So his colour comes from his own 4U
map, carried per triangle into GU's layout, and the detail from GU Gypceros' map.
Lost on the way (S): the frenzy look (group 50, a second eye) and his 4U MRL (GU's material file is used, as GU's).

  recolour_em009_01.py PREVIEW_DIR     write the recoloured map as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em009_00.arc',
    gu_dir=BS.join(['enemy', 'em009', 'em009_00', 'mod', '']),
    gu_models=('em009_00',),
    gu_maps={'em009_00_BM': ('XfB_N__E_m00_body', 'XfBAN__E0__m50_wing', 'XfBA0__m01_light', 'XfBA0__m02_eye',
                             'XfBA0__m03_eye_add')},
    u4_arc=os.path.join(ROOT, 'dump', 'romfs', 'data', 'em010.arc'),
    u4_models=(BS.join(['enemy', 'em010', 'mod', 'em010']),),
    # GU material -> his 4U materials (GU's eye_add is its own; it lies on 4U's eye meshes)
    mat_4u={'XfB_N__E_m00_body': ('XfB_N__E_m00_body',), 'XfBAN__E0__m50_wing': ('XfBAN__E0__m50_wing',),
            'XfBA0__m01_light': ('XfBA0__m01_light',), 'XfBA0__m02_eye': ('XfBA0__m02_eye',),
            'XfBA0__m03_eye_add': ('XfBA0__m02_eye',)},
    skip_groups=(50,),           # 4U's frenzy look (a second eye on the same spot): not on GU's model
)


def build(rom, notes):
    """{GU em009_00 albedo file name: his recoloured RGBA image}"""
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

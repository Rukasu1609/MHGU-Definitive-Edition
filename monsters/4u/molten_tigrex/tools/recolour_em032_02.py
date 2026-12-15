"""recolour_em032_02.py : Molten Tigrex's albedo map = his 4U colours on GU Tigrex's (em032_00) sharp map, through
tools/recolour_gu.py (Brute Tigrex's recolour_em032_01.py, the porting guide's recolour lesson).

Why it fits (C, 2026-12-14, scratch molten/mesh.py): 4U em080's model is em011's 25 meshes, vertex for vertex, plus 16
glow meshes (material XfBA_AW_0__m01_angry on em080_02_BM, groups 0, 4, 16..24, 101); his body, eyes, wings and tail
use em080_01_BM / em080_01_NM_MIRROR on Tigrex's materials. GU em032_00 is 4U em011's model with GU's 1024 x 1024 maps
(one body atlas). So his colours come from his own 4U map, carried per triangle into GU's layout, and the detail from
GU Tigrex's map. The glow meshes are not recoloured: build_em032_02_arc.py adds them with their own 4U texture.
DEVIATION (G, a look point for the user, Brute's): his fine relief (normal / specular maps) is GU Tigrex's.

  recolour_em032_02.py PREVIEW_DIR     write the recoloured maps as PNG without building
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
    gu_maps={'em032_00_BM': ('XfB_N__E_m00_body', 'XfB__m02_eye', 'XfBAN__E1__m50_wing')},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em080.arc'),
    u4_models=(BS.join(['enemy', 'em080', 'mod', 'em080']), BS.join(['enemy', 'em080', 'mod', 'em080_tail'])),
    mat_4u={'XfB_N__E_m00_body': ('XfB_N__E_m00_body', 'XfB_N__E0__m00_tail'),
            'XfB__m02_eye': ('XfB__m02_eye',),
            'XfBAN__E1__m50_wing': ('XfBAN__E1__m50_wing',)},
    # GU's rage-vein layer: em080 has no such material (C: his materials are eye, body, the glow XfBA_AW_0__m01_angry
    # and wing); the arc hides GU's group 4 for him (module/em032_02.c)
    unmatched_gu=('XfBA_A0__m01_angry',),
    skip_groups=(),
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

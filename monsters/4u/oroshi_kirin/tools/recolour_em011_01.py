"""recolour_em011_01.py : Oroshi Kirin's albedo = its 4U colours on GU Kirin's (em011_00) sharp albedo, through
tools/recolour_gu.py (Black Diablos' route; the user's rule 2026-11-29 for a 4U subspecies that is its parent recoloured).

Why it fits (C, 2026-12-14, scratch oroshi/mdl*.py, lay.py): 4U em035's model is em034's (the same 4 materials, 12
meshes, 24 bones at the same bind positions, the same bounding boxes per material; only 2..6 more vertices on three
materials), and em035_01_NM_MIRROR is em034_01_NM_MIRROR's RGB byte for byte (its alpha, the specular mask, differs by
2 on average): in 4U Oroshi Kirin is Kirin's model with another albedo (em035_01_BM: dark blue-grey where Kirin is
white). GU em011_00's albedo is 4U em034_01_BM's atlas at 4 x the size (luminance r 0.98 at 4U's size); GU's model is
4U Kirin's with a horn mesh of its own (material XfB_N__E_m02_horn, group 103) and one more bone (202). So its colours
come from its own 4U map, carried per triangle into GU's layout, and the detail from GU Kirin's map. GU's horn
material takes 4U's body material (4U Kirin's horn is part of its body mesh, C: no horn material in em034 / em035).

  recolour_em011_01.py PREVIEW_DIR     write the recoloured map as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
BODY = 'XfB_N__E_m01_body'
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em011_00.arc',
    gu_dir=BS.join(['enemy', 'em011', 'em011_00', 'mod', '']),
    gu_models=('em011_00',),
    gu_maps={'em011_00_BM': ('XfBAN__E0__m02_hairalpha', 'XfB__m00_eye', 'XfBA0__m00_hair', BODY,
                             'XfB_N__E_m02_horn')},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em035.arc'),
    u4_models=(BS.join(['enemy', 'em035', 'mod', 'em035']),),
    mat_4u={'XfBAN__E0__m02_hairalpha': ('XfBAN__E0__m02_hairalpha',), 'XfB__m00_eye': ('XfB__m00_eye',),
            'XfBA0__m00_hair': ('XfBA0__m00_hair',), BODY: (BODY,), 'XfB_N__E_m02_horn': (BODY,)},
    skip_groups=(),
)


def build(rom, notes):
    """{GU em011_00 albedo file name: its recoloured RGBA image}"""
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

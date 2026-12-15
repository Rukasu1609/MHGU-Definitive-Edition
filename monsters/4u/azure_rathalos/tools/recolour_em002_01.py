"""recolour_em002_01.py : Azure Rathalos' albedo map = his 4U colours on GU Rathalos' (em002_00) sharp map, through
tools/recolour_gu.py (Black Diablos', Red Khezu's and Pink Rathian's method).

Why it fits (C, the phase-1 study 2026-12-01, ap/p1_ar.json "Model = Rathalos' model"): 4U em004's model is em002's
(the body's 28 meshes the same (group, material, vertex count) set, 9830 of 9833 vertices equal in positions and
normals, 3 wing_l UVs off by at most 0.017; the tail vertex-equal with an equal index buffer; both normal maps
byte-equal to em002's), his albedo maps em004_01_BM (body, tail) and em004_02_BM (wings, eye) differ from Rathalos'.
GU em002_00 keeps 4U's materials on one 1024 x 1024 body map em002_00_BM (body, wings, eye; the tail model's body too).
So:
  em002_00_BM: his 4U em004_01_BM / em004_02_BM carried per triangle into GU's layout x GU's luminance detail
               (recolour_gu.build);
  normal and specular maps (em002_00_NM_MIRROR, em002_00_BM+A): GU Rathalos' under his paths (4U's are Rathalos').
Lost on the way (S): the frenzy look (4U groups 50 / 51, not on GU's model). His 4U shine
(fMaterialStdSpecular.w) is compared with Rathalos' in build_em002_01_arc.py shine().

  recolour_em002_01.py PREVIEW_DIR     write the recoloured map as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
BODY, TAIL = 'XfB_N__E_m00_body', 'XfB_N__E_m00_tail'
WING_L, WING_R, EYE = 'XfBAN__E0__m50_wing_l', 'XfBAN__E0__m51_wing_r', 'XfB__m01_eye'
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em002_00.arc',
    gu_dir=BS.join(['enemy', 'em002', 'em002_00', 'mod', '']),
    gu_models=('em002_00', 'em002_00_tail'),
    gu_maps={'em002_00_BM': (BODY, WING_L, WING_R, EYE)},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em004.arc'),
    u4_models=(BS.join(['enemy', 'em004', 'mod', 'em004']), BS.join(['enemy', 'em004', 'mod', 'em004_tail'])),
    # GU material -> his 4U materials: any of them (GU moved meshes between materials when it merged 4U's two maps
    # into one, Pink Rathian's finding on the same family: GU's tail model uses the body material, 4U's tail model its
    # own)
    mat_4u={g: (BODY, TAIL, WING_L, WING_R, EYE) for g in (BODY, WING_L, WING_R, EYE)},
    skip_groups=(50, 51),        # 4U's frenzy look (a second eye, the XfB__m02_add aura): not on GU's model
)


def build(rom, notes):
    """{GU em002_00 albedo file name: his recoloured RGBA image}"""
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

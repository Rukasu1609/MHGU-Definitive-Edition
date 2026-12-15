"""recolour_em001_01.py : Pink Rathian's albedo map = her 4U colours on GU Rathian's (em001_00) sharp map, through
tools/recolour_gu.py (Black Diablos' and Red Khezu's method).

Why it fits (C, the phase-1 study 2026-12-01): 4U em003's model is em001's (all 29 body and 2 tail meshes byte-equal in
their vertex data: positions, normals, UVs; 43 bones), the same 7 MRL texture slots, her albedo maps em003_01_BM (body,
tail) and em003_02_BM (wings, eye) differ from Rathian's on 97.6 / 99.5 % of the texels, her normal maps only mildly
(about 2 levels on 38 / 43 % of the texels). GU em001_00 keeps 4U's materials on one 1024 x 1024 body map
em001_00_BM (body, wings, eye; the tail model's body too). So:
  em001_00_BM: her 4U em003_01_BM / em003_02_BM carried per triangle into GU's layout x GU's luminance detail
               (recolour_gu.build);
  normal and specular maps (em001_00_NM_MIRROR, em001_00_BM+A): GU Rathian's under her paths.
Lost on the way (S): her 4U normal maps' slight edits (GU's material reads GU's own maps) and the
frenzy look (4U groups 50 / 51, not on GU's model). Her 4U shine (fMaterialStdSpecular.w 0.7 where Rathian has 0.5) is
carried in build_em001_01_arc.py shine().

  recolour_em001_01.py PREVIEW_DIR     write the recoloured map as PNG without building
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
import recolour_gu

BS = '\\'
BODY, WING_L, WING_R, EYE = 'XfBN__E1__m00_body', 'XfBAN__E0__m50_wing_l', 'XfBAN__E0__m51_wing_r', 'XfB__m01_eye'
SPEC = dict(
    gu_arc='/nativeNX/arc/enemy/em001_00.arc',
    gu_dir=BS.join(['enemy', 'em001', 'em001_00', 'mod', '']),
    gu_models=('em001_00', 'em001_00_tail'),
    gu_maps={'em001_00_BM': (BODY, WING_L, WING_R, EYE)},
    u4_arc=os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em003.arc'),
    u4_models=(BS.join(['enemy', 'em003', 'mod', 'em003']), BS.join(['enemy', 'em003', 'mod', 'em003_tail'])),
    # GU material -> her 4U materials: any of them (GU moved meshes between materials when it merged 4U's two maps
    # into one: GU's body material holds the head, which 4U draws with the wing material on em003_02_BM; GU's tail
    # model uses the body material, 4U's tail model its own)
    mat_4u={g: (BODY, 'XfB_N__E_m00_tail', WING_L, WING_R, EYE) for g in (BODY, WING_L, WING_R, EYE)},
    skip_groups=(50, 51),        # 4U's frenzy look (a second eye, the XfB__m02_add aura): not on GU's model
)


def build(rom, notes):
    """{GU em001_00 albedo file name: her recoloured RGBA image}"""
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

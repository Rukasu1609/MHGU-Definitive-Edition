"""build_great_desert_ui.py : the in-quest maps of the Great Desert (4U m06) on the Fortress alias (stage 26 -> folder
m33), after build_great_desert.py (it reads our map_com m33.arc).

  build_great_desert_ui.py [--out DIR] [--preview DIR]
      write DIR/nativeNX/<lang>/arc/stage/mapUI/m33d/aNN_ui_<lang>.arc (area maps 0..2, kind 49) and
      DIR/nativeNX/<lang>/arc/stage/map_com/m33_<lang>.arc (whole map, kind 55) for eng fre ger ita spa, and the
      English ones copied to chT / chS as GU ships its own (mapui4u2gu.zh_copies)
      (default DIR = maps/4u/great_desert/romfs); --preview: the composed pictures as PNG

What 4U shows on this stage (C unless marked):
  - No area maps: the stage loader 0xbc3688 skips the area-map arc (data\\m%02da%02d_map) for stages 6 / 14 / 21
    (0xbc3830), 4U ships no m06aNN_map.arc, and its area-map table 0xeebe0c + 0x18 * 6 is all zero.
  - The map is always in whole-map mode: the area / whole toggle 0xb8975c writes 0 (whole map) to map+0x129 on stages
    6 / 14 / 21; the icons then take the whole-map transform 0xb832ac: u = (x + off + W / 2) / W * 128 px (W 30000,
    offsets aMap06 0xdedc6c: area 0 (12700, 400), areas 1 / 2 (0, 0)).
  - Its whole map is m06_map.arc: layout ui256 with two layers l_map01 / l_map02, each one 128 x 128 picture pane
    (ui256_map01 / ui256_map02, both at the same place) holding m06d_a01_ID / m06d_a02_ID, the ship pictures of
    areas 1 and 2. S: layer 01 shows in area 1, layer 02 in area 2 (the layer switch is not traced). No area
    highlight panes (no l_area; 4U's stage table 0xed16c0 has (0, 0) for stage 6) and no exit labels.
GU (route of tools/mapui4u2gu.py, transforms in module/stage_alias.c): GU's HUD map is the area map, so each area map
  gets the 4U picture of its area with the 4U whole-map transform as its record: GU px = x * k * 128 / 10000 +
  2 * off must equal 2 * (u - 64) = (x + off4U) * 256 / W -> k = 20000 / W, off = off4U * 128 / W (package.toml
  [stage] maprec, checked here). Picture at 2x into HD_m26aNNdn (BC3 256 x 256).
  - area 0 (camp): 4U has no picture of its own; with its whole-map offset (12700, 400) all its area-info points land
    on layer 01's picture (the ship's stern) and none on layer 02's (checked here), so its GU map takes layer 01's
    picture with that offset (S: which layer 4U shows in the camp is not traced).
  - areas 1 / 2: layer 01 / 02 (every area-info point of the area on its picture, checked here).
  - GUI m26aNNdn: GU's exit highlights, the fort / gimmick icon players and the gimmick icons (HD_gmk_m26 blanked)
    off-screen: 4U's ui256 has none of them.
  whole map: GU has one whole-map picture per stage, 4U two layers by area: the picture is area 1's (layer 01, the
  ship stand of the fight's start), k = dims[26] / W = 60000 / 30000 = 2.0 (package.toml wholemap_k). DEVIATION: in
  area 2 GU's whole map still shows area 1's ship. GUI map26dn: highlights area01 / area02 and the fort icon players
  off-screen (4U has none). Picture as BC1 with punch-through alpha (the Fortress' own format, mu.encode_bc1_punch).
"""
import argparse, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
import arcpack, sis, tex, tomllib                    # noqa: E402
import mapui4u2gu as mu                              # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', 'heavens_mount', 'tools'))
import build_heavens_mount_ui as hmu                 # noqa: E402  (generic map helpers)

LANGS = mu.LANGS
STAGE4U, S4, N4 = 6, 'm06', 3
PKGT = paths.package_toml('great_desert')
STAGE, FOLDER = PKGT['gu_stage'], PKGT['folder']     # 26, 33
G, NGU = 'm%02d' % STAGE, 3
UI_WHOLE = 'ui256'                                   # 4U lyt of m06_map.arc
LAYERS = {1: 'm06d_a01_ID', 2: 'm06d_a02_ID'}        # ui256 layer l_map0N -> its picture
PICS = {0: 1, 1: 1, 2: 2}                            # area -> the layer whose picture its area map takes
WHOLE_LAYER = 1                                      # GU's single whole-map picture (DEVIATION, see above)
AMAP06_WMAP = 0x656b8c                               # aMap06's {records, W} literals (build_great_desert.py, C)
WMAP_WGU = 60000                                     # GU dims[26] (0x5058d0, C; = mapui4u2gu.WMAP_WGU)
OFFSCREEN, T_GUI = mu.OFFSCREEN, mu.TYPE_GUI
gu_arc, pane4u = hmu.gu_arc, hmu.pane4u


def wholemap_4u():
    """4U m06 whole-map W and per-area offsets (aMap06's records, 24 B each: +0 s32 x, +4 s32 z)"""
    m = open(mu.MEM4U, 'rb').read()
    u = lambda a: struct.unpack_from('<I', m, a - 0x100000)[0]
    recs, w = u(AMAP06_WMAP), u(AMAP06_WMAP + 4)
    return w, [struct.unpack_from('<2i', m, recs + 24 * a - 0x100000) for a in range(N4)]


def area_table_4u():
    """4U area-map table entry of stage 6 (0xeebe0c + 0x18 * 6): all zero = no area-map records"""
    m = open(mu.MEM4U, 'rb').read()
    return m[mu.MAPTAB4U + 0x18 * STAGE4U - 0x100000:mu.MAPTAB4U + 0x18 * (STAGE4U + 1) - 0x100000]


def arc4u(name):
    return {p: d for p, _, d in arcpack.read(open(os.path.join(mu.SRC4U, name), 'rb').read())[1]}


def mapcom():
    return {(p, t): d for p, t, d in arcpack.read(open(os.path.join(paths.map_romfs('great_desert'), 'nativeNX', 'loc',
                                                                    'arc', 'stage', 'map_com', 'm%02d.arc' % FOLDER),
                                                       'rb').read())[1]}


def sis_points(area, mc):
    """our area info (4U m06's): [(x, z, section)] of points, exits, arrivals"""
    s = sis.parse(mc[('stage\\%sd\\%sa%02dd\\%sa%02dd-info' % (G, G, area, G, area), 0x065375d5)])
    return [struct.unpack_from('<f', r, 4) + struct.unpack_from('<f', r, 12) + (k,)
            for k in range(3) for r in s['sec'][k]]


def maprec_4u():
    """the GU area-map records {k, x, y} that reproduce 4U's whole-map transform per area"""
    w, offs = wholemap_4u()
    return [[20000 / w, int(round(ox * 128 / w)), int(round(oz * 128 / w))] for ox, oz in offs]


def on_art(img, area, mc, w, offs):
    """our SIS points of `area` through 4U's whole-map transform: [(u, v, on the picture's opaque pixels)]"""
    out = []
    for x, z, _ in sis_points(area, mc):
        u = (x + offs[area][0] + w / 2) / w * 128
        v = (z + offs[area][1] + w / 2) / w * 128
        iu, iv = int(u), int(v)
        on = img is not None and 0 <= iu < 128 and 0 <= iv < 128 and \
            bool(img[max(iv - 2, 0):iv + 3, max(iu - 2, 0):iu + 3, 3].any())
        out.append((round(u, 1), round(v, 1), on))
    return out


def gui_offscreen(d, prefixes):
    _, items = mu.gui_items(d)
    e = {k: (OFFSCREEN, -OFFSCREEN) for k in items if k.startswith(prefixes) and 'PosX' in items[k]}
    return (mu.gui_set_pos(d, e) if e else d), sorted(e)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=paths.map_romfs('great_desert'))
    ap.add_argument('--preview')
    a = ap.parse_args()
    assert area_table_4u() == b'\0' * 0x18, '4U has area-map records for stage 6 after all'
    st = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))['stage']
    w, offs = wholemap_4u()
    recs = maprec_4u()
    assert len(st['maprec']) == NGU, st['maprec']
    for area in range(NGU):
        got = st['maprec'][area]
        assert abs(got[0] - recs[area][0]) < 1e-6 and list(got[1:]) == recs[area][1:], \
            ('package.toml maprec differs from 4U whole-map transform', area, got, recs[area])
    assert abs(st['wholemap_k'] - WMAP_WGU / w) < 1e-6, (st['wholemap_k'], WMAP_WGU / w)
    mc = mapcom()
    f = arc4u('%s_map.arc' % S4)
    lyt = f['eng\\lyt\\quest\\%s\\%s' % (S4, UI_WHOLE)]
    layers = {}
    for n, name in LAYERS.items():
        (px, py), (pw, ph, sx, sy), uv = pane4u(lyt, '%s_map%02d' % (UI_WHOLE, n))
        assert (pw * sx, ph * sy) == (128.0, 128.0) and uv == (0.0, 0.0, 1.0, 1.0), (n, pw, ph, sx, sy, uv)
        img = tex.decode(f['lyt\\quest\\%s\\%s' % (S4, name)])
        assert img.shape[:2] == (128, 128) and set(np.unique(img[:, :, 3])) <= {0, 255}, (n, img.shape)
        layers[n] = img
    assert pane4u(lyt, '%s_map01' % UI_WHOLE)[0] == pane4u(lyt, '%s_map02' % UI_WHOLE)[0], 'layers not on one frame'
    for area in range(NGU):
        for n, img in layers.items():
            pts = on_art(img, area, mc, w, offs)
            print('area %d: SIS points on 4U %s %d / %d' % (area, LAYERS[n], sum(p[2] for p in pts), len(pts)))
        pts = on_art(layers[PICS[area]], area, mc, w, offs)
        assert all(p[2] for p in pts), ('SIS point off the picture of its area', area, pts)
    camp_on = [n for n, img in layers.items() if all(p[2] for p in on_art(img, 0, mc, w, offs))]
    assert camp_on == [1], ('the camp points lie on layer(s) %s, not on 01 only' % camp_on)
    # --- area maps
    for area in range(NGU):
        img = layers[PICS[area]].repeat(2, 0).repeat(2, 1)
        print('area %d: record k %.4f off (%d, %d), 4U %s at 2x' % (area, recs[area][0], recs[area][1],
                                                                     recs[area][2], LAYERS[PICS[area]]))
        if a.preview:
            from PIL import Image
            os.makedirs(a.preview, exist_ok=True)
            Image.fromarray(img).save(os.path.join(a.preview, 'm%02da%02d_map.png' % (FOLDER, area)))
        img = hdtex.get(img, 'ui\\map\\m%02da%02d' % (FOLDER, area), 'ui', scale=2)   # HD: 2x the GU texture, as Monkbreh's HD UI minimaps
        tex_img = tex.encode_gu(img, 'bc3', mips=1)
        moved = []
        for lang in LANGS:
            ents = arcpack.read(gu_arc('%s/arc/stage/mapUI/%sd/a%02d_ui_%s.arc' % (lang, G, area, lang)))[1]
            out, hit = [], 0
            for p, t, d in ents:
                base = p.split('\\')[-1]
                if base == 'HD_%sa%02ddn_BM_NOMIP' % (G, area):
                    assert hdtex.active() or len(d) == len(tex_img); d = tex_img; hit += 1
                elif base == 'HD_gmk_%s_BM_NOMIP' % G:
                    d = mu.blank_like(d)
                elif base == '%sa%02ddn' % (G, area) and t == T_GUI:
                    d, moved = gui_offscreen(d, ('Tex_area', 'Tex_k', 'AnimP_', 'Anim_area'))
                out.append((p, t, d))
            assert hit == 1, ('no area picture in GU a%02d_ui_%s' % (area, lang))
            dst = os.path.join(a.out, 'nativeNX', lang, 'arc', 'stage', 'mapUI', 'm%02dd' % FOLDER,
                               'a%02d_ui_%s.arc' % (area, lang))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(arcpack.build(out))
        print('  GUI off-screen:', ' '.join(moved))
    # --- whole map
    img2 = layers[WHOLE_LAYER].repeat(2, 0).repeat(2, 1)
    if a.preview:
        from PIL import Image
        Image.fromarray(img2).save(os.path.join(a.preview, 'm%02d_wholemap.png' % FOLDER))
    tex_img = None
    for lang in LANGS:
        ents = arcpack.read(gu_arc('%s/arc/stage/map_com/%s_%s.arc' % (lang, G, lang)))[1]
        out, hit = [], 0
        for p, t, d in ents:
            base = p.split('\\')[-1]
            if base == 'HD_map_%sdn_BM_NOMIP' % G[1:]:
                tex_img = tex_img or mu.encode_bc1_punch(img2, d)
                assert len(tex_img) == len(d); d = tex_img; hit += 1
            elif base == 'map%sdn' % G[1:] and t == T_GUI:
                d, moved = gui_offscreen(d, ('area0', 'AnimP_')); hit += 1
            out.append((p, t, d))
        assert hit == 2, ('whole-map picture / GUI not found in GU %s_%s' % (G, lang), hit)
        dst = os.path.join(a.out, 'nativeNX', lang, 'arc', 'stage', 'map_com', 'm%02d_%s.arc' % (FOLDER, lang))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(arcpack.build(out))
    print('whole map: 4U %s at 2x, k %.4f, GUI off-screen: %s' % (LAYERS[WHOLE_LAYER], WMAP_WGU / w, ' '.join(moved)))
    print('wrote <lang>/arc/stage/mapUI/m%02dd/aNN_ui_<lang>.arc and map_com/m%02d_<lang>.arc for %s' % (
        FOLDER, FOLDER, ' '.join(LANGS)))
    mu.zh_copies(a.out, FOLDER)                      # chT / chS: GU's are byte copies of its English map arcs


if __name__ == '__main__':
    main()

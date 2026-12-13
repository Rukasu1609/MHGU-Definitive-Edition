"""ui_icons.py : the ported monsters' icon atlas, a third page after GU's HD_cmn_micon00 / 01 (module/icons.c).

  ui_icons.py OUT_DIR     write FILES (the micon, HUD and item icon atlases) into OUT_DIR (module/build.py does)

package_icons(): each monster package's and shared package's icon (its package.toml `icon` picture, else its `icon_4u`
art, else its `main` entry's or first entry's with a ui_icon) as 72 x 72 RGBA, the 4U 36-pixel art at 2x: the
installer's roster icons (tools/release.py icons-<release>.zip, a release asset like the zips; never in git).
map_icons(): each map package's minimap for the same zip, 4U's quest map of its stage.

GU's icon setter 0x56ef50 only knows UI indexes 0..195 (micon00 / 01); index 196 + k is cell k of this atlas, shown by
the module's hook on that setter. The atlas has the size and cell grid of the micon01 the game loaded, because the
sprite keeps micon01's .gui texture entry (its UVs): micon_sd = GU's 512x512 (72-pixel cells), micon_hd = the "HD UI
v4" mod's 1024x1024 (144-pixel cells). Cell k: column k % 7, row k // 7 (0x560918 kind 3, as micon01).

Cells: 0 = 4U's "?" (quest boards of 4U quests whose icon is 0), then every allocations.toml entry with a ui_icon
(196 + k): 4U eng core_common.arc `cmn_micon_BM_MQ_NOMIP`, 36-pixel art at its icon_4u index (indexes 0..97 = the left
block, 7 columns; 98.. = the right block, 7 columns from x 256), nearest-neighbour scaled.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alloc, paths
sys.path.insert(0, paths.GU_PY)
import arcpack, tex
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)

SRC_4U = os.path.join(paths.ROOT, 'dump/4u/romfs/eng/data/core_common.arc')
ATLASES = (('micon_sd.tex', 512, 72), ('micon_hd.tex', 1024, 144))   # module/icons.c s_atlas
CELLS = 49                       # rows 0..6 (7 * 72 = 504 pixels of 512)
# HUD status atlas (icons.c icons_hud_own): the size of GU's quest_eng.arc HD_hud_icon (256) / HD UI v4's (1024),
# transparent except 4U's tar icon in GU's web cell 22 (0x63487c draws kind 6 = 12 x 16 cells x 2, 10 columns), so
# the sprite keeps GU's rect. Art: 4U qst_icon_BM_MQ_NOMIP (128 x 256, 14 x 18 cells, 12 x 16 art from x + 1, 9
# columns), tar = row 7 column 1 (user 2026-11-01); GU's cell 22 is 4U's web icon (row 2 column 4) at exactly 2x.
HUD_ATLASES = (('hudicon_sd.tex', 256, 2), ('hudicon_hd.tex', 1024, 8))
HUD_TAR_4U = (7, 1)
HUD_WEB_CELL = 22
# Item icon atlas (icons.c icons_item_own, wystone.c wyb_icon): the size of GU's resident HD_cmn_icon (256 x 512 units
# at 2x: 512 x 1024) / HD UI v4's (4x: 1024 x 2048), so the sprite keeps its entry's UVs, transparent except 4U's
# Wystone icons (4U items 1237..1240 / 1813..1816 = icons 104..107, Brace / Element / Force / Drive: four shapes,
# grey art tinted by the record colour as GU's). 4U cmn_icon_GSM_NOMIP (256 x 512 units 1:1, 4 bit grey + 4 bit
# alpha per byte) has them at 16 units (row y 144, x 96.., the 0x560918 kind 0 size) and 24 units (4U 0xc117d8:
# x = icon % 10 * 24, y = 208 + icon // 10 * 24, the kind 1 size); our atlas keeps those spots (wystone.c ITEM_SPOT)
ITEM_ATLASES = (('itemicon_sd.tex', 2, 'rgba8'), ('itemicon_hd.tex', 4, 'bc3'))   # 4x: one block per 4U pixel
ITEM_SPOTS = ((16, [(96 + 16 * k, 144) for k in range(4)]), (24, [(96 + 24 * k, 448) for k in range(4)]))
FILES = [n for n, _, _ in ATLASES + HUD_ATLASES + ITEM_ATLASES]


def cells():
    """{cell: 4U icon index}: cell 0 = '?', then the monsters' (ui_icon - ICON_PAGE2), the OUTBREAK icons at the end"""
    out = {0: 0, alloc.ICON_OUTBREAK - alloc.ICON_PAGE2: 88, alloc.ICON_OUTBREAK_APEX - alloc.ICON_PAGE2: 122}
    for m in alloc.monsters():
        if 'ui_icon' not in m: continue
        k = m['ui_icon'] - alloc.ICON_PAGE2
        assert 0 < k < CELLS and k not in out, (m['name'], m['ui_icon'])
        out[k] = m['icon_4u']
    return out


def icon_4u(img, i):
    """4U index i: 0..97 = the left half's 7 x 14 grid from x 0, 98.. = the right half's from x 256 (its gutter columns
    are 291 / 292, 363 / 364, ...; 252 cut the cells 4 pixels left: user 2026-10-27, Tigerstripe off-centre)"""
    x0, c, r = (0, i % 7, i // 7) if i < 98 else (256, (i - 98) % 7, (i - 98) // 7)
    return img[r * 36:r * 36 + 36, x0 + c * 36:x0 + c * 36 + 36]


def build(out_dir):
    _, e = arcpack.read(open(SRC_4U, 'rb').read())
    src = tex.decode([d for p, _, d in e if p.endswith('cmn_micon_BM_MQ_NOMIP')][0])
    want = cells()
    for name, size, cell in ATLASES:
        img = np.zeros((size, size, 4), np.uint8)
        for k, i in want.items():
            x, y = (k % 7) * cell, (k // 7) * cell
            art = icon_4u(src, i)
            img[y:y + cell, x:x + cell] = (hdtex.ui_art(art, 'ui\\micon\\%d' % i, cell // 36) if name == 'micon_hd.tex'
                                           else art.repeat(cell // 36, 0).repeat(cell // 36, 1))
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(tex.encode_gu(img, 'bc3', mips=1))
    qst = tex.decode([d for p, _, d in e if p.endswith('qst_icon_BM_MQ_NOMIP')][0])
    r, c = HUD_TAR_4U
    art = qst[r * 18:r * 18 + 16, c * 14 + 1:c * 14 + 13]
    for name, size, s in HUD_ATLASES:
        img = np.zeros((size, size, 4), np.uint8)
        x, y = (HUD_WEB_CELL % 10) * 12 * s, (HUD_WEB_CELL // 10) * 16 * s
        img[y:y + 16 * s, x:x + 12 * s] = (hdtex.ui_art(art, 'ui\\hud\\tar', s) if name == 'hudicon_hd.tex'
                                           else art.repeat(s, 0).repeat(s, 1))
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(tex.encode_gu(img, 'bc3', mips=1))
    v = tex.decode([d for p, _, d in e if p.endswith('cmn_icon_GSM_NOMIP')][0])[..., 0]   # tex.py reads it as L8
    la = np.stack([(v >> 4) * 17] * 3 + [(v & 15) * 17], -1).astype(np.uint8)
    for name, s, fmt in ITEM_ATLASES:
        img = np.zeros((512 * s, 256 * s, 4), np.uint8)
        for c, spots in ITEM_SPOTS:
            for x, y in spots:
                cell = la[y:y + c, x:x + c]
                img[y * s:(y + c) * s, x * s:(x + c) * s] = (
                    hdtex.ui_art(cell, 'ui\\item\\%d_%d' % (x, y), s) if name == 'itemicon_hd.tex' else cell.repeat(s, 0).repeat(s, 1))
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(tex.encode_gu(img, fmt, mips=1))
    return FILES


def package_icons():
    """{package: 72 x 72 x 4 uint8}: its package.toml `icon` (a picture in the repo, for a monster without 4U art:
    the Crimson Fatalis), else the 4U art at 2x (nearest) of its `icon_4u` index (the Apex and frenzy packages: 4U's
    OUTBREAK icons), else of its `main` entry, else of its first entry with a ui_icon"""
    from PIL import Image
    _, e = arcpack.read(open(SRC_4U, 'rb').read())
    src = tex.decode([d for p, _, d in e if p.endswith('cmn_micon_BM_MQ_NOMIP')][0])
    out = {}
    for p in alloc.packages() + paths.shared():
        pt = paths.package_toml(p)
        if 'icon' in pt:
            img = Image.open(os.path.join(paths.ROOT, pt['icon'])).convert('RGBA')
            out[p] = np.asarray(img.resize((72, 72), Image.LANCZOS))
            continue
        if 'icon_4u' in pt:
            out[p] = np.ascontiguousarray(icon_4u(src, pt['icon_4u']).repeat(2, 0).repeat(2, 1))
            continue
        ms = sorted((m for m in alloc.monsters() if alloc.package(m) == p and 'ui_icon' in m),
                    key=lambda m: m['name'] != pt.get('main'))
        if ms:
            out[p] = np.ascontiguousarray(icon_4u(src, ms[0]['icon_4u']).repeat(2, 0).repeat(2, 1))
    return out


def map_icons():
    """{map package: RGBA}: 4U's quest map of its package.toml stage_4u (eng m<stage>_map.arc m<stage>d_ID, or its
    quest_map texture where 4U has one map per area; a 128-pixel frame; only its quest_map_cut [x0, y0, x1, y1] when
    it has one), cut to a square around the drawing: in a small tile the frame's empty margin would leave the map a
    speck"""
    out = {}
    for mp in paths.maps():
        pt = paths.package_toml(mp)
        st = 'm%02d' % pt['stage_4u']
        _, e = arcpack.read(open(os.path.join(os.path.dirname(SRC_4U), st + '_map.arc'), 'rb').read())
        name = 'lyt\\quest\\%s\\%s' % (st, pt.get('quest_map', st + 'd_ID'))
        img = np.asarray(tex.decode([d for p, _, d in e if p in (name, 'eng\\' + name)][0]))   # Everwood's: eng\\
        if 'quest_map_cut' in pt:
            x0, y0, x1, y1 = pt['quest_map_cut']
            img = img[y0:y1, x0:x1]
        ys, xs = np.nonzero(img[..., 3])
        cx, cy = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
        half = max(np.ptp(xs), np.ptp(ys)) // 2 + 3
        pad = np.pad(img, ((half, half), (half, half), (0, 0)))   # a square that runs past the frame stays square
        out[mp] = np.ascontiguousarray(pad[cy:cy + 2 * half, cx:cx + 2 * half])
    return out


if __name__ == '__main__':
    print('wrote', build(sys.argv[1]))

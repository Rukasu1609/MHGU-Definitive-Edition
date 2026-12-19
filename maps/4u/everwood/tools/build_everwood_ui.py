"""build_everwood_ui.py : the in-quest maps of an Everwood chain package (4U m13 on the Ruined Pinnacle alias, stage 24
-> folder m35 / m36 / m37), after build_everwood.py (it reads our map_com m<folder>.arc).

  build_everwood_ui.py [--map NAME] [--out DIR] [--preview DIR]
      write DIR/nativeNX/<lang>/arc/stage/mapUI/m<folder>d/aNN_ui_<lang>.arc (area maps of the chain's areas 0..4,
      kind 49) and DIR/nativeNX/<lang>/arc/stage/map_com/m<folder>_<lang>.arc (whole map, kind 55) for eng fre ger ita
      spa, and the English ones copied to chT / chS as GU ships its own (mapui4u2gu.zh_copies)
      (default NAME = everwood, DIR = maps/NAME/romfs); --preview: the composed pictures as PNG (game data: never ship)

4U draws no fixed Everwood map (maps/4u/everwood/notes/plan.md "In-quest maps"; all C unless marked):
  area maps: each piece's map is up to 4 "side" pictures (lyt\\quest\\m13\\aPP_1..4_ID, panes of eng lyt ui293aPP) plus
    one arrow at the gate in (pointing in) and one at the gate out (pointing out). Which panes: 4U's per-piece pointer
    tables read from mem.bin, never the lyt names (pieces 11 / 12 have permuted lists): 0xeec15c sides 0..3,
    0xeec190 arrows (gate - 1), 0xeec1f8 extras by side (piece 6's tsuta), 0xeec22c breakable marks (count 8, 7 for
    piece 11, 1 for piece 12: 0x5a64e8, asserted on the asm), 0xeec260 8 s16 arrow angles per piece.
    Shown sides (0x6a005c): area 0 -> side 1 only; else side[in - 1] | side[out - 1] | side 1 (SIDE = 0xfbf00a; the out
    side also on the last area). Gate in 0x6a0154 (camp -> none), gate out 0x6a00c0 (camp -> 1, last area -> none).
    Arrows (0x5a6d74): arrow i only for i == in - 1 or out - 1, rotation angle[i] (+ 180 for the gate in), clockwise
    from up in the y-down frame (the glyph points up; checked here: every out arrow points out of its piece, S for
    the pivot: centre, G). Breakable marks (0x5a6e48..): shown while 0x6bc724 says 0, which it always does on a
    <= 6-area chain (S: 4U passes the area where its table keys pieces), piece 11's first mark only with side 2.
    No area digits, no exit labels (suuji_1 / _2 set up hidden and never shown, C for the four stage-13 map
    functions), no supply box (the camp picture has the tent only, picture data).
    Placement: a pane's top-left in the 128-px frame = (200 - pos.x, 120 - pos.y) (flags 0x70110), the centre for
    flags 0x71110; asserted here: every side picture sits at its own UV corner (so parts compose by pasting).
    Map record per piece (0xeebe0c + 0x18 * 13, +0xc): package.toml [stage] maprec holds the chain's (asserted),
    the module swaps GU's per-area record (stage_alias.c stage_maprec), picture at 2x into HD_m24aNNdn (BC3 256 x 256).
    GUI m24aNNdn: GU's exit highlights and animated players off-screen (GU's camp bed / box icons and exit labels are
    baked into GU's picture, which is replaced). GU areas 5..9: no arc (GU's, unreachable).
  whole map: 4U's START -> GOAL diagram (m13_map.arc m13d_ID, lyt ui300, draw 0x5a5a1c): fixed node slots (centre =
    (200, 120) - group pos of map_0N), node 1 START, the chain's last node GOAL (0x5a5b94), the rest circles; path bar
    michi_0N from node N toward node N - 1 (lyt rotation = that direction, asserted within 4 deg; pivot at node N: S).
    2x into HD_map_24dn (BC3). GUI map24dn: GU area01..04 = 4U ui300_area02..05 (pos = minus the pane pos, size 44 *
    0.8 * 2), area05..09 off-screen; 4U's area01 (START) has no GU instance (GU has no area00): DEVIATION.
    Icons: 4U pins them to the node's icon point (0xeec0f0, 0x5a7ca0) instead of the world position; package.toml
    [stage] wholemap_nodes holds these points (asserted here) and the core places the whole-map icons there
    (stage_alias.c stage_wholeicon). DEVIATION: 4U reveals nodes as they are visited (session +0x2f88, S); the GU
    picture shows the chain's nodes from the start.
"""
import argparse, math, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
import arcpack, sis, tex, tomllib                    # noqa: E402
import mapui4u2gu as mu                              # noqa: E402
import build_everwood as bew                         # noqa: E402  (parses --map from argv: the chain)
sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', 'heavens_mount', 'tools'))
import build_heavens_mount_ui as hmu                 # noqa: E402  (gu_arc)

MAP, FOLDER, NA = bew.MAP, bew.FOLDER, bew.NA
STAGE4U, G = 13, 'm24'
LANGS, OFFSCREEN, T_GUI = mu.LANGS, mu.OFFSCREEN, mu.TYPE_GUI
T_LYT = 0x15302ef4
MEM = open(mu.MEM4U, 'rb').read()
TAB_SIDES, TAB_ARROWS, TAB_EXTRAS, TAB_MARKS, TAB_ANGLES = 0xeec15c, 0xeec190, 0xeec1f8, 0xeec22c, 0xeec260
TAB_ICONS = 0xeec0f0                                 # whole-map icon point per area, s16 x, y (0x5a7ca0)
SIDE_TAB = 0xfbf00a                                  # gate -> side, 8 bytes (0x6a005c)
GOAL_V = 0.46875                                     # 0x5a5b94: the maru of index count - 1 takes UV v 0.46875 (GOAL)
# 4U px. 4U's exits lie past the drawn pictures (corridor ends): measured over all pieces 0.5 .. 16 px from their own
# side, piece 11 up to 23.5 (its record 1.2 / -7 / 0 is wider than its pictures: the lyt's arrows fit about 0.86 /
# 3 / 8, S that 4U shows the same, it reads the same record); the arrow panes' anchors (lyt position) 1 .. 13 px from
# their exit, the camp's 15, piece 11 up to 27. So: an exit belongs to the side picture nearest to it, which must be
# shown, within EXIT_NEAR; an arrow's anchor within ARROW_NEAR of its exit and nearer to it than to the area's other
# exit
EXIT_NEAR, ARROW_NEAR = 24, 28
PROBLEMS = []                                        # failed placement checks (asserted empty after all areas)


def u32(a): return struct.unpack_from('<I', MEM, a - 0x100000)[0]


def cstr(a):
    o = a - 0x100000
    return MEM[o:MEM.index(b'\0', o)].decode('latin1')


def arc4u(name):
    return {p: d for p, _, d in arcpack.read(open(os.path.join(mu.SRC4U, name), 'rb').read())[1]}


# ---------------------------------------------------------------- 4U lyt

def lyt_panes(lyt):
    """{name: pane} of every pane / group record (+4 name offset, +8 record size, +0xc pos x, y); picture panes (0x6c)
    also w / h, scale, UV, rotation (+0x48, 65536 = 360), flags (+0x54), texture index (+0x58), file offset (draw
    order); and the lyt's texture paths in header order"""
    out = {}
    for m in re.finditer(rb'([A-Za-z]\w+)\0', lyt):
        no = m.start()
        for o in range(0, no, 4):
            if struct.unpack_from('<I', lyt, o + 4)[0] != no: continue
            sz = struct.unpack_from('<I', lyt, o + 8)[0]
            if sz < 0x40 or o + sz > len(lyt): continue
            p = {'off': o, 'size': sz, 'pos': struct.unpack_from('<2f', lyt, o + 0xc)}
            if sz == 0x6c:
                p.update(wh=struct.unpack_from('<2f', lyt, o + 0x18), scale=struct.unpack_from('<2f', lyt, o + 0x20),
                         uv=struct.unpack_from('<4f', lyt, o + 0x28),
                         rot=struct.unpack_from('<f', lyt, o + 0x48)[0] * 360 / 65536,
                         flags=struct.unpack_from('<I', lyt, o + 0x54)[0], tex=struct.unpack_from('<I', lyt, o + 0x58)[0])
            out[m.group(1).decode()] = p
            break
    texs = [s.decode() for s in re.findall(rb'((?:eng\\)?lyt\\[\w\\]+)\0', lyt)]
    return out, texs


def top_left(p):
    """the pane's top-left in the 128-px frame (flags 0x70110: corner; 0x71110: centre origin)"""
    x, y = 200 - p['pos'][0], 120 - p['pos'][1]
    if p['flags'] == 0x71110:
        return x - p['wh'][0] * p['scale'][0] / 2, y - p['wh'][1] * p['scale'][1] / 2
    assert p['flags'] == 0x70110, p['flags']
    return x, y


# ---------------------------------------------------------------- 4U code tables

def name_list(tab, piece, n):
    p = u32(tab + 4 * piece)
    if not p: return [None] * n
    out = []
    for i in range(n):
        f, nm = struct.unpack_from('<II', MEM, p + 8 * i - 0x100000)
        out.append(cstr(nm) if f == 1 and nm else None)
    return out


def mark_count(piece):
    """0x5a64e8: 7 breakable marks for piece 11, 1 for piece 12, else 8 (asserted on the asm)"""
    import dis4u
    txt = ' '.join(re.sub(r'\s+', ' ', l.split(':', 1)[1].split('@')[0]).strip() for l in dis4u.lines(0x5a64e8, 6))
    assert txt == ('cmp r9, #11 mov r8, #8 moveq r8, #7 beq 0x5a6508 cmp r9, #12 moveq r8, #1'), txt
    return {11: 7, 12: 1}.get(piece, 8)


def code_lists(piece):
    """4U's per-piece pane lists (mem.bin), each name asserted to belong to this piece"""
    sides = name_list(TAB_SIDES, piece, 4)
    arrows = name_list(TAB_ARROWS, piece, 8)
    extras = name_list(TAB_EXTRAS, piece, 4)
    marks = name_list(TAB_MARKS, piece, mark_count(piece)) if u32(TAB_MARKS + 4 * piece) else []
    q = u32(TAB_ANGLES + 4 * piece)
    angles = struct.unpack_from('<8h', MEM, q - 0x100000) if q else (0,) * 8
    pre = 'ui293a%02d_' % piece
    for nm in sides + arrows + extras + marks:
        assert nm is None or nm.startswith(pre), (piece, nm)
    return {'sides': sides, 'arrows': arrows, 'extras': extras, 'marks': marks, 'angles': angles}


SIDE = tuple(MEM[SIDE_TAB - 0x100000:SIDE_TAB - 0x100000 + 8])
assert SIDE == bew.SIDE, (SIDE, bew.SIDE)


def gates(k, entry):
    """(gate in, gate out) as 0x6a0154 / 0x6a00c0; None = no arrow"""
    kind, piece, gin, gout = entry
    if k == 0: return None, 1
    return gin, (None if kind == 2 else gout)


def side_mask(k, entry):
    """0x6a005c: area 0 -> side 1; else side[in - 1] | side[out - 1] | side 1 (the out side also on kind 2)"""
    kind, piece, gin, gout = entry
    if k == 0: return 2
    return (1 << SIDE[gin - 1]) | (1 << SIDE[gout - 1]) | 2


# ---------------------------------------------------------------- composition (4U px, 128 x 128)

def paste(img, src, x0, y0, clip=False):
    """alpha-over src at integer (x0, y0); clip: the part may leave the frame (cut, as the 128 window does)"""
    if clip:
        H, W = img.shape[:2]
        sx, sy = max(0, -x0), max(0, -y0)
        src = src[sy:max(sy, min(src.shape[0], H - y0)), sx:max(sx, min(src.shape[1], W - x0))]
        x0, y0 = x0 + sx, y0 + sy
    h, w = src.shape[:2]
    reg = img[y0:y0 + h, x0:x0 + w]
    assert reg.shape[:2] == (h, w), ('part leaves the frame', x0, y0, w, h)
    a = src[:, :, 3:4].astype(np.float32) / 255
    rgb = src[:, :, :3] * a + reg[:, :, :3] * (1 - a)
    reg[:, :, 3] = np.maximum(reg[:, :, 3], src[:, :, 3])
    reg[:, :, :3] = rgb.astype(np.uint8)


def paste_rot(img, src, pivot_dst, pivot_src, deg):
    """alpha-over src rotated clockwise (y-down frame) by deg about pivot_src, which lands on pivot_dst (nearest)"""
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    H, W = img.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W]
    dx, dy = xs + 0.5 - pivot_dst[0], ys + 0.5 - pivot_dst[1]
    sx = c * dx + s * dy + pivot_src[0]                # inverse rotation
    sy = -s * dx + c * dy + pivot_src[1]
    ix, iy = np.floor(sx).astype(int), np.floor(sy).astype(int)
    ok = (ix >= 0) & (iy >= 0) & (ix < src.shape[1]) & (iy < src.shape[0])
    s4 = np.zeros((H, W, 4), np.uint8)
    s4[ok] = src[iy[ok], ix[ok]]
    paste(img, s4, 0, 0)


def rect(texture, uv, wh):
    """the pane's texel rect (UV in units of the 128 texture)"""
    x, y = int(round(uv[0] * texture.shape[1])), int(round(uv[1] * texture.shape[0]))
    w, h = int(round(uv[2] * texture.shape[1])), int(round(uv[3] * texture.shape[0]))
    assert (w, h) == (int(wh[0]), int(wh[1])), (uv, wh, w, h)
    return texture[y:y + h, x:x + w], x, y


def piece_data(piece):
    f = arc4u('m13a%02d_map.arc' % piece)
    lyt = f['eng\\lyt\\quest\\m13\\ui293a%02d' % piece]
    panes, texs = lyt_panes(lyt)
    want = ['eng\\lyt\\common\\texture\\cmn_icon_GSM_NOMIP'] + \
        ['lyt\\quest\\m13\\a%02d_%d_ID' % (piece, i) for i in range(1, 5) if 'lyt\\quest\\m13\\a%02d_%d_ID' % (piece, i) in f] + \
        ['lyt\\common\\texture\\cmn_win00_ID']
    assert texs == want, (piece, texs, want)
    tx = {i: tex.decode(f[p]) for i, p in enumerate(texs) if p in f}
    return panes, tx


def rec4u():
    p = u32(mu.MAPTAB4U + 0x18 * STAGE4U + 0xc)
    return {a: struct.unpack_from('<fhh', MEM, p + 8 * a - 0x100000) for a in range(13)}


def exits_of(k, mc):
    """our area info's exits of area k: [(x, z, target area)]"""
    s = sis.parse(mc[('stage\\%sd\\%sa%02dd\\%sa%02dd-info' % (G, G, k, G, k), sis_type())])
    return [(struct.unpack_from('<f', r, 4)[0], struct.unpack_from('<f', r, 12)[0], r[17]) for r in s['sec'][1]]


def sis_type(): return bew.T_SIS


def compose_area(k, entry, rec, mc, log):
    kind, piece, gin, gout = entry
    assert kind in (0, 2) and piece not in (9, 10), ('kind 1 / piece 9 / 10 chain not traced here', entry)
    panes, tx = piece_data(piece)
    cl = code_lists(piece)
    mask = side_mask(k, entry)
    gi, go = gates(k, entry)
    img = np.zeros((128, 128, 4), np.uint8)
    shown = []
    for s, nm in sorted(((s, nm) for s, nm in enumerate(cl['sides']) if nm and mask >> s & 1),
                        key=lambda e: panes[e[1]]['off']):          # lyt order
        p = panes[nm]
        part, ux, uy = rect(tx[p['tex']], p['uv'], p['wh'])
        x0, y0 = top_left(p)
        assert (x0, y0) == (ux, uy) and p['rot'] == 0 and p['scale'] == (1.0, 1.0), \
            ('side picture not at its UV corner', piece, nm, (x0, y0), (ux, uy))
        paste(img, part, int(x0), int(y0)); shown.append((s, nm.split('_', 1)[1]))
    assert any(s == 1 for s, _ in shown), (piece, 'side 1 missing')
    for s, nm in enumerate(cl['extras']):
        if nm and mask >> s & 1:
            p = panes[nm]
            part, _, _ = rect(tx[p['tex']], p['uv'], p['wh'])
            x0, y0 = top_left(p)
            paste(img, part, int(round(x0)), int(round(y0)))
    sides_only = img.copy()
    marks = 0
    for i, nm in enumerate(cl['marks']):
        if not nm or piece == 11 and i == 0 and not mask & 4: continue
        p = panes[nm]
        part, _, _ = rect(tx[p['tex']], p['uv'], p['wh'])
        x0, y0 = top_left(p)
        paste(img, part, int(round(x0)), int(round(y0))); marks += 1
    # exits of OUR converted area info through the piece's 4U record
    kk = rec[0] * 128 / 20000
    ex = [(rec[1] + 64 + x * kk, rec[2] + 64 + z * kk, to) for x, z, to in exits_of(k, mc)]
    each = {}                                        # every side picture of the piece alone: its opaque pixels
    for s, nm in enumerate(cl['sides']):
        if not nm: continue
        p = panes[nm]
        part, ux, uy = rect(tx[p['tex']], p['uv'], p['wh'])
        one = np.zeros((128, 128, 4), np.uint8)
        paste(one, part, ux, uy)
        each[s] = np.nonzero(one[:, :, 3] > 0)
    gap = []
    for u, v, to in ex:
        ds = {s: float(np.hypot(xx + 0.5 - u, yy + 0.5 - v).min()) for s, (yy, xx) in each.items()}
        s = min(ds, key=ds.get)                      # the side the exit belongs to: it must be shown
        gap.append(round(ds[s], 1))
        if not mask >> s & 1 or ds[s] > EXIT_NEAR:
            PROBLEMS.append(('exit not at a shown side', MAP, k, piece, (round(u, 1), round(v, 1)), to, s,
                             round(ds[s], 1)))
    ys, xs = np.nonzero(sides_only[:, :, 3] > 0)
    cx, cy = xs.mean(), ys.mean()
    arrows = []
    for g, inward, to in ((gi, True, k - 1), (go, False, k + 1)):
        if g is None: continue
        nm = cl['arrows'][g - 1]
        assert nm, (piece, 'no arrow pane for gate', g)
        p = panes[nm]
        glyph, _, _ = rect(tx[p['tex']], p['uv'], p['wh'])
        x0, y0 = top_left(p)
        w, h = p['wh']
        ctr = (x0 + w / 2, y0 + h / 2)                # centre pivot (G)
        ang = cl['angles'][g - 1] + (180 if inward else 0)
        paste_rot(img, glyph, ctr, (w / 2, h / 2), ang)
        tip = (math.sin(math.radians(ang)), -math.cos(math.radians(ang)))   # the glyph points up at 0
        # the pane's anchor (its lyt position, the unrotated top-left: C) sits at its gate's exit, whatever the pivot
        near = [(math.hypot(u - x0, v - y0), u, v) for u, v, t in ex if t == to]
        other = [round(math.hypot(u - x0, v - y0), 1) for u, v, t in ex if t != to]
        assert near, (MAP, k, 'no exit for the arrow of gate', g, to)
        dist, u, v = min(near)
        if dist > ARROW_NEAR or other and min(other) <= dist:    # near its own exit, nearer than the other link's
            PROBLEMS.append(('arrow not at its exit', MAP, k, piece, g, round(dist, 1), other))
        out_dir = (u - cx, v - cy)
        dot = tip[0] * out_dir[0] + tip[1] * out_dir[1]
        assert (dot < 0) == inward, ('arrow points the wrong way', MAP, k, piece, g, inward, round(dot, 1))
        arrows.append('%s %s %d deg (anchor %.1f px from its exit)' % ('in' if inward else 'out', nm.split('_', 1)[1],
                                                                        ang % 360, dist))
    log.append('area %d piece %d: sides %s, arrows %s, marks %d, exits to %s at %s px from a shown side'
               % (k, piece, [n for _, n in shown], arrows or 'none', marks, [t for _, _, t in ex], gap))
    return img


# ---------------------------------------------------------------- whole map

def wholemap(n):
    f = arc4u('m13_map.arc')
    lyt = f['eng\\lyt\\quest\\m13\\ui300']
    panes, texs = lyt_panes(lyt)
    assert texs == ['eng\\lyt\\quest\\m13\\m13d_ID', 'lyt\\common\\texture\\cmn_win00_ID'], texs
    atlas = tex.decode(f['eng\\lyt\\quest\\m13\\m13d_ID'])
    node = {i: (200 - panes['ui300_map_%02d' % i]['pos'][0], 120 - panes['ui300_map_%02d' % i]['pos'][1])
            for i in range(1, 8)}
    circle = panes['ui300_maru_02']['uv'][1]
    assert panes['ui300_maru_07']['uv'][1] == GOAL_V and circle not in (0.0, GOAL_V), circle
    img = np.zeros((128, 128, 4), np.uint8)
    for i in range(7, 0, -1):                        # lyt order: map_07 .. map_01
        if i > n: continue
        if i > 1:
            p = panes['ui300_michi_%02d' % i]
            bar, _, _ = rect(atlas, p['uv'], p['wh'])
            dx, dy = node[i - 1][0] - node[i][0], node[i - 1][1] - node[i][1]
            want = math.degrees(math.atan2(dx, -dy)) % 360
            assert abs((p['rot'] - want + 180) % 360 - 180) < 4, ('path bar rotation', i, p['rot'], want)
            w, h = p['wh']
            paste_rot(img, bar, node[i], (w / 2, h), p['rot'])   # pivot at node i (S), the bar toward node i - 1
        p = panes['ui300_maru_%02d' % i]
        uv = list(p['uv'])
        if i == n: uv[1] = GOAL_V                    # 0x5a5b94: the chain's last node shows GOAL
        elif i == 1: assert uv[1] == 0.0, uv         # START (maru_01's own UV)
        else: uv[1] = circle                         # a circle (maru_02's own UV; maru_07's default is GOAL)
        mark, _, _ = rect(atlas, uv, p['wh'])
        w, h = p['wh']
        paste(img, mark, int(round(node[i][0] - w / 2)), int(round(node[i][1] - h / 2)), clip=True)   # node 2: x -1
    hl = {}
    for i in range(1, 8):
        p = panes['ui300_area%02d' % i]
        hl[i] = ((-p['pos'][0], -p['pos'][1]), (p['wh'][0] * p['scale'][0], p['wh'][1] * p['scale'][1]))
    return img, node, hl


def icon_points(n):
    """4U's whole-map icon point per area (0x5a7d2c: table 0xeec0f0 + 8 * area, s16 x, y read), the chain's n areas"""
    assert u32(0x5a7d50) == TAB_ICONS, hex(u32(0x5a7d50))
    return [list(struct.unpack_from('<2h', MEM, TAB_ICONS + 8 * a - 0x100000)) for a in range(n)]


# ---------------------------------------------------------------- GU arcs

def write_area_maps(out, imgs, preview):
    for k, pic in imgs.items():
        img = pic.repeat(2, 0).repeat(2, 1)
        if preview:
            from PIL import Image
            Image.fromarray(img).save(os.path.join(preview, 'm%02da%02d_map.png' % (FOLDER, k)))
        img = hdtex.get(img, 'ui\\map\\m%02da%02d' % (FOLDER, k), 'ui', scale=2)   # HD: 2x the GU texture, as Monkbreh's HD UI minimaps
        tex_img = tex.encode_gu(img, 'bc3', mips=1)
        for lang in LANGS:
            ents = arcpack.read(hmu.gu_arc('%s/arc/stage/mapUI/%sd/a%02d_ui_%s.arc' % (lang, G, k, lang)))[1]
            res, hit = [], 0
            for p, t, d in ents:
                base = p.split('\\')[-1]
                if base == 'HD_%sa%02ddn_BM_NOMIP' % (G, k):
                    assert hdtex.active() or len(d) == len(tex_img); d = tex_img; hit += 1
                elif base == '%sa%02ddn' % (G, k) and t == T_GUI:
                    _, items = mu.gui_items(d)
                    e = {i: (OFFSCREEN, -OFFSCREEN) for i in items
                         if i.startswith(('Tex_area', 'AnimP_', 'Anim_area')) and 'PosX' in items[i]}
                    if e: d = mu.gui_set_pos(d, e)
                    hit += 1
                res.append((p, t, d))
            assert hit == 2, ('GU a%02d_ui_%s: picture / GUI not found' % (k, lang), hit)
            dst = os.path.join(out, 'nativeNX', lang, 'arc', 'stage', 'mapUI', 'm%02dd' % FOLDER,
                               'a%02d_ui_%s.arc' % (k, lang))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(arcpack.build(res))


def write_wholemap(out, img, hl, preview):
    img2 = img.repeat(2, 0).repeat(2, 1)
    if preview:
        from PIL import Image
        Image.fromarray(img2).save(os.path.join(preview, 'm%02d_wholemap.png' % FOLDER))
    pos, size = {}, {}
    for K in range(1, 10):                           # GU areaK = 4U node K + 1 (area0(K+1)); past the chain off-screen
        if K < NA:
            (x, y), (w, h) = hl[K + 1]
            pos['area%02d' % K] = {'PosX': 2 * (x - 64), 'PosY': 2 * (y - 64)}
            size['area%02d' % K] = {'Size': (2 * w, 2 * h, 0.0, 0.0)}
        else:
            pos['area%02d' % K] = {'PosX': OFFSCREEN, 'PosY': -OFFSCREEN}
    tex_img = tex.encode_gu(img2, 'bc3', mips=1)
    for lang in LANGS:
        ents = arcpack.read(hmu.gu_arc('%s/arc/stage/map_com/%s_%s.arc' % (lang, G, lang)))[1]
        res, hit = [], 0
        for p, t, d in ents:
            base = p.split('\\')[-1]
            if base == 'HD_map_%sdn_BM_NOMIP' % G[1:]:
                assert len(tex_img) == len(d); d = tex_img; hit += 1
            elif base == 'map%sdn' % G[1:] and t == T_GUI:
                _, items = mu.gui_items(d)
                assert all(k in items for k in pos), ('GU map24dn instances', sorted(items))
                d = mu.gui_set_vec(mu.gui_set_floats(d, pos), size); hit += 1
            res.append((p, t, d))
        assert hit == 2, ('GU m24_%s: whole-map picture / GUI not found' % lang, hit)
        dst = os.path.join(out, 'nativeNX', lang, 'arc', 'stage', 'map_com', 'm%02d_%s.arc' % (FOLDER, lang))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(arcpack.build(res))
    return {k: (round(v['PosX']), round(v['PosY'])) for k, v in pos.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--map', default='everwood')
    ap.add_argument('--out', default=paths.map_romfs(MAP))
    ap.add_argument('--preview')
    a = ap.parse_args()
    assert a.map == MAP, (a.map, MAP)
    if a.preview: os.makedirs(a.preview, exist_ok=True)
    bew.check_chains()
    st = tomllib.load(open(os.path.join(paths.map_dir(MAP), 'package.toml'), 'rb'))['stage']
    r4 = rec4u()
    chain = dict(bew.chain_areas())
    want = [[round(r4[chain[k][1]][0], 4), r4[chain[k][1]][1], r4[chain[k][1]][2]] for k in range(NA)]
    assert [list(r) for r in st['maprec']] == want, ('package.toml maprec differs from 4U\'s piece records', want)
    assert st.get('wholemap_k') == 1.0, st.get('wholemap_k')
    nodes = icon_points(NA)
    assert [list(r) for r in st.get('wholemap_nodes', [])] == nodes, ('package.toml wholemap_nodes', nodes)
    for k in (49, 55): assert k in st['kinds'], st['kinds']
    mc = {(p, t): d for p, t, d in arcpack.read(open(os.path.join(paths.map_romfs(MAP), 'nativeNX', 'loc', 'arc',
                                                                    'stage', 'map_com', 'm%02d.arc' % FOLDER),
                                                       'rb').read())[1]}
    log, imgs = [], {}
    for k in range(NA):
        imgs[k] = compose_area(k, chain[k], r4[chain[k][1]], mc, log)
    for line in log: print(line)
    if a.preview:                                    # 4x on a dark ground, our exits as red rings
        from PIL import Image, ImageDraw
        for k, pic in imgs.items():
            rec = r4[chain[k][1]]
            kk = rec[0] * 128 / 20000
            im = Image.new('RGBA', (512, 512), (40, 40, 90, 255))
            im.alpha_composite(Image.fromarray(pic).resize((512, 512), Image.NEAREST))
            dr = ImageDraw.Draw(im)
            for x, z, to in exits_of(k, mc):
                u, v = 4 * (rec[1] + 64 + x * kk), 4 * (rec[2] + 64 + z * kk)
                dr.ellipse((u - 6, v - 6, u + 6, v + 6), outline='red', width=2)
            im.save(os.path.join(a.preview, 'check_a%02d.png' % k))
    assert not PROBLEMS, PROBLEMS
    write_area_maps(a.out, imgs, a.preview)
    img, node, hl = wholemap(NA)
    print('whole map: %d nodes %s, GOAL on node %d, icon points %s' % (NA, [node[i] for i in range(1, NA + 1)], NA,
                                                                       nodes))
    print('whole map highlights', write_wholemap(a.out, img, hl, a.preview))
    print('wrote <lang>/arc/stage/mapUI/m%02dd/a00..a%02d_ui_<lang>.arc and map_com/m%02d_<lang>.arc for %s' % (
        FOLDER, NA - 1, FOLDER, ' '.join(LANGS)))
    mu.zh_copies(a.out, FOLDER)


if __name__ == '__main__':
    main()

"""build_em032_02_arc.py : build nativeNX/arc/enemy/em032_02.arc (Molten Tigrex = GU Tigrex variant 2, ID 0x220) + its
data file section FILE. Brute Tigrex's build_em032_01_arc.py is the template (recolour route, GU's variant-arc layout);
new here: his own 4U glow layer, his own AI table, his own effects / sounds and his shell family. C = read in code /
data, S = strong, G = guess.

  build_em032_02_arc.py      build, verify, then write (paths in monsters/4u/molten_tigrex/):
      romfs/nativeNX/arc/enemy/em032_02.arc
      tools/em032_02_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

GU's class uEm032_00 runs him as variant 2 (C: GU's AI table keeps 4U's em-80 cases as variant-2 cases; GU's e23764
still computes his 4U look bits for variant 2). His own files:
  mod\\em032_02 (+ _tail) MOD + MRL        GU em032_00's (4U em080's body = em011's, C) with his 16 4U glow meshes
                                           (material XfBA_AW_0__m01_angry, 4U em080_02_BM, BSAddAlpha) in new GU groups:
                                           4U 16..24 -> the same numbers, 4U 4 -> 25, 4U 101 -> 26, 4U 0 -> 27 (GU uses
                                           0..10, 15, 100, 101, C), uv2 kept (GU 2-UV format); the material on
                                           mrl_build's 'vein' preset (GU's rage vein: strip x mask) with 4U's
                                           CBMaterialStd constants and his 4U material animations Normal / Angry /
                                           Gekkou (mrl_anim.gu_entries; module/em032_02.c plays them by anger state as
                                           4U 0x7158e4, C), Normal autoplayed at load (S)
  mod\\em032_02_BM                         his 4U colours on GU em032_00's albedo detail (recolour_em032_02.py)
  mod\\em032_02_02_BM                      4U em080_02_BM (his glow texture, 256 x 256, converted)
  mod\\em032_02_BM+A, _NM_MIRROR, _blood_BM  GU em032_00's under his paths
  mod\\em032_02 XFS                        GU em032_00's parts states unchanged: none lists his glow groups, since
                                           GU applies the base state (2) every frame after slot 132 for every variant
                                           (0x6f5a4, C) and module/em032_02.c sets every group from his 4U visibility
                                           rows there (C per row); a state listing them would hide them again
  cmd_tbl\\em032_02_cmdtbl                 his own AI table (tools/ai_em032_02.py)
  dt_tune / dt_base (em032_02)            GU em032_00's with 4U em080's values where 4U em011 and em080 differ (Brute's
                                           dt_merge, Tigerstripe's rule); dt_tune + his 4U Gekkou block (gekkou_block)
  effects / sounds                        tools/effects_em032_02.py (PEL u, PSL banks 0 / 2, his EFLs; his 3 waves +
                                           requests 207..210)
  hagi\\hagi_s0..s4_em032_02               carves (tools/hagi_em032_02.py)
  shell01 (extra file ID)                 his uShell041 family (tools/shells_em032_02.py, module/em032_02_shell.c) + his
                                           7/58 burst's hit (uShell003 137, HDS entry 1)
  shell00 (extra file ID, 0.1.4)          his rock family: GU em032_00_shell00 + kind 18 = his 4U 7/58 rock
                                           (shells_em032_02.rock_family; swapped in by module/shellswap.c)
  sound\\pts\\em\\em032_02u (extra, field 15)  GU's tied SE list + his rock effects' rows (effects_em032_02.rock_pts)
  dt_base\\em032_02_dtbparts (extra, field 34)  GU em032_00's with his 4U head break count (head_break)
  shared, GU em032_00 (original paths + file IDs): motion banks, camera, PEL c, PSL banks 1 / 3, GU's shells, attack /
      hit / body / cambody data, area data (his three quests play on Tower Summit, one arena area: no area
      move, no sleep / eat spot in 4U stage 7, C, study).
Inputs besides the arcs: dump/converted/em080/dt_*/ (build.py step dt).
"""
import json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, frenzy_arc, mod as modlib, mod4u2gu, mrl, mrl_anim, portdata, snd4u2gu, tex
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'brute_tigrex', 'tools'))
import build_em032_01_arc as BRUTE                  # dt_merge, phash, manifest helpers (its code, unchanged)
sys.path.insert(0, HERE)

NAME = 'molten_tigrex'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']
EM_4U = 80
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em080.arc')
SRC_4U_TIGREX = os.path.join(ROOT, 'dump/4u/romfs/data/em011.arc')
GU_ARC = '/nativeNX/arc/enemy/em032_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em032_02.arc')
OUT_JSON = os.path.join(HERE, 'em032_02_manifest.json')
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, LMT=0x76820D81, XFS=0x7CD0E77E)
BS = chr(92)
P4 = 'enemy\\em080\\'
P0 = 'enemy\\em032\\em032_00\\'
P = 'enemy\\em032\\em032_02\\'
OWN_ORDER = [0, 1, 3, 37, 33, 32, 17, 18, 20, 13, 46, 47, 48, 49, 50]
EXTRA_ORDER = ['shell01', 'shell00', 'pts_u',      # 0.1.4: his rock family and tied SE list after shell01 (IDs stay)
               'dtbparts']                         # 2026-12-22: his break records, last for the same reason
DTBPARTS_FIELD = 34
MODEL_FIELDS = {0: 'em032_00', 1: 'em032_00_tail'}
AI_FIELD = 37
DT_DIR = os.path.join(ROOT, 'dump/converted/em080')
OWN_TEX = ('em032_00_NM_MIRROR', 'em032_00_BM', 'em032_00_BM+A', 'em032_00_blood_BM')
GLOW = 'XfBA_AW_0__m01_angry'
GLOW_GROUP = {g: g for g in range(16, 25)}
GLOW_GROUP.update({4: 25, 101: 26, 0: 27})
# his glow on GU Tigrex's own rage-vein material (0.1.3, 2026-12-14): 4U 'XfBA_AW_0' = tAlbedoMap (uv, the strip his
# animation scrolls) x tExtendMap (uv2, the body-atlas mask), both em080_02_BM; GU's vein 'XfBA_A0__m01_angry' is the
# same scheme (FAlbedoTypeExtendModulate: tAlbedoMap on FUVPrimary x tAlbedoBlendMap on FUVExtend, 2-UV meshes, C:
# tools/mod4u2gu.py UV2_GU). Before 0.1.3: 'add' (one map, uv2 dropped: the strip slid over the whole mesh, S).
GLOW_TEMPLATE = 'vein'
GLOW_SLOTS = {'tSpecularMap': 0}       # GU's vein has none (C); tAlbedoMap / tAlbedoBlendMap = his texture
AUTOPLAY = 'Normal'


def check_ai_field(gpath):
    p, t = gpath(AI_FIELD)
    assert p == 'enemy\\cmd_tbl\\em032_00_cmdtbl', ('manifest field %d is not GU Tigrex\'s AI table' % AI_FIELD, p)
    return t


def glow_model(rom, G, notes):
    """(MOD bytes, MRL bytes, [(texture path, data)]) of GU em032_00's model + his 4U glow meshes and material (paths
    still GU's em032_00: gu_model renames them)"""
    stem, stem4 = P0 + 'mod' + BS + 'em032_00', P4 + 'mod' + BS + 'em080'
    S4 = {(p, t): d for p, t, d in arcpack.read(open(SRC_4U, 'rb').read())[1]}
    dg, rgb = G[(stem, T['MOD'])], G[(stem, T['MRL'])]
    d4, r4b = S4[(stem4, T['MOD'])], S4[(stem4, T['MRL'])]
    mg, m4, rg, r4 = modlib.parse(dg), modlib.parse(d4), mrl.read(rgb), mrl.read(r4b)
    assert frenzy_arc.gu_mod(dg, mg) == dg and frenzy_arc.gu_mrl(rgb, rg) == rgb, 'GU model rebuild differs'
    gi = mg['materials']                                   # the new material's index
    extra = {}
    for k, x in enumerate(m4['mesh_list']):
        if m4['material_names'][x['material']] != GLOW: continue
        extra[k] = (GLOW_GROUP[x['group']], gi)
    assert len(extra) == 16 and not set(GLOW_GROUP.values()) & {x['group'] for x in mg['mesh_list']}, (
        'his glow meshes / GU groups changed', sorted(extra), sorted({x['group'] for x in mg['mesh_list']}))
    mod_out, groups, gmats, moved = frenzy_arc.overlay_mod(dg, mg, d4, m4, None, extra, [GLOW], uv2=[GLOW])
    assert not gmats and sorted(groups) == sorted(set(GLOW_GROUP.values())), (gmats, groups)
    # his glow texture (4U em080_02_BM), the material's only map
    mm = [m for m in r4['mats'] if m['name'] == mrl.name_hash(GLOW)][0]
    src = r4['textures'][[v for n, t, v in mm['params'] if n == 'tAlbedoMap'][0] - 1][1]
    assert src == P4 + 'mod' + BS + 'em080_02_BM', src
    tpath = P0 + 'mod' + BS + 'em032_00_02_BM'
    assert tpath not in {p for p, t in G}
    tdata = tex.encode_gu(hdtex.get(tex.decode(S4[(src, T['TEX'])]), src), 'bc3')
    idx = len(rg['textures']) + 1
    maps4 = {n: v for n, t, v in mm['params'] if t == 3 and n in ('tAlbedoMap', 'tExtendMap', 'tProceduralMap')}
    assert maps4 == {'tAlbedoMap': maps4['tAlbedoMap'], 'tExtendMap': maps4['tAlbedoMap'], 'tProceduralMap': 0}, (
        '4U glow maps changed (strip and mask = one texture)', maps4)
    w, block, states = frenzy_arc.overlay_material(rom, r4, GLOW, idx, None, GLOW_TEMPLATE, GLOW_SLOTS)
    mrl1 = frenzy_arc.gu_mrl(rgb, rg, [tpath], [(w, block)])
    # his 4U material animations on it (a second pass: gu_mrl gives new materials no animation block)
    r1 = mrl.read(mrl1)
    m = r1['mats'][gi]
    sw = {n: mrl.rec_name(0x22, v) for n, t, v in m['params'] if t == 0}      # switch value = (hash << 12) | record
    tx = {n: v for n, t, v in m['params'] if t == 3}
    assert (sw['FAlbedo'], sw['FUVAlbedoMap'], sw['FUVAlbedoExtendMap'], sw['FUVTransformPrimary']) == (
        'FAlbedoTypeExtendModulate', 'FUVPrimary', 'FUVExtend', 'FUVTransformOffset') and tx == {
        'tAlbedoMap': idx, 'tAlbedoBlendMap': idx, 'tSpecularMap': 0}, ('glow material is not GU\'s vein scheme', sw, tx)
    cbw = {}
    for k in range(m['words'][6] & 0xFFF):
        a, v, word = struct.unpack_from('<III', m['block'], 12 * k)
        if a & 0xF == 1: cbw[mrl.rec_name(0x22, word)] = word
    entries4 = mrl_anim.material_anims(r4b)[1][mrl.name_hash(GLOW)]
    names = [e['name'] for e in entries4]
    want = [mrl.name_hash(n) for n in ('Normal', 'Gekkou', 'Angry')]
    assert names == want, ('his 4U glow animations changed', [hex(n) for n in names])
    gu = mrl_anim.gu_entries(entries4, cbw)
    # test switch (2026-12-18, the maintainer: 4U's rage veins are bright red, ours unseen): MTIG_GLOW_X=k scales the
    # Angry / Gekkou emission (4U (2, 0, 0)) by k; unset = 4U's value. GU's own Tigrex veins are ~4x brighter (S)
    glow_x = float(os.environ.get('MTIG_GLOW_X', '1'))
    for e in gu:
        if e['name'] == mrl.name_hash('Normal'): continue
        for t in e['tracks']:
            if mrl_anim.var_name(0x22, t['cb'], t['var']) == ('$Globals', 'fEmissionColor'):
                t['keys'] = [(k[0],) + tuple(v * glow_x for v in k[1:4]) + tuple(k[4:]) for k in t['keys']]
    if glow_x != 1.0: notes.append('TEST: rage / Gekkou glow emission x%g (MTIG_GLOW_X)' % glow_x)
    for e in gu:
        if e['name'] == mrl.name_hash(AUTOPLAY): e['flags'] |= mrl_anim.FLAG_AUTOPLAY
    dropped = sum(1 for e in entries4 for t in e['tracks']
                  if mrl_anim.var_name(0x20, t['cb'], t['var']) not in mrl_anim.TRACK_MAP)
    mrl_out = frenzy_arc.gu_mrl(mrl1, r1, anims={gi: mrl_anim.build(gu)})
    assert mrl.read(mrl_out)['mats'][gi]['anim'], 'no animation block on the glow material'
    nv = sum(m4['mesh_list'][k]['numVertices'] for k in extra)
    mo = modlib.parse(mod_out)
    fm = {x['fmt'] for x in mo['mesh_list'] if mo['material_names'][x['material']] == GLOW}
    assert fm == {mod4u2gu.UV2_GU}, ('glow meshes not in GU\'s 2-UV format', [hex(f) for f in fm])
    notes.append('glow layer: 16 4U meshes (%d vertices, uv + uv2 kept: GU 2-UV format 0x64593025) -> GU groups %s, '
                 'material %d %s on \'%s\' (4U states %s; strip x mask), texture em032_02_02_BM (4U em080_02_BM) on '
                 'tAlbedoMap + tAlbedoBlendMap, animations Normal (autoplay) / Gekkou / Angry, %d 4U tracks '
                 'without a GU equivalent dropped' % (nv, sorted(groups), gi, GLOW, GLOW_TEMPLATE, states, dropped))
    return mod_out, mrl_out, [(tpath, tdata)]


def gu_model(G, rom, notes, mod_out, mrl_out, tex4):
    """Brute's gu_model: GU em032_00's model files under his paths, albedo recoloured; MOD / MRL with his glow layer;
    his glow texture before the MRL"""
    import recolour_em032_02
    recoloured = recolour_em032_02.build(rom, notes)
    old, new = b'em032_00', b'em032_02'
    stem = P0 + 'mod' + BS + 'em032_00'
    out, put = [], False
    for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod' + BS) or t not in (T['TEX'], T['MRL'], T['MOD']): continue
        d = {(stem, T['MOD']): mod_out, (stem, T['MRL']): mrl_out}.get((p, t), G[(p, t)])
        name = p.split(BS)[-1]
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em032_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            if not put:
                out += [(q.replace(P0, P).replace('em032_00', 'em032_02'), T['TEX'], b) for q, b in tex4]
                put = True
            d = d.replace(old, new)
            assert old not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em032_00', 'em032_02') for th, q in r['textures']]
        else:
            assert old not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em032_00', 'em032_02'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + len(tex4) + 4 and \
        kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX'])
    notes.append('model: GU em032_00 MOD / MRL / textures (and its tail model) under em032_02 paths, albedo maps %s '
                 'in his 4U colours' % sorted(recoloured))
    return out


def gekkou_block(data, notes):
    """dttune with his 4U heat-state ("Gekkou") block. 4U (C): anger struct 0x93863c()+0x78 = em080 etd word 34 (s16
    threshold 400, s16 duration 9000, f32 x1.4 / x1.3 / x0.9, HP curve x10 = 56 bytes); setRage 0x93399c level 2.
    GU (C): the same machinery (setRage 0xbce6c, bit-16 path 0x7f740, meters 0xbcc04 / 0xbcfc0 / 0xc8ddc, multipliers
    0xb0b84 / 0xc0528) reads dttune obj+0xDC; GU's loader reads 128 bytes there, right before the obj+0xE0 scalars,
    when header byte 52 (-> obj+0x124) is 0. No GU dttune has the block and dt_convert maps no word 34, so it is made
    here: header byte 52 = 0, 4U's 56 bytes + 72 zero bytes (+124 / +126 = GU's time path, 0 = adds nothing, S).
    Not through GU's writer 0x576bc (it writes the pointer field, not the block, C). Verified by GU's own loader
    (gu_schema, emulated): whole file read, the block = these bytes, every other field and block unchanged."""
    import gu_schema
    u = emdata4u.load_4u('em080')['etd']
    p34 = struct.unpack_from('<I', u, 34 * 4)[0]
    blk = u[p34:p34 + 56] + bytes(72)
    assert struct.unpack_from('<2h', blk, 0) == (400, 9000), '4U em080 etd word 34 changed'
    s0 = gu_schema.schema(data, 'dttune')
    assert s0['read'] == len(data) and data[52] == 1, ('dttune before the Gekkou block', s0['read'], len(data), data[52])
    off = [fo for fo, n, (reg, o) in s0['fields'] if reg == 'obj' and o == 0xE0]
    assert len(off) == 1, off
    off = off[0]
    out = bytearray(data)
    out[52] = 0
    out = bytes(out[:off]) + blk + bytes(out[off:])
    s1 = gu_schema.schema(out, 'dttune')
    assert s1['read'] == len(out), ('GU loader did not read the whole dttune', s1['read'], len(out))
    inb = [f for f in s1['fields'] if off <= f[0] < off + 128]
    rest = [((fo - 128) if fo >= off + 128 else fo, n, d) for fo, n, d in s1['fields'] if not off <= fo < off + 128]
    assert len(inb) == 1 and inb[0][:2] == (off, 128) and rest == s0['fields'], 'dttune fields moved'
    o0, o1 = s0['mem'][('obj', 0)], s1['mem'][('obj', 0)]
    pdc = struct.unpack_from('<I', o1, 0xDC)[0]
    k = [i for i, (p, n) in enumerate(s1['blocks']) if p == pdc]
    assert len(k) == 1 and s1['mem'][('heap', k[0])][:128] == blk, 'obj+0xDC block is not 4U em080 word 34'
    assert len(s1['blocks']) == len(s0['blocks']) + 1 and all(
        s1['mem'][('heap', i)] == s0['mem'][('heap', i)] for i in range(len(s0['blocks']))), 'other blocks changed'
    diff = [i for i in range(0x200) if o0[i] != o1[i] and not 0xDC <= i < 0xE0 and i != 0x124]
    assert not diff, ('dttune object fields changed', [hex(i) for i in diff])
    notes.append('dt_tune: his 4U Gekkou block (em080 etd word 34: 400 / 9000 frames, x1.4 / x1.3 / x0.9, HP curve) '
                 'at file offset %#x -> obj+0xDC, header byte 52 = 0; GU loader check: %d / %d bytes read, rest '
                 'unchanged' % (off, s1['read'], len(out)))
    return out


def dt_block(s, objoff):
    """file offset of the dttune block that obj+objoff points to (gu_schema of the file)"""
    p = struct.unpack_from('<I', s['mem'][('obj', 0)], objoff)[0]
    k = [i for i, (q, n) in enumerate(s['blocks']) if q == p]
    fo = [f for f, n, (reg, o) in s['fields'] if len(k) == 1 and reg == 'heap%d' % k[0] and o == 0]
    assert len(fo) == 1, ('dttune obj+%#x is not one block' % objoff, k, fo)
    return fo[0]


def clash_fields(data, gu, c11, c80, clash, notes):
    """dt_tune fields where dt_merge kept GU's bytes (GU retuned 4U Tigrex there and 4U Molten differs): the
    maintainer's rule (2026-12-17, issue #93) = 4U em080 x (GU em032_00 / 4U em011) of the same field, 4U em080
    unscaled where the ratio is undefined. Meat row 7 of obj+0x70 / +0x74 (4U etd words 7 / 8; rows of 10 u8, GU
    0x71078 + 0xc / + 0x10): GU's class reads row 7 only for variant 2 (C: e24fbc.. Gekkou part 7 -> alt row 7,
    e25310 calm part 7 -> base row 7; Tigrex / Brute part 7 -> alt row 3, e25250), so GU's row 7 is a filler (100 in
    all ten columns, both tables) and not a retune: no ratio, the whole row is 4U em080's. obj+0x8c +4: f32 rage
    attack multiplier (GU 0xb0b84 -> rec+0x38c, C), the ratio as a float32."""
    import gu_schema
    s = gu_schema.schema(data, 'dttune')
    out = bytearray(data)
    done = set()
    for objoff in (0x70, 0x74):
        o = dt_block(s, objoff) + 70
        assert gu[o:o + 10] == bytes([100] * 10), ('GU Tigrex meat row 7 is no longer a filler', hex(objoff))
        out[o:o + 10] = c80[o:o + 10]
        done |= set(range(o, o + 10))
        notes.append('dt_tune: obj+%#x meat row 7 (file %#x..%#x) = 4U em080\'s (GU\'s row is a filler: no ratio)' % (
            objoff, o, o + 9))
    o = dt_block(s, 0x8c) + 4
    g, a, m = (struct.unpack_from('<f', x, o)[0] for x in (gu, c11, c80))
    assert a != 0, '4U em011 rage attack multiplier is 0'
    struct.pack_into('<f', out, o, m * g / a)
    done |= set(range(o, o + 4))
    notes.append('dt_tune: rage attack multiplier (file %#x) = 4U em080 %.4g x GU %.4g / 4U em011 %.4g = %.4g' % (
        o, m, g, a, struct.unpack_from('<f', out, o)[0]))
    assert set(clash) <= done, ('dt_tune clash bytes without a rule', [hex(i) for i in sorted(set(clash) - done)])
    return bytes(out)


def head_break(gu, notes):
    """GU em032_00's dtbparts with his 4U head break count. Break records {part, LR count, HR count, group} start at
    file 0x4d (GU's loader -> obj+0x64, C). 4U em080's head breaks at count 3 (emd word 32), em011's at 2, and his 4U
    visibility rows show the wound at 3 (k_vis); with GU Tigrex's 2 the break sound and the subquest came one flinch
    before the wound (issue #100). GU's own variant-2 code still tests 3 too (e237f4: glow bit 16 until count > 2)."""
    recs = []
    for em in ('em011', 'em080'):
        d = emdata4u.load_4u(em)['emd']
        o = emdata4u.hw(d, 32)
        recs.append([tuple(d[o + 32 * i:o + 32 * i + 2]) for i in range(3)])
    assert recs == [[(0, 2), (4, 1), (6, 1)], [(0, 3), (4, 1), (6, 1)]], ('4U break counts', recs)
    assert gu[0x4d:0x59] == bytes([0, 2, 2, 1, 4, 1, 1, 2, 6, 1, 1, 2]), 'GU em032_00_dtbparts: break records moved'
    notes.append("dtbparts: GU em032_00's, head break count 2 -> 3 (4U em080 emd word 32)")
    return gu[:0x4e] + bytes([3, 3]) + gu[0x50:]


def check_4u(notes):
    """what lets his motions, attack / hit / body data stay GU Tigrex's: 4U em080 = em011 there (C)"""
    d11, d80 = emdata4u.load_4u('em011'), emdata4u.load_4u('em080')
    same = []
    for name, conv in (('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9))):
        if conv(d11) == conv(d80): same.append(name)
        else: notes.append('OPEN: 4U em080 %s differs from em011\'s (GU Tigrex\'s kept)' % name)
    a11, a80 = emdata4u.attackdata(d11['etd']), emdata4u.attackdata(d80['etd'])
    notes.append('4U em080 = em011: %s; attackdata %s' % (same, 'equal' if a11 == a80 else
                 'differs (%d vs %d records: his blast shell records, tools/shells_em032_02.py)' % (len(a11), len(a80))))


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    phash = BRUTE.phash
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = BRUTE.manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gpath = lambda k: ghash[BRUTE.fileid_entry(img, gman[k])]
    gfile = lambda k: G[gpath(k)]
    check_4u(notes)

    # ---- his own files
    own, ents = {}, []
    for k, stem in MODEL_FIELDS.items():
        assert gpath(k) == (P0 + 'mod' + BS + stem, T['MOD']), ('field %d is not GU\'s %s' % (k, stem))
    mod_out, mrl_out, tex4 = glow_model(rom, G, notes)
    ents += gu_model(G, rom, notes, mod_out, mrl_out, tex4)
    for k, stem in MODEL_FIELDS.items():
        own[k] = (P + 'mod' + BS + stem.replace('em032_00', 'em032_02'), T['MOD'])
    assert gpath(3) == (P0 + 'mod' + BS + 'em032_00', T['XFS'])
    ents.append((P + 'mod' + BS + 'em032_02', T['XFS'], gfile(3)))
    own[3] = (P + 'mod' + BS + 'em032_02', T['XFS'])
    # his AI table
    import ai_em032_02
    typ = check_ai_field(gpath)
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    S4 = {(p, t): d for p, t, d in arcpack.read(open(SRC_4U, 'rb').read())[1]}
    S11 = {(p, t): d for p, t, d in arcpack.read(open(SRC_4U_TIGREX, 'rb').read())[1]}
    cmd = lambda S: [d for (p, t), d in S.items() if re.search(r'\\data\\em\d{3}_cmd$', p)]
    c80, c11 = cmd(S4), cmd(S11)
    assert len(c80) == len(c11) == 1, '4U AI tables'
    ents.append(('enemy\\cmd_tbl\\em032_02_cmdtbl', typ, ai_em032_02.cmdtbl(gfile(AI_FIELD), c80[0], c11[0], lens, notes)))
    own[AI_FIELD] = ('enemy\\cmd_tbl\\em032_02_cmdtbl', typ)
    # tuning
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = gpath(k)[1]
        data, delta, clash = BRUTE.dt_merge(gfile(k), conv('dt_em011_gu_ranges', f), conv('dt_em080_gu_ranges', f),
                                            kind, notes)
        if kind == 'dt_tune':
            data = clash_fields(data, gfile(k), conv('dt_em011_gu_ranges', f), conv('dt_em080_gu_ranges', f), clash,
                                notes)
            data = gekkou_block(data, notes)
        path ='enemy\\%s\\em032_02_%s' % (kind, kind.replace('_', ''))
        ents.append((path, typ, data))
        own[k] = (path, typ)
    dtbparts = ('enemy\\dt_base\\em032_02_dtbparts', gpath(DTBPARTS_FIELD)[1],
                head_break(gfile(DTBPARTS_FIELD), notes))
    ents.append(dtbparts)
    import effects_em032_02              # his 4U effects (PEL u / PSL banks 0, 2, EFLs) and sounds
    files, late, fields = effects_em032_02.effects(gfile, gpath, notes)
    ents += files
    own.update(fields)
    sfiles, slate, sfields = effects_em032_02.sounds(gfile, gpath, notes)
    ents += sfiles
    late += slate
    own.update(sfields)
    import hagi_em032_02
    for k, data in hagi_em032_02.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em032_02' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em080 High / G tables in hagi s2 / s4 (tools/hagi_em032_02.py)')

    # ---- the shared GU em032_00 files (Brute's rule)
    replaced = {gpath(k) for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod' + BS)}
    while True:
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    have = {(p, t) for p, t, _ in ents}
    ents += [e for e in kept if (e[0], e[1]) not in have]
    notes.append('shared from em032_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    ents += late
    # ---- extras: his shells' family (tools/shells_em032_02.py)
    import shells_em032_02
    code4 = shells_em032_02.code_4u()
    shells_em032_02.check_code(code4, notes)
    ents += shells_em032_02.shell_family(gents, code4, notes)
    ents += shells_em032_02.rock_family(gents, code4, notes)        # his 7/58 rock (0.1.4)
    pts = effects_em032_02.rock_pts(gfile, gpath, notes)            # his tied SE list (field 15, after the extras)
    ents.append(pts)
    extras = {'shell01': (shells_em032_02.SHELL_DST, shells_em032_02.T_SHELL),
              'shell00': (shells_em032_02.ROCK_DST, shells_em032_02.T_SHELL),
              'pts_u': pts[:2],
              'dtbparts': dtbparts[:2]}
    ents = snd4u2gu.sound_order(ents)
    for p, t, d in ents:                         # a Tigrex next to him keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'GU em032_00 model + his 4U glow layer, albedo in his 4U colours',
                     1: 'GU em032_00 tail model, albedo in his 4U colours',
                     3: 'GU em032_00 parts states, glow groups hidden',
                     37: 'his AI table (GU em032_00 variant 2 + 4U em080_cmd, tools/ai_em032_02.py)',
                     33: 'GU em032_00_dttune + 4U em011 -> em080 differences',
                     32: 'GU em032_00_dtbase + 4U em011 -> em080 differences'}.get(
                         k, 'GU em032_00 + his 4U em080 effects / sounds' if k in (17, 18, 20, 13) else
                         'converted (4U em080)')
    extra_ids = {}
    for name in EXTRA_ORDER:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + extras[name])
        extra_ids[name] = fid
    shells_em032_02.check_header(open(os.path.join(MON, 'module', 'em032_02.h'), encoding='utf-8').read(),
                                 extra_ids['shell01'], extra_ids['shell00'])
    shells_em032_02.check_b0(open(os.path.join(MON, 'module', 'em032_02.c'), encoding='utf-8').read())
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em032_00, its file ID)'
    # field 15 (tied SE list) = his copy, an extra so the earlier IDs stay (0.1.4)
    assert gman[effects_em032_02.PTS_FIELD] != -1
    manifest[effects_em032_02.PTS_FIELD] = extra_ids['pts_u']
    src_of[effects_em032_02.PTS_FIELD] = 'GU em032_00u tied SE list + rows for his 7/58 rock effects'

    assert gman[DTBPARTS_FIELD] != -1
    manifest[DTBPARTS_FIELD] = extra_ids['dtbparts']
    src_of[DTBPARTS_FIELD] = 'GU em032_00 break records, head count 3 (4U em080)'

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(phash(p), t) for p, t, _ in back}
    for fid, p, t in new_files:
        assert (phash(p), t) in present, p
    for k in range(51):
        if manifest[k] != -1 and manifest[k] < FILE_ID_BASE:
            assert BRUTE.fileid_entry(img, manifest[k]) in present, (k, hex(manifest[k]))
    for p, t, d in back:
        if p.startswith(P) and t == T['MOD']: modlib.parse(d)
        if p.startswith(P) and t == T['TEX']: tex.decode(d)
        if p.startswith(P) and t == T['MRL']:
            assert {q for _, q in mrl.read(d)['textures']} <= {x for x, tt, _ in back if tt == T['TEX']}, p

    # ---- write
    os.makedirs(os.path.dirname(OUT_ARC), exist_ok=True)
    open(OUT_ARC, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - FILE_ID_BASE][1:] if fid >= FILE_ID_BASE else ghash[BRUTE.fileid_entry(img, fid)]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='em032_02 (Molten Tigrex)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields, **{k: '0x%x' % v for k, v in extra_ids.items()},
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)
    sec = portdata.Section('FILE')
    sec.u32(FILE_ID_BASE, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    # his own landing kind 8 = 4U's arrival g20 s0 (section AATO, module/area_kinds.c; tools/ai_em032_02.py, Nachtrag 4)
    import ai4u
    print('wrote', portdata.write_section(NAME, ai4u.aato_section(ALLOC['em_id'], {8: ai_em032_02.ARRIVAL['kind8']})))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d), extras %s' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files),
                                                      {k: hex(v) for k, v in extra_ids.items()}))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()

r"""build_em011_01_arc.py : build nativeNX/arc/enemy/em011_01.arc (Oroshi Kirin = GU Kirin variant 1, ID 0x10b) + its
data file section FILE.

  build_em011_01_arc.py      build, verify, then write (paths in monsters/4u/oroshi_kirin/):
      romfs/nativeNX/arc/enemy/em011_01.arc
      tools/em011_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em011\em011_01\..., the files it shares with variant 0
under em011_00's paths and file IDs (Rusted Kushala Daora's / Black Diablos' builders are the templates). GU's class
uEm011_00 runs it (variant byte 1). 4U runs Oroshi on Kirin's class uEm034 (C, notes/plan.md): em035.arc = em034.arc
but for its model files, albedo (its normal map's RGB = Kirin's), its effect files (EFLs, effect model and textures:
the ice versions; those its code posts are converted, effects() below) (asserted in shared_4u). Its AI table, motions, camera, MEF, sound
call / bank / waves and attack / hit / body / camera-body data are Kirin's (asserted). C = read in code / data, S =
strong, G = guess.
  own:
      mod\em011_01 MOD + MRL + XFS        GU em011_00's model files under our paths (its 4U model is 4U Kirin's,
                                           recolour_em011_01.py: so GU's model, GU's horn mesh and break states kept),
                                           the MRL's texture paths swapped em011_00 -> em011_01 (same length)
      mod\em011_01_BM                     its 4U colours on GU Kirin's detail (recolour_em011_01.py)
      mod\em011_01_NM_MIRROR(+A)          GU Kirin's normal / specular maps under our paths (4U's normal maps are equal)
      dt_tune\em011_01_dttune             GU em011_00's with 4U em035's values where the 4U em034 and em035 conversions
                                           differ (hitzone / element rows; Plum Daimyo Hermitaur's rule)
      hagi\hagi_s0..s4_em011_01           carves: 4U G tables in s4, GU's filler (hagi_em011_01.py)
      effect\pel\em\em011_01u             GU em011_00u + 5 list-2 records of its 4U ice (module/em011_01.c posts them),
                                           their 4U EFLs em035_000 / 003..006 converted (effects(), 0.3.0);
                                           list 1 350..352 / 230 (GU Kirin lightning) at mask 0 (0.6.6)
      ...\psl\enemy\em011\em011_01\mot\em011_01_4   GU's bank-4 PSL without Kirin's lightning slots (LIGHTNING_SLOTS)
      shell\em\em011_01_shell01\...      its shells' family (0.5.0): GU em011_00_shell01 renamed, HDS / HTS from the
                                           4U records of uShell003 108 / uShell039 (tools/shells_em011_01.py; no
                                           manifest field, extra file ID); its PEL u gains their effect records
  shared, GU em011_00 (original paths + file IDs): the AI table (GU's em011_00_cmdtbl runs 4U Oroshi's AI as variant 1:
      GU kept 4U's species switches as variant switches, C notes/plan.md 2), motion banks, camera, effects (PEL c,
      the PSLs of banks 0..3), sound (GU's arc holds 4U Oroshi's ice waves already),
      shells, attackdata, hitsize, bodydata, cambodydata, dtbase, dtbparts, action tune, area files.
"""
import json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emdata4u, mod as modlib, mrl, portdata, tex

NAME = 'oroshi_kirin'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em035.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/4u/romfs/data/em034.arc')
GU_ARC = '/nativeNX/arc/enemy/em011_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em011_01.arc')
OUT_JSON = os.path.join(HERE, 'em011_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E)
P0 = 'enemy\\em011\\em011_00\\'  # GU variant 0
P = 'enemy\\em011\\em011_01\\'   # ours
GU_MOD = P0 + 'mod\\em011_00'
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 33, 46, 47, 48, 49, 50, 17, 22]
# own files without a manifest field, IDs after the fields' (append only; a later own field goes after these):
# 'shell01' = its shells' family (0.5.0, tools/shells_em011_01.py; module/em011_01.h OK_SHELL_FILE)
EXTRA_ORDER = ['shell01']
# own fields added after the extras (their IDs after the extras', so no earlier ID moves): 37 = his own AI table
# (0.7.0, tools/ai_em011_01.py: GU's em011_00_cmdtbl reduced to variant 1 with 4U Oroshi's own cases back)
LATE_ORDER = [37]
AI_FIELD, AI_PATH = 37, 'enemy\\cmd_tbl\\em011_01_cmdtbl'
# ---- its own ice effects (0.3.0; notes/plan.md 10 / 11): 4U posts every em035 EFL from uEm034's code (flat table
# 0xef895c group 46), GU's Kirin class kept those handlers with the posts taken out, so module/em011_01.c posts them
# again from its own PEL u (field 17) = GU em011_00u's lists 1 and 2 + these list-2 records (ids above GU's 0..1001):
EFL_4U = 'effect\\efl\\em\\em035\\em035_%03d'
PEL_U = 'effect\\pel\\em\\em011_01u'
PSL4_GU = 'effect\\psl\\enemy\\em011\\em011_00\\mot\\em011_00_4'
PSL4 = 'effect\\psl\\enemy\\em011\\em011_01\\mot\\em011_01_4'
_Z3 = (0.0, 0.0, 0.0)
CODE_FX = [   # (4U file, record): joint 255 -> -1; masks -1 (the request ctor 0xc0ca90's); scale 1
    (EFL_4U % 3, dict(id=3500, joint=-1, k=-1, pos=_Z3, rot=_Z3, scl=(1.0, 1.0, 1.0), follow=True, once=True)),  # 1/6 start
    (EFL_4U % 4, dict(id=3501, joint=0, k=-1, pos=_Z3, rot=_Z3, scl=(1.0, 1.0, 1.0), follow=True, once=True)),   # 1/6 f60, aura A
    (EFL_4U % 0, dict(id=3502, joint=0, k=-1, pos=_Z3, rot=_Z3, scl=(1.0, 1.0, 1.0), follow=True, once=True)),   # aura B
    (EFL_4U % 5, dict(id=3503, joint=2, k=-1, pos=_Z3, rot=_Z3, scl=(1.0, 1.0, 1.0), follow=True, once=True)),   # live
    (EFL_4U % 6, dict(id=3504, joint=-1, k=-1, pos=_Z3, rot=_Z3, scl=(1.0, 1.0, 1.0), world=True))]             # ice attack
# GU's bank-4 PSL slots of GU Kirin's own effect files: 4U em034_4 / em035's motions 0x402 / 0x403 / 0x404 / 0x409
# carry no em effect event (C), GU puts PEL u 350..352 (em011_00_000) and 261..265 (em011_00_002 / 006 / 009 / 010 /
# 011) there (C); 0x409 is where 4U Kirin's 7/27 posts its group-45 lightning from code (S: their source); 4U Oroshi
# posts no group-45 file anywhere (C): out of its own PSL (G that 350..352 are lightning; the kind-3 common slots stay)
LIGHTNING_SLOTS = {2: {350}, 3: {350}, 4: {350, 351, 352}, 9: {261, 262, 263, 264, 265}}
DT_DIR = os.path.join(ROOT, 'dump/converted/em035')            # build.py step dt
OWN_4U = ('mod\\em035', 'mod\\em035_01_BM')                  # its own model files (4U paths without the em folder)


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Kirin's: em035.arc's files = em034.arc's under em034's paths but its
    model, albedo, normal map (RGB equal), effect files; 4U em034 / em035 attack / hit / body / camera-body data and
    part rows equal"""
    _, s1 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g0 = {(p, t): d for p, t, d in s1}                  # em035.arc ships Kirin's shared files under em034's paths
    g1 = {(p.replace('em034', 'em035'), t): d for p, t, d in s1}
    own = sorted({p for p, t in S if g1.get((p, t)) != S[(p, t)] and g0.get((p, t)) != S[(p, t)]})
    non_fx = [p for p in own if not p.startswith('effect\\')]
    assert sorted(non_fx) == sorted('enemy\\em035\\' + p for p in OWN_4U + ('mod\\em035_01_NM_MIRROR',)), \
        ('em035.arc\'s own files changed', non_fx)
    n4, n5 = (tex.decode(x) for x in (g1[('enemy\\em035\\mod\\em035_01_NM_MIRROR', T['TEX'])],
                                      S[('enemy\\em035\\mod\\em035_01_NM_MIRROR', T['TEX'])]))
    assert (n4[..., :3] == n5[..., :3]).all(), 'its normal map RGB differs from Kirin\'s now'
    d1, d2 = emdata4u.load_4u('em034'), emdata4u.load_4u('em035')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9))):
        assert conv(d1) == conv(d2), name + ' of em034 and em035 differ: convert it too'
    assert emdata4u.part_rows(d2['emd']) == emdata4u.part_rows(d1['emd']), 'visibility rows differ'
    notes.append('4U em035.arc: %d files, own (vs em034): its model, albedo, normal map (RGB = Kirin\'s), %d effect '
                 'files (the code-posted em035_000 / 003..006 converted: effects()); AI table, motions, sound, attackdata / hitsize / bodydata / '
                 'cambodydata / part rows = em034\'s' % (len(S), len(own) - len(non_fx)))


def gu_model(G, rom, notes):
    """GU em011_00's model files under our paths, the albedo recoloured; GU's entry order (textures, MRL, MOD, XFS)"""
    import recolour_em011_01 as rec
    out = []
    for p, t, d in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod\\'): continue
        q = p.replace(P0, P).replace('em011_00', 'em011_01')
        if t == T['MRL']:
            r = mrl.read(d)
            d = d.replace((P0 + 'mod\\em011_00').encode('ascii'), (P + 'mod\\em011_01').encode('ascii'))
            assert b'em011_00' not in d and [x for _, x in mrl.read(d)['textures']] == [
                x.replace(P0, P).replace('em011_00', 'em011_01') for _, x in r['textures']], p
        elif t == T['MOD']:
            assert b'em011_00' not in d, (p, 'a GU MOD names a path')
        elif t == T['XFS']:
            assert b'em011_00' not in d, (p, 'GU\'s XFS names a path')
        out.append([q, t, d, p])
    recoloured = rec.build(rom, notes)
    for e in out:
        name = e[3].split('\\')[-1]
        if e[1] == T['TEX'] and name in recoloured:
            h = tex.parse(e[2])
            e[2] = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
            assert tex.parse(e[2])['width'] == h['width'] and tex.parse(e[2])['mips'] == h['mips'], name
    kinds = [t for _, t, _, _ in out]
    assert kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX']), 'textures must come first'
    notes.append('model: GU em011_00 MOD / MRL / XFS / textures under em011_01 paths (GU\'s entry order), albedo %s '
                 'recoloured' % sorted(recoloured))
    return [(q, t, d) for q, t, d, _ in out]


def dt_merge(gu, c1, c2, notes):
    """GU's dttune with 4U em035's value at every byte where the conversions of 4U em034 and em035 differ (Plum's rule);
    GU retuned none of those bytes (asserted)"""
    assert len(gu) == len(c1) == len(c2), (len(gu), len(c1), len(c2))
    delta = [i for i in range(len(c1)) if c1[i] != c2[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c1[i]]
    assert delta and not set(delta) & set(retuned), ('GU retuned a byte em035 changes', [hex(i) for i in delta
                                                                                         if i in retuned])
    out = bytearray(gu)
    for i in delta: out[i] = c2[i]
    notes.append('dt_tune: GU em011_00 + %d bytes of 4U em034 -> em035 differences (%#x..%#x); GU\'s own %d retuned '
                 'bytes kept' % (len(delta), min(delta), max(delta), len(retuned)))
    return bytes(out)


def everwood_soil(notes):
    """RGBA area colour for the effects: the per-channel median of the 4U Everwood (m13) areas' area_color_soil (its one
    4U quest m01010 is there; Blue Yian Kut-Ku's steppe_soil rule)"""
    import ctr, efl4u2gu, re
    n, _ = ctr.main_ncch(efl4u2gu.ROM_4U)
    fs = n.romfs_reader()
    cols, ref_names = [], None
    for a in range(1, 13):
        try:
            _, ents = arcpack.read(fs.read('/loc/data/m13a%02d.arc' % a))
        except Exception:
            continue
        d = [d for p2, t, d in ents if p2 == 'stage\\m13d\\m13a%02dd\\sdl\\m13a%02dd-col' % (a, a)]
        if not d: continue
        names = re.findall(rb'[ -~]{4,}', d[0])
        ref_names = ref_names or names
        assert names == ref_names, 'm13a%02dd-col layout' % a
        cols.append([round(255 * x) for x in struct.unpack_from('<4f', d[0], 0xd0)])
    assert cols, 'no Everwood area colour found'
    soil = bytes(sorted(c[i] for c in cols)[len(cols) // 2] for i in range(4))
    notes.append('effect area colour: Everwood soil median %s (%d areas)' % (tuple(soil), len(cols)))
    return soil


def pel_ids(body):
    """record ids of a PEL list body (u8 path length, path, 2 bytes, 160 bytes: id at +0x30)"""
    ids, i = [], 0
    while i < len(body):
        L = body[i]
        ids.append(struct.unpack_from('<H', body, i + 1 + L + 2 + 0x30)[0])
        i += 1 + L + 2 + 160
    return ids


def psl_without(d, drop, notes):
    """GU's PSL with the PEL u (kind 4) slots `drop` {anim: ids} taken out (mask bit, id, kind, extra and the slot's bit
    in every event run cleared; same size, every other byte GU's)"""
    out = bytearray(d)
    n = struct.unpack_from('<H', d, 6)[0]
    gone = []
    for a, ids in sorted(drop.items()):
        assert a < n, a
        o = struct.unpack_from('<I', d, 8 + 4 * a)[0]
        assert o, ('PSL anim has no entry', a)
        da = struct.unpack_from('<I', d, o + 8)[0]
        mask = struct.unpack_from('<I', d, da)[0]
        cnt, ev = struct.unpack_from('<II', d, da + 0x144)
        found = set()
        for k in range(32):
            sid = struct.unpack_from('<H', d, da + 4 + 2 * k)[0]
            kind = struct.unpack_from('<I', d, da + 68 + 4 * k)[0]
            if not (mask >> k & 1) or kind != 4 or sid not in ids: continue
            found.add(sid)
            mask &= ~(1 << k)
            struct.pack_into('<H', out, da + 4 + 2 * k, 0)
            struct.pack_into('<I', out, da + 68 + 4 * k, 0)
            struct.pack_into('<I', out, da + 196 + 4 * k, 0)
            for e in range(cnt):
                b = struct.unpack_from('<I', out, ev + 8 * e)[0]
                struct.pack_into('<I', out, ev + 8 * e, b & ~(1 << k))
        assert found == ids, ('PSL bank 4 anim %d: GU slots %s, expected %s' % (a, sorted(found), sorted(ids)))
        struct.pack_into('<I', out, da, mask)
        gone.append('anim %d: %s' % (a, sorted(ids)))
    notes.append('PSL bank 4: GU em011_00_4 without its lightning slots (PEL u) %s' % '; '.join(gone))
    return bytes(out)


# (0.6.4 .. 0.6.8 had test switches here: the strike line em035_001 e1 off (TEST_STRIKE_LINE_OFF) and the calm aura
# off (TEST_AURA_OFF); both removed in 0.6.9 after the tests, notes/plan.md "0.6.4" .. "0.6.9".)


# 0.6.6 (2026-12-15, study-white-streaks-4.md; user: both off): the diag_efx log of 0.6.5 shows GU Kirin's own
# lightning posted from OUR PEL u on every strike request, although 4U Oroshi posts no Kirin (group-45) effect (C,
# plan.md): list 1 ids 350 / 351 / 352 = em011_00_000 (the sky bolt, a 20 m Polyline: the top candidate for the white
# streaks, S) and 230 = em011_00_003 (the blue horn charge flash). The PSL strip (LIGHTNING_SLOTS) did not catch them
# (GU code posts them, source not traced). Off by the PEL record's element mask 0 (C: the 160-B body is copied to the
# record object +0x20 at 0x3235f0, id u16 +0x30 = object +80 at 0x32682c; +0x48 is the element mask, the body field a
# code post overrides with request bit 18 (0x31c708 copy loop, 0x179dc0 helper); a post that sets bit 18 would still
# draw it: S that Kirin's do not). Only OUR em011_01u; GU's em011_00u is not touched. Only the 4 mask words differ.
# GU's masks (C, GU em011_00u): 350 / 351 = 1, 352 / 230 = 2.
# 0.7.2 (2026-12-15, the user's decision "JA BAU ES SO"; side-session study-kirin-bluecharge.md): the other GU Kirin
# list-1 records our em011_01u still had unmasked go off the same way, as a belt (no visible change expected: 4U Oroshi
# posts no group-45 file at all, C): 200 em011_00_007 (Polyline + 3 Models, horn joint 202) and 201 em011_00_008
# (joint 0), both mask -1; 261..265 em011_00_009 / 010 / 006 / 011 / 002 (taken out of PSL anim 9, LIGHTNING_SLOTS),
# masks 1 / 2 / 2 / -1 / -1 (C, GU em011_00u). 231 (em011_00_012, ground debris on 0x40a) stays: 4U shares it.
KIRIN_LIGHTNING_OFF = {350: ('em011_00_000', 1), 351: ('em011_00_000', 1), 352: ('em011_00_000', 2),
                       230: ('em011_00_003', 2),
                       200: ('em011_00_007', 0xffffffff), 201: ('em011_00_008', 0xffffffff),
                       261: ('em011_00_009', 1), 262: ('em011_00_010', 2), 263: ('em011_00_006', 2),
                       264: ('em011_00_011', 0xffffffff), 265: ('em011_00_002', 0xffffffff)}   # id: (EFL, GU mask)

# 0.7.2 (2026-12-15, the user's decision "JA BAU ES SO"; side-session study-kirin-bluecharge.md; C unless marked): the
# blue line when he charges up = 4U's own ice-charge unit em035_005 entry 1 (posted by module/em011_01.c live_on() at
# frame 30 of the charge 7/41..44 / 7/29 / 7/62 -> 7/63, as 4U 0x7e9404 does): a Polyline, colour 13 27 ff (blue),
# alpha 0x50, mode 4, speed 79, byte-identical to 4U's, the only blue line unit on his body then. GU draws it as hard
# blue bolts (S; 4U's and GU's Polyline length / width fields are read differently, unidentified, study-white-streaks-2).
# Off by its element mask 0 (the 0.6.5 "Test A" way, efl4u2gu.hide_grey_models'): only that word of em035_005 changes
# (asserted). A look change the user chose: one 4U unit goes, every other unit of em035_005 stays.
CHARGE_LINE = ('effect\\efl\\em\\em035\\em035_005', 1)    # (EFL path, entry)
UNIT_POLYLINE = 1                                            # EFL unit types: 0 Billboard, 1 Polyline, 2 Polygon


def charge_line_off(d, notes):
    """em035_005 (converted) with entry 1's element mask 0 (its Polyline asserted, its element block not shared);
    every other byte unchanged (asserted)"""
    import efl4u2gu
    p = efl4u2gu.efl_parse(d)
    e = p['ents'][CHARGE_LINE[1]]
    assert e[0] >> 8 and e[1] >> 8, ('em035_005 entry 1 has no element / unit', e)
    assert e[1] & 0xFF == UNIT_POLYLINE, ('em035_005 entry 1 is no longer a Polyline', e[1] & 0xFF)
    assert sum(1 for x in p['ents'] if x[0] >> 8 == e[0] >> 8) == 1, 'em035_005 entry 1 shares its element block'
    eo = (e[0] >> 8) + 0x30
    old = struct.unpack_from('<I', d, eo)[0]
    assert old, 'em035_005 entry 1 is already off'
    out = bytearray(d)
    struct.pack_into('<I', out, eo, 0)
    assert [k for k in range(len(d)) if out[k] != d[k]] and all(eo <= k < eo + 4 for k in range(len(d))
                                                                  if out[k] != d[k]), 'more than the mask word changed'
    notes.append('0.7.2: the blue charge line off: %s entry %d element mask %#x -> 0 (its Polyline; 4U\'s unit)' % (
        CHARGE_LINE[0].split('\\')[-1], CHARGE_LINE[1], old))
    return bytes(out)


def pel_list_masks_off(n, body, drop, notes):
    """PEL list body (count n) with the records `drop` {id: (EFL file name, GU mask)} at element mask 0 (each id exactly
    once in the list, its EFL path and GU's mask asserted); every other byte unchanged (asserted)"""
    out, i, found = bytearray(body), 0, {}
    while i < len(body):
        L = body[i]
        path = body[i + 1:i + 1 + L].decode('ascii')
        st = i + 1 + L + 2
        rid = struct.unpack_from('<H', body, st + 0x30)[0]
        if rid in drop:
            assert rid not in found, ('PEL list 1 id twice', rid)
            assert path == 'effect\\em\\em011\\' + drop[rid][0], ('PEL list 1 id %d is no longer %s' % (rid, drop[rid]), path)
            mask = struct.unpack_from('<I', body, st + 0x48)[0]
            assert mask == drop[rid][1], ('PEL list 1 id %d element mask' % rid, hex(mask))
            struct.pack_into('<I', out, st + 0x48, 0)
            found[rid] = st + 0x48
        i = st + 160
    assert i == len(body) and len(pel_ids(body)) == n
    assert set(found) == set(drop), ('PEL list 1 ids missing', set(drop) - set(found))
    diff = {k for k in range(len(body)) if out[k] != body[k]}
    assert diff and diff <= {o + b for o in found.values() for b in range(4)}, 'more than the mask words changed'
    notes.append('0.6.6 / 0.7.2: GU Kirin lightning off on Oroshi: PEL u list 1 ids %s element mask (GU %s) -> 0 (sky bolt '
                 'em011_00_000, horn flash em011_00_003)' % (sorted(drop), [drop[k][1] for k in sorted(drop)]))
    return bytes(out)


# 0.6.8 (2026-12-15, kirin-aura-progress.md): the white streaks = the calm aura em035_000's puffs drawing a strip of the
# texture's OTHER edge along one side of each quad. GU's Billboard vertex build 0xa7e768 (called by both camera-facing
# draws, 0xa7b998 / 0xa7ca64) takes the EAN frame's integer rect (x, y, w, h) as texel coordinates: v = y .. y + h,
# but with the particle's v-flip bit (particle +0x18 bit 27) v = y + h - 1 .. y - 1, and u = x + w - 1 .. x - 1 with
# the u-flip bit 26 (C: a7e9a0..a7e9d8). Those bits come from unit +0x50 bits 10 / 11 (random flips, 0xa69d00, and
# 0xa7d8cc, C); em035_000's units have them (+0x50 = 0xc00, 4U's), entry 0 = (2, 0, 62 x 64) touches v = 0. So a
# v-flipped puff samples texel row -1 at its edge = the texture's LAST rows under wrap addressing, and the 4U texture
# em035_000_BM_NOMIP (256 x 128, ours = 4U's pixels, C) is opaque there: rows 67..127 hold the shard pictures on an
# alpha-255 grey (161) ground (C), rows 61..66 are the clear gutter. Expected shape (S, wrap + bilinear): a full-alpha
# band of half a texel plus a one-texel ramp (flipped puffs), a half-texel 50 % line (the others); measured in shots
# 16 / 29 (study-white-streaks-5.md, C): hard 1-px edge + plateau + ~7-px ramp, 10-11 px wide, and a ~4-px one, flat
# cut ends, near-neutral grey added. Proven by the 0.6.7 test (aura off -> no streaks, user). Which address mode GU's
# effect sampler uses is not read (S: wrap; under clamp row -1 = row 0, a clear row, and nothing would show).
# Fix: those wrapped-to rows under entry 0's columns are made clear (alpha 0, RGB kept): rows 125..127 x columns 0..64.
# No unit of this arc draws the bottom half (every em035_000-textured unit uses EAN entry 0 or 1, both v 0..64, C);
# column 64 is entry 1's first column (its corner texel only). Entry 1's users (em035_002..005 / 201 / 202) have the
# same flips and edge: not changed here (notes/plan.md "0.6.8").
# 0.6.9 (2026-12-15; user test of 0.6.8: "normale Aura passt nun, im Rage sind die Striche wieder da" = the wrap
# bleed proven for entry 0): the same fix for EAN entry 1 = (64, 0, 64 x 64), the rage aura em035_004 e0 (3501) and
# em035_002 / 003 / 005 / 201 / 202 (all +0x50 = 0x10c00: random u / v flips, C). Its quads read u 63..128 (u-flip
# x + w - 1 .. x - 1) and v -1..64 (v-flip), i.e. with bilinear columns 62..128 and the wrapped rows 126 / 127 (C);
# the top-half columns 62..65 / 126..128 are already clear (C), so only the wrapped rows matter: rows 125..127 (row 125
# as margin, as 0.6.8) x columns 64..128 now too. aura_tex_users() computes that read box from every unit of the arc
# that uses this texture and asserts it lies inside the cleared texels, and that no unit's own cell touches them.
AURA_TEX = 'effect\\base\\em\\em035\\em035_000_BM_NOMIP'
AURA_TEX_WRAP_ROWS = (125, 126, 127)
AURA_TEX_COLS = ((0, 65, 'entry 0, 0.6.8'), (64, 129, 'entry 1, 0.6.9'))    # [c0, c1) per EAN entry


def aura_tex_users(out, H, W):
    """every unit of the converted arc `out` textured with AURA_TEX (H x W, 4U's 128 x 256 or HD_TEX's s times it, the
    EAN rects s times 4U's: efl4u2gu.hd_ean): (file, entry, EAN entry, rect); asserts that each cell lies in rows
    0..64 s (away from AURA_TEX_WRAP_ROWS) and that the wrapped rows its flipped / bilinear edge reads (a margin in
    texels of this texture, whatever its size) are cleared texels (AURA_TEX_COLS, s times)"""
    import efl4u2gu
    T = efl4u2gu.T
    s = W // 256
    assert (H, W) == (128 * s, 256 * s), (H, W)
    clear = {(r, c) for r in range(AURA_TEX_WRAP_ROWS[0] * s, (AURA_TEX_WRAP_ROWS[-1] + 1) * s)
             for c0, c1, _ in AURA_TEX_COLS for c in range(c0 * s, c1 * s)}
    users = []
    for (p, t), d in out.items():
        if t != T['EFL']:
            continue
        for i, e in enumerate(efl4u2gu.efl_parse(d)['ents']):
            if not e[1] >> 8:
                continue
            o = (e[1] >> 8) + 0x30
            u = d[o:o + 0x1a0]
            if u[0x70:0x130].split(b'\0')[0].decode('latin1') != AURA_TEX:
                continue
            assert e[1] & 0xFF == 0, ('aura texture on a non-Billboard unit', p, i)
            ean = out[(u[0x130:0x170].split(b'\0')[0].decode('latin1'), T['EAN'])]
            uv = struct.unpack_from('<I', u, 0x50)[0]
            n, e0, er = struct.unpack_from('<I', ean, 8)[0], (uv >> 16) & 0xFF, uv >> 24
            for ei in range(e0, min(n, e0 + er + 1)):
                off, cnt = struct.unpack_from('<II', ean, 0x10 + 32 * ei)
                for f in range(cnt & 0xFFFF):
                    x, y, w, h = struct.unpack_from('<HHHH', ean, 0x10 + off + 24 * f)
                    assert y + h <= 64 * s < AURA_TEX_WRAP_ROWS[0] * s, ('aura texture cell reaches the cleared rows', p, i, ei)
                    # read box: u x-1 .. x+w, v y-1 .. y+h (flip offsets of 0xa7e768) + one bilinear neighbour
                    rows = {r % H for r in range(y - 2, y + h + 1)}
                    cols = {c % W for c in range(x - 2, x + w + 1)}
                    wrapped = {(r, c) for r in rows if r >= H - 3 for c in cols}
                    assert wrapped <= clear, ('aura texture: wrapped texels read but not cleared', p, i, ei,
                                              sorted(wrapped - clear)[:4])
                    users.append((p.split('\\')[-1], i, ei, (x, y, w, h)))
    assert users, 'no unit uses the aura texture'
    return users


def aura_tex_wrap_clear(d, a4, notes, users):
    """the aura texture (GU rgba8, 1 mip; 4U's pixels, or HD_TEX's upscale: s x 4U's size) with AURA_TEX_WRAP_ROWS x
    AURA_TEX_COLS (s times) at alpha 0; the 4U texture a4 had alpha 255 there (asserted); every other texel unchanged
    (asserted)"""
    a = tex.decode(d)
    s = a.shape[1] // 256
    assert a4.shape == (128, 256, 4) and a.shape == (128 * s, 256 * s, 4) and (s > 1 or (a == a4).all()) and \
        tex.encode_gu(a, 'rgba8', mips=1) == d, 'aura texture layout changed'
    rows4 = list(AURA_TEX_WRAP_ROWS)
    cols4 = sorted({c for c0, c1, _ in AURA_TEX_COLS for c in range(c0, c1)})
    assert (a4[rows4][:, cols4, 3] == 255).all() and (a4[61:67][:, cols4, 3] == 0).all(), 'aura texture rows changed'
    rows = list(range(rows4[0] * s, (rows4[-1] + 1) * s))
    cols = sorted({c for c0, c1, _ in AURA_TEX_COLS for c in range(c0 * s, c1 * s)})
    b = a.copy()
    for r in rows:
        b[r, cols, 3] = 0
    out = tex.encode_gu(b, 'rgba8', mips=1)
    back = tex.decode(out)
    # HD: the last row blends 4U's row 127 with its wrapped row 0, so some of it may be clear already
    assert (back == b).all() and int((back != a).any(axis=2).sum()) == int((a[rows][:, cols, 3] != 0).sum())
    for c0, c1, what in AURA_TEX_COLS:
        notes.append('0.6.8 / 0.6.9: aura texture %s rows %s x columns %d..%d alpha 255 -> 0 (%s: the texels a '
                     'flipped puff wraps to at its edge = the white streaks)' % (AURA_TEX.split('\\')[-1], rows, c0 * s,
                                                                                c1 * s - 1, what))
    notes.append('  aura texture users (file, entry, EAN entry, rect): %s' % users)
    return out


def effects(S, gfile, gpath, notes):
    """its own PEL u (field 17) and bank-4 PSL (field 22) -> ([(path, type, data)], {field: (path, type)})"""
    import efl4u2gu, shells_em011_01
    T4 = efl4u2gu.T
    ALL_FX = CODE_FX + shells_em011_01.code_fx()        # + its shells' posts (0.5.0, tools/shells_em011_01.py)
    for p, r in ALL_FX:
        assert (p, T4['EFL']) in S, ('4U EFL missing', p)
    gu_lists = efl4u2gu.pel_lists(gfile(17))
    assert gpath(17) == ('effect\\pel\\em\\em011_00u', T4['PEL']), gpath(17)
    assert not {r['id'] for _, r in ALL_FX} & set(pel_ids(gu_lists[2][1])), 'code FX ids collide with GU\'s list 2'
    # 0.6.2 solid_fill 127 (as Berserk / Seltas / Tidal / Nerscylla / Molten): GU's effect material doubles the vertex
    # colour (127 = 1.0, white = 2.0; efl4u2gu), so ef_em035's colourless BSSolid meshes (mats 1 / 4, 7 meshes) drew at
    # 2x the unit colour = the glowing white ice (study-kirin-crash.md section 2, C). Only ef_em035's MOD changes (C:
    # qe001_000 has no solid material). No intensity bake (that would brighten the particles, a separate look change)
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef='effect\\mef\\em\\em034_0', em_efl='effect\\efl\\em\\em035\\-',
                groups={}, extra=[], lmts=[], pel=PEL_U, soil=everwood_soil(notes), list2=gu_lists[2],
                extra2=ALL_FX, solid_fill=(127, 127, 127, 255))
    log = []
    out = efl4u2gu.effect_set(spec, log)
    k = (AURA_TEX, efl4u2gu.T['TEX'])
    h = tex.parse(out[k])
    out[k] = aura_tex_wrap_clear(out[k], tex.decode(S[k]), notes, aura_tex_users(out, h['height'], h['width']))
    k = (CHARGE_LINE[0], efl4u2gu.T['EFL'])
    out[k] = charge_line_off(out[k], notes)
    mine = efl4u2gu.pel_lists(out.pop((PEL_U, T4['PEL'])))
    assert mine[1][0] == 0, 'no MEF record of ours belongs in list 1'
    list2 = mine[2]
    assert list2[0] == gu_lists[2][0] + len(ALL_FX) and list2[1].startswith(gu_lists[2][1]), 'PEL list 2 = GU + ours'
    assert gu_lists[0][0] == 0, 'GU em011_00u list 0 not empty'
    list1 = (gu_lists[1][0], pel_list_masks_off(gu_lists[1][0], gu_lists[1][1], KIRIN_LIGHTNING_OFF, notes))
    pel = b'PEL\0' + struct.pack('<II', 15, 0) + struct.pack('<I', list1[0]) + list1[1] + \
        struct.pack('<I', list2[0]) + list2[1]
    back = efl4u2gu.pel_lists(pel)
    assert back[1] == list1 and back[2] == list2, 'merged PEL u layout'
    assert gpath(22) == (PSL4_GU, gpath(22)[1]), gpath(22)
    psl = psl_without(gfile(22), LIGHTNING_SLOTS, notes)
    ents = [(p, t, d) for (p, t), d in out.items()] + [(PEL_U, T4['PEL'], pel), (PSL4, gpath(22)[1], psl)]
    notes.append('effects: PEL u = GU em011_00u (list 1: %d, list 2: %d) + code records %s (list 2); %d converted '
                 '4U files' % (gu_lists[1][0], gu_lists[2][0], [r['id'] for _, r in ALL_FX], len(out)))
    notes.extend('  ' + l for l in log)
    return ents, {17: (PEL_U, T4['PEL']), 22: (PSL4, gpath(22)[1])}


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gpath = lambda k: ghash[fileid_entry(img, gman[k])]
    gfile = lambda k: G[gpath(k)]                       # GU em011_00's file of manifest field k
    assert gpath(0) == (GU_MOD, T['MOD']) and gpath(3) == (GU_MOD, T['XFS']), (gpath(0), gpath(3))
    assert gman[1] == -1, 'GU Kirin has a second model now'
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, gu_model(G, rom, notes)
    own[0] = (P + 'mod\\em011_01', T['MOD'])
    own[3] = (P + 'mod\\em011_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    assert conv('dt_em034_gu_ranges', 'dtbase.bin') == conv('dt_em035_gu_ranges', 'dtbase.bin'), 'dtbase differs now'
    typ = gpath(33)[1]
    data = dt_merge(gfile(33), conv('dt_em034_gu_ranges', 'dttune.bin'), conv('dt_em035_gu_ranges', 'dttune.bin'), notes)
    ents.append(('enemy\\dt_tune\\em011_01_dttune', typ, data))
    own[33] = ('enemy\\dt_tune\\em011_01_dttune', typ)
    import hagi_em011_01                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em011_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em011_01' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em035 G tables in hagi s4 (tools/hagi_em011_01.py)')
    fx_ents, fx_own = effects(S, gfile, gpath, notes)   # its 4U ice effects (module/em011_01.c posts them)
    ents += fx_ents
    own.update(fx_own)
    import ai_em011_01, emc, routes4u    # its own AI table (0.7.0): 4U Oroshi's selectors, no GU Kirin lightning charge
    assert gpath(AI_FIELD)[0] == 'enemy\\cmd_tbl\\em011_00_cmdtbl', ('manifest field 37 is not GU Kirin\'s AI table',
                                                                     gpath(AI_FIELD))
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    ents.append((AI_PATH, gpath(AI_FIELD)[1], ai_em011_01.cmdtbl(gfile(AI_FIELD), routes4u.emc_of('em035'), lens,
                                                                 notes)))
    own[AI_FIELD] = (AI_PATH, gpath(AI_FIELD)[1])

    # ---- the shared GU em011_00 files: everything but what ours replace and em011_00's model files
    replaced = {gpath(k) for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod\\')}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    ents = ents[:len([e for e in ents if e[0].startswith(P + 'mod\\')])] + kept + \
        ents[len([e for e in ents if e[0].startswith(P + 'mod\\')]):]
    notes.append('shared from em011_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # ---- extras (no manifest field, 0.5.0): its shells' family (after the kept GU files and its PEL u: what the def
    # names comes first; tools/shells_em011_01.py)
    import shells_em011_01
    code4 = shells_em011_01.code_4u()
    shells_em011_01.check_code(code4, notes)
    ents += shells_em011_01.shell_family(gents, code4, notes)
    extras = {'shell01': (shells_em011_01.SHELL_DST, shells_em011_01.T_SHELL)}
    for p, t, d in ents:                        # a Kirin next to it keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em011_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER + LATE_ORDER), 'add new own fields at the end of LATE_ORDER: %s' % (
        set(own) - set(OWN_ORDER + LATE_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'GU em011_00\'s model under our path, its 4U colours on GU Kirin\'s detail',
                     3: 'GU em011_00 parts states (its model)',
                     33: 'GU em011_00_dttune + 4U em034 -> em035 differences',
                     17: 'GU em011_00u + its 4U em035 code-posted ice records (list 2)',
                     22: 'GU em011_00_4 without Kirin\'s lightning slots'}.get(k, 'converted (4U em035)')
    extra_ids = {}
    for name in EXTRA_ORDER:                     # after the fields' IDs (append only)
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + extras[name])
        extra_ids[name] = fid
    for k in [k for k in LATE_ORDER if k in own]:   # own fields after the extras (append only)
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {37: 'GU em011_00_cmdtbl (variant 1) with 4U Oroshi\'s g0 s14 / s18 / s22, g1 s45 / s73 and '
                     'g0 s1 on the Everwood (tools/ai_em011_01.py)'}[k]
    shells_em011_01.check_header(open(os.path.join(MON, 'module', 'em011_01.h'), encoding='utf-8').read(),
                                 extra_ids['shell01'])
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em011_00, its file ID)'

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
            assert fileid_entry(img, manifest[k]) in present, (k, hex(manifest[k]))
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
        p, t = new_files[fid - FILE_ID_BASE][1:] if fid >= FILE_ID_BASE else ghash[fileid_entry(img, fid)]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='em011_01 (Oroshi Kirin)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields, **{k: '0x%x' % v for k, v in extra_ids.items()},
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    sec = portdata.Section('FILE')
    sec.u32(FILE_ID_BASE, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()

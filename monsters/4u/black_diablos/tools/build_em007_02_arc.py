"""build_em007_02_arc.py : build nativeNX/arc/enemy/em007_02.arc (Black Diablos = GU Diablos variant 2, ID 0x207) + its
data file section FILE.

  build_em007_02_arc.py      build, verify, then write (paths in monsters/4u/black_diablos/):
      romfs/nativeNX/arc/enemy/em007_02.arc
      tools/em007_02_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs (em007_04, Bloodbath Diablos) and Monoblos' em007_01: the variant's own files under
enemy\\em007\\em007_02\\..., the files it shares with variant 0 under em007_00's paths and file IDs. GU's class uEm007_00
runs it (variant byte 2, notes/plan.md). 4U runs Black Diablos on Diablos' class uEm099 and files (C, 2026-11-28):
em100.arc ships 84 of em099.arc's 96 files byte for byte (motions, camera, effects, sounds, sound call), and em100's
attackdata, hitsize and bodydata equal em099's. Only his model, AI table and tuning are his own (Black Gravios' case).
  own (model: GU Diablos' recoloured, MODELS / OWN_TEX below; the rest converted from MH4U em100.arc):
      mod\\em007_02 (+ _tail) MOD + MRL    GU em007_00's (4U em100's model = em099's, C), texture paths his; the body
                                           with 4U em100's frenzy layer for the core frenzy engine (module/frenzy.c):
                                           tint Normal_to_VirusLv1 / back and the frenzy meshes (frenzy_model())
      mod\\em007_02_01_BM, _04_BM        4U em100's textures of those meshes (his frenzy eye, his rage glow)
      mod\\em007_02_BM, _wing_BM          his 4U colours on GU em007_00's albedo detail (recolour_em007_02.py)
      mod\\em007_02_BM+A, _NM_MIRROR ...  GU em007_00's specular and normal maps under his paths
      mod\\em007_02 XFS                    GU em007_00's parts states (his 4U rows = em099's, C)
      dt_tune\\em007_02_dttune             4U em100 on GU's balance: GU's retunes of 4U Diablos carried over (Monoblos'
                                           rule, dttune()), also in etd word 24, which dt_convert leaves as GU's
                                           (unconverted_blocks); GU's AI distance ranges (em099's and em100's rows are
                                           equal)
      cmd_tbl\\em007_02_cmdtbl             his 4U em100_cmd in GU's language (cmdtbl())
      hagi\\hagi_s0..s4_em007_02           carves: 4U G tables in s4, GU's filler in s0..s3 (tools/hagi_em007_02.py)
      effect\\pel\\em\\em007_02u           GU em007_00u + the frenzy aura and start records in list 2 (4U MEF em099_0,
                                           shipped in em100.arc: tools/frenzy_arc.py add_aura)
      area_link / map_info / area_select   his 4U area behaviour on the Dunes (= 4U Diablos' and Monoblos' on stage 17,
                                           C: monsters/4u/monoblos/tools/routes_em007_01.py run on his em100 data)
  shared, GU em007_00 (original paths + file IDs): motions, camera, sounds, PEL c, PSLs, shells, attack / hit / body /
      cambody data, dtbase, dtbparts, dou mou ka, area_eat, area_patrol.
Inputs besides the arcs: dump/converted/em100/dt_*/ (build.py step dt).
"""
import json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/black_diablos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, frenzy_arc, mod as modlib, mrl, portdata, tex
import ai4u

NAME = 'black_diablos'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em100.arc')
SRC_4U_DIABLOS = os.path.join(ROOT, 'dump/4u/romfs/data/em099.arc')
GU_ARC = '/nativeNX/arc/enemy/em007_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em007_02.arc')
OUT_JSON = os.path.join(HERE, 'em007_02_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E)
EMC_TYPE = 0x3AABBA02
P4 = 'enemy\\em100\\'            # 4U Black Diablos' own paths
P0 = 'enemy\\em007\\em007_00\\'  # GU variant 0
P = 'enemy\\em007\\em007_02\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 37, 40, 42, 43, 46, 47, 48, 49, 50, 17]
AREA_FIELDS = {40: 'area_link', 42: 'map_info', 43: 'area_select'}     # his 4U area behaviour (routes, see above)
DT_DIR = os.path.join(ROOT, 'dump/converted/em100')            # build.py step dt
MODELS = (('em007_00', 'em007_02', 0), ('em007_00_tail', 'em007_02_tail', 1))  # GU Diablos' model, ours, field
# His look (the user, 2026-11-29, after "wie eingeölt" twice and the blurred 4U body: "könnte man die normalen Texturen
# aus MHGU nehmen und schwarz färben?"; answer yes, the user: "Yes, do it"). In 4U Black Diablos IS Diablos' model with
# recoloured albedo maps (C: every em100 mesh has an em099 twin with the same positions, UVs and normals; em100's normal
# maps are em099's RGB). So he is built as Capcom built him, on GU's Diablos: GU em007_00's MOD, MRL (lighting, normal
# and specular maps, GU's eye) and XFS, with its two albedo maps given his 4U colours (his own 4U maps carried per
# triangle, GU's detail kept: tools/recolour_em007_02.py, tools/recolour_gu.py) under his own paths. GU's model has no 4U frenzy look (groups 50 / 51, hidden anyway),
# so his 4U rage glow material (m02_add, em100_04_BM, only in group 50) has no mesh left. DEVIATION from his 4U
# textures (resolution, GU's painted detail, GU's gloss) by the user's wish; his colours stay 4U's.
# His 4U visibility rows (emd +0x88, tools/emdata4u.py part_rows) are 4U em099's (C, asserted in parts_xfs): horn 102 / 2
# (part 6 rank 1) and 103 / 3 (rank 2), back 104 / 6 (part 0 rank 1), eyelid 1, tail 101 / 4, eye 5, frenzy look 50 / 51.
# GU em007_00's states name the same group numbers on GU's model, which has no 50 / 51 (GU has no frenzy; his body
# gains em100's two group-50 frenzy meshes, frenzy_model()). GU's slot 132
# switches the states for variants 0 / 4 only: the module gives variant 2 variant 0's branch (module/em007_02_alias.c).
HIDDEN_GROUPS = (50, 51)
PEL_U = 'effect\\pel\\em\\em007_02u'    # his own PEL u (field 17): GU em007_00u + the frenzy aura records
OWN_TEX = ('em007_00_BM', 'em007_00_BM+A', 'em007_00_NM_MIRROR', 'em007_00_wing_BM', 'em007_00_wing_NM_MIRROR',
           'em007_00_wing_NM_MIRROR+A')    # GU em007_00's model textures: each under his path (P), the BMs recoloured


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets every non-model, non-AI, non-tuning file stay GU Diablos': em100.arc's other files equal
    em099.arc's, and the 4U attack / hit / body data of em099 and em100 are equal"""
    _, s99 = arcpack.read(open(SRC_4U_DIABLOS, 'rb').read())
    g99 = {(p, t): d for p, t, d in s99}
    own = sorted({p for p, t in S if p.startswith(P4)})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4)]
    assert shared and all(g99.get(k) == d for k, d in shared), 'em100.arc no longer ships em099.arc\'s files'
    d99, d100 = emdata4u.load_4u('em099'), emdata4u.load_4u('em100')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9))):
        assert conv(d99) == conv(d100), name + ' of em099 and em100 differ: convert it too'
    notes.append('4U em100.arc: %d files = em099.arc\'s (motions, camera, effects, sounds, sound call), own: %s; '
                 'attackdata / hitsize / bodydata / cambodydata = em099\'s' % (len(shared), own))


def frenzy_model(rom, notes):
    """{(path, type): data}: GU em007_00's body MOD / MRL with 4U em100's frenzy layer and the textures it adds, under
    GU's paths. tools/frenzy_arc.py build (the frenzy package's code for GU Diablos) run on his 4U em instead of em099:
    em100's frenzy tint entries and frenzy mesh textures are his own colours (C: they differ from em099's), his MEF
    is em099_0 (shipped in em100.arc)"""
    frenzy_arc.SPECIES['em007_00'], frenzy_arc.EFFECT_FAMILY[100] = 100, 99
    data, fnotes = frenzy_arc.build('em007_00')
    notes += ['frenzy model: ' + n for n in fnotes if not n.startswith('aura')]
    stem, gu = P0 + 'mod\\em007_00', {(p, t) for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]}
    return {(p, t): d for p, t, d in arcpack.read(data)[1]
            if (p, t) in ((stem, T['MOD']), (stem, T['MRL'])) or (t == T['TEX'] and p.startswith(P0) and (p, t) not in gu)}


def gu_model(G, rom, notes, frenzy_tex=()):
    """GU em007_00's model files under his paths (P): MOD and MRL of the body and tail, their textures, the albedo maps
    recoloured (OWN_TEX above), plus frenzy_tex (frenzy_model's textures). The MRLs name textures by path; ours swap
    em007_00 for em007_02 (same length)."""
    import recolour_em007_02 as rec
    out = []
    for src_name, dst_name, field in MODELS:
        for ty in ('MRL', 'MOD'):
            d = G[(P0 + 'mod\\' + src_name, T[ty])]
            if ty == 'MRL':
                r = mrl.read(d)
                assert {p.split('\\')[-1] for th, p in r['textures'] if p} <= set(OWN_TEX + frenzy_tex), \
                    ('GU em007_00 %s names other textures' % src_name, r['textures'])
                d = d.replace((P0 + 'mod\\em007_00_').encode('ascii'), (P + 'mod\\em007_02_').encode('ascii'))
                assert b'em007_00' not in d, src_name
                assert [p for th, p in mrl.read(d)['textures']] == [
                    p.replace('em007_00', 'em007_02') for th, p in r['textures']], src_name
            else:
                assert b'em007_00' not in d, (src_name, 'a GU MOD names a path')
            out.append((P + 'mod\\' + dst_name, T[ty], d))
    recoloured = rec.build(rom, notes)
    for name in OWN_TEX + frenzy_tex:
        d = G[(P0 + 'mod\\' + name, T['TEX'])]
        if name in recoloured:
            h = tex.parse(d)
            d = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
            assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        out.append((P + 'mod\\' + name.replace('em007_00', 'em007_02'), T['TEX'], d))
    # GU's arc order, TEX -> MRL -> MOD (a model fetches its MRL and textures by path while it loads): textures placed
    # after the MRL left him white in game (the user's screenshot 2026-11-29, 0.2.3); keep em007_00's own entry order
    order = [P + 'mod\\' + n.replace('em007_00', 'em007_02') + '|%x' % T['TEX'] for n in frenzy_tex]
    order += [p.replace(P0, P).replace('em007_00', 'em007_02') + '|%x' % t for p, t, _ in
              arcpack.read(rom.read(GU_ARC))[1] if p.startswith(P0 + 'mod\\') and t in (T['TEX'], T['MRL'], T['MOD'])]
    out.sort(key=lambda e: order.index(e[0] + '|%x' % e[1]))
    kinds = [t for _, t, _ in out]
    assert kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX']), 'textures must come first'
    notes.append('model: GU em007_00 body + tail MOD / MRL / textures under em007_02 paths (GU\'s entry order), albedo '
                 'maps %s recoloured' % sorted(recoloured))
    return out


def parts_xfs(gu_xfs, groups, notes):
    """GU em007_00's parts states (rMonsterPartsManager XFS) for his mesh groups: his 4U visibility rows are em099's
    (asserted), and GU's states name the same group numbers (GU's model = em099's groups minus 50 / 51)"""
    assert emdata4u.part_rows(emdata4u.load_4u('em100')['emd']) == emdata4u.part_rows(emdata4u.load_4u('em099')['emd']), \
        '4U em100 visibility rows differ from em099\'s: build his own states (Monoblos\' PART_STATES)'
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st} - set(HIDDEN_GROUPS))
    assert not unnamed, 'model groups without a GU state: %s' % unnamed
    kept[0] += [(g, 0) for g in HIDDEN_GROUPS if g in groups]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    dropped = sorted({g for st in states for g, _ in st} - set(groups))
    notes.append('parts states: %d (GU layout), groups dropped (not in his model): %s, hidden at spawn: %s' % (
        len(kept), dropped, [g for g in HIDDEN_GROUPS if g in groups]))
    return bytes(head) + data


# GU's retunes of 4U Diablos in the dttune (C, Monoblos' study 2026-11-05: GU em007_00's file vs tools/dt_convert.py of
# 4U em099 on it with GU's ranges differ at exactly these 10 bytes): quantities (offset: struct format) and part-table
# codes (the 24-byte records of 4U etd word 29 at +0x3ac, records 0..2: 4U Diablos (4, 0), GU (22, 2)).
RETUNE_QTY = {0x38: '<H',        # base HP: GU 4500, 4U Diablos 4300
              0x370: '<H',       # GU 100, 4U Diablos 120 (role G)
              0x5ec: '<f'}       # GU 680.0, 4U Diablos 780.0 (role G)
RETUNE_CODE = (0x3ac, 0x3c4, 0x3dc)
RANGE_WORDS = (10, 11)           # 4U etd AI distance range rows / offsets (tools/dt_convert.py RANGES)
# dttune blocks tools/dt_convert.py does not convert (it only gates them): both conversions carry GU's bytes there, so
# RETUNE_QTY cannot see them (C, the balance helpers 2026-11-29: a raw diff of 4U em099 / em100 etd). Word 24 (u16 150
# + 5 pairs of u8, GU 0xbeecc, role G) differs in its last 4 bytes; words 16 (tired time) and 26 (trap times) are equal
# in em099 and em100 (asserted: GU's Diablos values are right for him). Black Gravios' UNCONV_AT rule.
UNCONV_AT = {24: 0x380}
UNCONV_SAME = (16, 26)


def range_rows(em):
    """4U AI distance range rows of em (etd word 10 up to its all -1 row) + its word 11 offsets (None when absent)"""
    import dt_convert
    u = emdata4u.load_4u(em)['etd']
    p, q = (dt_convert.block_at(u, 'etd', w) for w in RANGE_WORDS)
    rows = []
    while struct.unpack_from('<4f', u, p) != (-1.0,) * 4:
        rows.append(u[p:p + 16]); p += 16
    return b''.join(rows), (u[q:q + 12 * len(rows)] if q is not None else None)


def dttune(gu, c99, c100, notes):
    """his dttune on GU's balance (Monoblos' dttune_gu; the user's rule for Monoblos: "adapted to MHGU so it is fair"):
    4U em100's conversion, and where GU retuned 4U Diablos a quantity = his 4U value x GU / 4U Diablos and a code = GU's.
    Both conversions keep GU's AI distance ranges (--keep-ranges): his 4U rows are em099's (asserted), which GU replaced
    by its own for Diablos."""
    assert range_rows('em099') == range_rows('em100'), '4U range rows of em099 and em100 differ: port his (dttune_ai)'
    assert len(gu) == len(c99) == len(c100), 'dttune sizes differ: convert both with --keep-ranges'
    retuned = {i for i in range(len(gu)) if gu[i] != c99[i]}
    covered, out = set(), bytearray(c100)
    for o, f in RETUNE_QTY.items():
        n = struct.calcsize(f)
        covered |= set(range(o, o + n))
        g, d, m = (struct.unpack_from(f, x, o)[0] for x in (gu, c99, c100))
        v = m * g / d
        struct.pack_into(f, out, o, int(v + 0.5) if f != '<f' else v)
        notes.append('dttune +%#x: his 4U %s x GU %s / 4U Diablos %s = %s' % (o, m, g, d, struct.unpack_from(f, out, o)[0]))
    for o in RETUNE_CODE:
        covered |= {o, o + 1}
        notes.append('dttune +%#x part record (type, sub): GU %s (4U Diablos %s, his 4U %s)' % (
            o, tuple(gu[o:o + 2]), tuple(c99[o:o + 2]), tuple(c100[o:o + 2])))
        out[o:o + 2] = gu[o:o + 2]
    assert retuned <= covered, 'GU retunes not covered by the rule: %s' % sorted(hex(i) for i in retuned - covered)
    his = sorted(i for i in range(len(gu)) if c100[i] != c99[i])
    unconverted_blocks(out, notes)
    notes.append('dttune: 4U em100 + GU\'s retunes (%d bytes) on GU\'s balance; his 4U values differ from 4U Diablos\' '
                 'at %d bytes %s; %d of %d bytes differ from GU\'s' % (len(retuned), len(his), [hex(i) for i in his],
                                                                       sum(a != b for a, b in zip(out, gu)), len(out)))
    return bytes(out)


def unconverted_blocks(out, notes):
    """his 4U values in the dttune blocks dt_convert does not convert (UNCONV_AT), on GU's balance (Black Gravios' rule):
    a byte GU kept from 4U em099 takes em100's, a GU-retuned byte is scaled by em100 / em099 (rounded)"""
    import dt_convert
    d99, d100 = emdata4u.load_4u('em099')['etd'], emdata4u.load_4u('em100')['etd']
    for w in UNCONV_SAME:                    # equal blocks (word 26: its 4 sub-blocks too)
        p = dt_convert.block_at(d99, 'etd', w)
        assert p == dt_convert.block_at(d100, 'etd', w) and d99[p:p + 16] == d100[p:p + 16], ('etd word %d differs' % w)
        if w == 26:
            for q in struct.unpack_from('<4I', d99, p):
                assert d99[q:q + 8] == d100[q:q + 8], ('etd word 26 sub-block %#x differs' % q)
    for w, at in UNCONV_AT.items():
        p = dt_convert.block_at(d99, 'etd', w)
        assert p == dt_convert.block_at(d100, 'etd', w)
        a, b, g = d99[p:p + 12], d100[p:p + 12], out[at:at + 12]
        assert g[:2] == a[:2] == b[:2], ('etd word %d header' % w, g.hex(), a.hex())
        for i in range(2, 12):
            out[at + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        notes.append('dttune +%#x (4U etd word %d, not converted by dt_convert): %s -> %s (%d bytes his 4U, %d scaled '
                     'from GU\'s retune)' % (at, w, bytes(g).hex(' '), out[at:at + 12].hex(' '),
                                            sum(g[i] == a[i] != b[i] for i in range(2, 12)),
                                            sum(g[i] != a[i] and a[i] != b[i] for i in range(2, 12))))


# ---- AI table (notes/plan.md "Phase 1", AI table). His 4U em100_cmd is its own file (no op-0x46 block for em 100 is
# needed, em_only keeps any it has). GU's interpreter reads 4U tables; GU's language replaces 4U's where the engine
# needs it (Tidal Najarala's / Black Gravios' rule): EMC_GU = the area step g0 s0 (`14 0c` -> `9e 00 00`), the area move
# g0 s1 (`94 95`), the patrol g0 s2 (`96 97 4e`) and g20 s0, each GU's variant-2 body (GU's op-0x92 switch has cases 0
# and 4 only); g1 s12 keeps his body with GU's stage numbers (STAGE_CASE: 4U 13 = the Everwood -> 250, GU's own choice
# in its s12; 17 / 18 Dunes -> 5); group 16 = GU's (empty: 4U's rest group, which GU never selects; his 1/20 / 1/23, which
# GU's dispatcher ends at once, sit only there); group 7 = `a6 ff` per GU entry (4U em100 has no group 7; GU's holds
# GU-only moves 7/95 7/103 7/200 ...: who picks the group is open, the module's log names `script g7`); GU's extra
# entries appended (GU's class picks group-1 scripts by number, area_act_tbl 121..127 for Diablos' index 114, which ours
# shares). His natives keep their numbers: GU's dispatch keeps 4U uEm099's (C, notes/plan.md), 2/17 (his charge dive,
# which GU's dispatcher ends) runs his ported handler (module/em007_02_moves.c).
EMC_GU = {(0, 0), (0, 1), (0, 2), (20, 0)}
EMC_GU_GROUPS = (16,)
EMC_EMPTY_GROUPS = (7,)
EMC_EMPTY = b'\xa6\xff'           # GU's own empty script (op 0xa6 = no-op)
STAGE_CASE = {13: 0xfa, 17: 5, 18: 5}
STAGE_SCRIPTS = {(1, 12)}
EMC_4U_ONLY = {0x03, 0x06, 0x07, 0x22, 0x2a, 0x36, 0x40, 0x41, 0x46, 0x49, 0x4a, 0x4d, 0x63, 0x8b, 0x91, 0x92}
GU_ENDS = {(1, 20), (1, 23)}      # 4U actions GU's dispatcher ends at once (0xca10c): only in his rest group 16
PORTED = {(2, 17)}                # 4U actions GU's dispatcher ends at once that the module runs for him
BD_STAGES = [(17, 5), (18, 248)]  # his quests: the Dunes (4U 17 = GU 5), the night Dunes (18 = 248) (arrival_check)
# his 4U actions no reachable script of ours starts (arrival_check), found by this check (Nachtrag 6). BUILT in the
# core (Nachtrag 9): module/frenzy.c frenzy_think asks 4U's 0x94b848 at GU's think choice 0x82a9c, the next pick becomes
# the core's frenzy start (1, ACT_START), whose chains are g16 s0's (CASE 0 = first, s_em099_first; ELSE = later,
# s_em099_later), played by frenzy_act before his class (so GU's dispatcher ending 1/20 / 1/23 does not matter):
BD_GAP_4U = {(1, 20): 'BUILT (core): 4U g16 s0 CASE 0, first frenzy start (frenzy.c frenzy_think + ACT_START)',
             (1, 23): 'BUILT (core): 4U g16 s0 ELSE, later frenzy start (the same)'}


AAT_PATH = 'enemy\\area_act_tbl\\enemy'


def aat_scripts(rom, index):
    """the group-1 scripts resident area_act_tbl names for registry index `index` (44-byte entries after a 12-byte
    header, script per kind at +0..+31, 0 = none; Monoblos' reader)"""
    _, ents = arcpack.read(rom.read('/nativeNX/loc/arc/resident.arc'))
    d = [x for p, t, x in ents if p == AAT_PATH]
    assert len(d) == 1 and len(d[0]) == 12 + 137 * 44, 'area_act_tbl layout changed'
    e = d[0][12 + 44 * index:12 + 44 * index + 44]
    return sorted({b for b in e[:32] if b})


def reach(groups, roots, lens):
    """the (group, script) pairs reached from roots by `14 nn` calls (group 1) and `20 nn` gotos (group 0)"""
    seen, todo = set(), list(roots)
    while todo:
        gi, k = todo.pop()
        if (gi, k) in seen: continue
        seen.add((gi, k))
        for t in emc.tokens(groups[gi][k], lens):
            if t[0] == 0x14: todo.append((1, t[1]))
            if t[0] == 0x20 and gi == 0: todo.append((0, t[1]))
    return seen


def stage_cases(s, lens):
    """4U `2a 01 NN` stage cases of a kept script -> GU's numbers"""
    out = []
    for t in emc.tokens(s, lens):
        if t[0] == 0x2a and t[1] == 1:
            assert t[2] in STAGE_CASE, ('4U stage case without a GU number', t.hex())
            t = bytes([0x2a, 1, STAGE_CASE[t[2]]])
        out.append(t)
    return b''.join(out)


def cmdtbl(d4, gu, img, aat, notes):
    """4U em100_cmd in GU's language (see above) -> EMC bytes; aat = the group-1 scripts GU's class picks by number"""
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    ver, u4 = emc.parse(d4)
    _, g = emc.parse(gu)
    assert len(u4) == 23 and len(g) == 21 and not u4[21] and not u4[22], 'EMC group layout changed'
    gv = [[emc.em_only(x, 2, lens, 0x92) for x in gr] for gr in g]
    ops = lambda s: {t[0] for t in emc.tokens(s, lens)}
    nat = lambda s: {(t[1], t[2]) for t in emc.tokens(s, lens) if t[0] == 0 and len(t) == 3}
    out, his = [], []
    for gi in range(21):
        if gi in EMC_GU_GROUPS:
            out.append(list(gv[gi])); continue
        if gi in EMC_EMPTY_GROUPS:
            assert not u4[gi], ('his group %d is not empty' % gi)
            out.append([EMC_EMPTY] * len(g[gi])); continue
        scripts = []
        for k, s in enumerate(u4[gi]):
            if (gi, k) in EMC_GU:
                scripts.append(gv[gi][k]); continue
            mine = emc.em_only(s, 100, lens)
            if (gi, k) in STAGE_SCRIPTS:
                mine = stage_cases(mine, lens)
                assert ops(mine) <= ops(gv[gi][k]) | {0x00}, ('ops GU\'s own version lacks', gi, k)
            else:
                assert not ops(mine) & EMC_4U_ONLY, ('4U-only op left', gi, k, sorted(ops(mine) & EMC_4U_ONLY))
            scripts.append(mine)
            his.append((gi, k))
        assert len(scripts) <= len(g[gi]), gi
        out.append(scripts + gv[gi][len(scripts):])
    assert [len(x) for x in out] == [len(x) for x in g], 'our table must carry every GU entry number'
    # what his natives need
    used = set().union(*[nat(out[gi][k]) for gi, k in his])
    assert not used & GU_ENDS, ('his scripts name actions GU ends at once', sorted(used & GU_ENDS))
    assert PORTED <= used, 'PORTED names an action his table no longer starts'
    # scripts the GU-taken / appended ones call stay GU's where GU has its own
    gu_made = sorted(EMC_GU) + [(gi, k) for gi in range(21) if gi not in EMC_GU_GROUPS + EMC_EMPTY_GROUPS
                                for k in range(len(u4[gi]), len(g[gi]))]
    gotos = {t[1] for k in range(len(out[0])) for t in emc.tokens(out[0][k], lens) if t[0] == 0x20}
    calls = {t[1] for gr in out for s in gr for t in emc.tokens(s, lens) if t[0] == 0x14}
    assert max(gotos) < len(out[0]) and max(calls) < len(out[1]), 'a goto / call past the table'
    # the scripts that can run: every think starts in g0 s0 (4U setThink(0, 0) 0x936120 / 0x946138; the other selectors
    # by its gotos), the engine's event groups 2..20 (4U 0x945e60's setThink calls) and the area_act_tbl scripts; a
    # GU-made one among them must call GU's version of each script (its calls: same bytes in both tables)
    assert aat and all(len(u4[1]) <= k < len(g[1]) for k in aat), ('area_act_tbl scripts inside his range', aat)
    roots = [(0, 0)] + [(gi, k) for gi in range(2, 21) for k in range(len(out[gi]))] + [(1, k) for k in aat]
    live = reach(out, roots, lens)
    loose = sorted({(gi, k, t[1]) for gi, k in gu_made if (gi, k) in live for t in emc.tokens(out[gi][k], lens)
                    if t[0] == 0x14 and out[1][t[1]] != gv[1][t[1]]})
    assert not loose, ('a GU script that can run calls a script of his that differs from GU\'s', loose)
    dead = sorted({(gi, k) for gi, k in gu_made if (gi, k) not in live and len(out[gi][k]) > 2})
    notes.append('AI table: 4U em100_cmd; GU\'s %s; GU\'s group %s; group %s empty (%s); %s with GU stage numbers; GU '
                 'extra entries appended (%s); area_act_tbl scripts %s; GU scripts no root reaches: %d (g0 s25 s26, ...)' % (
                     sorted(EMC_GU), list(EMC_GU_GROUPS), list(EMC_EMPTY_GROUPS), EMC_EMPTY.hex(' '),
                     sorted(STAGE_SCRIPTS), ['g%d s%d..s%d' % (gi, len(u4[gi]), len(g[gi]) - 1) for gi in range(21)
                                             if gi not in EMC_GU_GROUPS + EMC_EMPTY_GROUPS and len(g[gi]) > len(u4[gi])],
                     aat, len(dead)))
    notes.append('AI table: his scripts no root reaches (4U picks them through its route ops 0x36 / 0x4d, which GU\'s '
                 'engine area moves replace): %s' % ['g%d s%d' % x for x in his if x not in live and len(out[x[0]][x[1]]) > 2])
    notes.append('AI table natives (his scripts, GU = 4U numbers): %s; ported in the module: %s' % (
        ' '.join('%d/%d' % k for k in sorted(used)), sorted(PORTED)))
    arrival_check(u4, out, aat, lens, notes)
    return emc.build(out, ver)


def arrival_check(u4, out, aat, lens, notes):
    """Nachtrag 6 (2026-12-16, C): his 4U arrival is GU's already, asserted. 4U's think starts g20 s0 at each arrival
    (0x918a30 sets event bit 16; 0x94f7f0 -> 0x93d584(this, 20, 0, 0)); his is `0c CASE 4 -> 6/45 7/15, 88` (surface
    when burrowed). GU's engine surfaces a type-9 mover by area kind 5 (0x96374 case 64) before the think returns to
    g20, and the Diablos record's kind 5 is g1 s126 = `6/45 7/15` (his numbers = GU's here, natives above); GU's g20
    s0 (`88 a0 a1`, EMC_GU) then waits as 4U's `88` does. Arriving not burrowed, 4U's body does nothing: GU's walk-in
    is the engine's (the AR4U entry stands him at 4U's point). Reachability of every 4U action: ai4u.check_reach on the
    Black Diablos quests' stages, kind 5 among the engine's roots."""
    body = ai4u.hexes(emc.em_only(u4[20][0], 100, lens), lens)
    assert body == ['0c00', '0c0104', '00062d', '00070f', '0c02', '0cff', '88', 'ff'], ('4U g20 s0 changed', body)
    k5 = ai4u.aat_kinds(ALLOC['donor_index'])
    import routes_hm
    rec = routes_hm._MOVE[1][12 + 44 * ALLOC['donor_index']:][:44]
    assert ai4u.hexes(out[1][rec[5]], lens) == ['00062d', '00070f', 'ff'], ('GU kind 5 changed', rec[5])
    notes.append('AI table: 4U arrival g20 s0 = %s; GU area kind 5 = g1 s%d `6/45 7/15` plays the same on a burrowed '
                 'arrival (asserted, Nachtrag 6); kinds %s' % (' '.join(body), rec[5], k5))
    m4 = [[emc.em_only(s, 100, lens) for s in gr] for gr in u4[:21]]
    ai4u.check_reach(m4, out, lens, BD_STAGES, sorted(set(aat) | set(k5)), BD_GAP_4U, notes, label='Black Diablos')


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
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em007_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    fz = frenzy_model(rom, notes)
    G.update(fz)
    ents += gu_model(G, rom, notes, tuple(sorted(p.split('\\')[-1] for p, t in fz if t == T['TEX'])))
    for src_name, dst_name, field in MODELS:
        own[field] = (P + 'mod\\' + dst_name, T['MOD'])
    m4 = modlib.parse(G[(P0 + 'mod\\em007_00', T['MOD'])])
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em007_02', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em007_02', T['XFS'])
    typ = ghash[fileid_entry(img, gman[33])][1]
    conv = lambda d: open(os.path.join(DT_DIR, d, 'dttune.bin'), 'rb').read()
    ents.append(('enemy\\dt_tune\\em007_02_dttune', typ,
                 dttune(gfile(33), conv('dt_em099_gu_ranges'), conv('dt_em100_gu_ranges'), notes)))
    own[33] = ('enemy\\dt_tune\\em007_02_dttune', typ)
    dtb = open(os.path.join(DT_DIR, 'dt_em100_gu_ranges', 'dtbase.bin'), 'rb').read()
    assert dtb == gfile(32), 'dtbase of 4U em100 differs from GU em007_00\'s: own it'
    gu_cmd = [d for p, t, d in gents if p == 'enemy\\cmd_tbl\\em007_00_cmdtbl' and t == EMC_TYPE]
    assert len(gu_cmd) == 1 and fileid_entry(img, gman[37]) == (phash('enemy\\cmd_tbl\\em007_00_cmdtbl'), EMC_TYPE)
    aat = aat_scripts(rom, ALLOC['donor_index'])
    ents.append(('enemy\\cmd_tbl\\em007_02_cmdtbl', EMC_TYPE, cmdtbl(S[(P4 + 'data\\em100_cmd', EMC_TYPE)], gu_cmd[0],
                                                                    img, aat, notes)))
    own[37] = ('enemy\\cmd_tbl\\em007_02_cmdtbl', EMC_TYPE)
    sys.path.insert(0, HERE)
    sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'monoblos', 'tools'))
    import routes_em007_01 as routes     # 4U area behaviour on the Dunes: his em100 data (= em099's on stage 17, C)
    routes.EM4U = 'em100'
    plan = routes.plan(S[(P4 + 'data\\em100_cmd', EMC_TYPE)])
    for k, kind in AREA_FIELDS.items():
        typ = ghash[fileid_entry(img, gman[k])][1]
        build_file = {'area_link': routes.area_link_file, 'map_info': routes.map_info_file,
                      'area_select': routes.area_select_file}[kind]
        ents.append(('enemy\\%s\\em007_02' % kind, typ, build_file(gfile(k), plan, notes)))
        own[k] = ('enemy\\%s\\em007_02' % kind, typ)
    import hagi_em007_02                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em007_02.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em007_02' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em100 G tables in hagi s4 (tools/hagi_em007_02.py)')
    typ = ghash[fileid_entry(img, gman[17])][1]
    assert ghash[fileid_entry(img, gman[17])][0] == 'effect\\pel\\em\\em007_00u', 'GU em007_00 field 17 is not its PEL u'
    ents.append((PEL_U, typ, gfile(17)))         # the aura goes in below (add_aura)
    own[17] = (PEL_U, typ)

    # ---- the shared GU em007_00 files: everything but what ours replace and em007_00's model (MOD, MRL, textures)
    replaced = {ghash[fileid_entry(img, gman[k])] for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod\\')}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    ents += kept
    notes.append('shared from em007_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # the frenzy aura and start effects (module/frenzy.c) in his own PEL u, after the shared files: add_aura ships only
    # the aura files the arc lacks
    ents, aura_notes = frenzy_arc.add_aura('em007_02', 99, SRC_4U, ents)
    notes += aura_notes

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em007_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em007_00 model, albedo in his 4U colours' if k in (0, 1) else \
                    'GU em007_00 parts states' if k == 3 else \
                    'GU em007_00u + the 4U frenzy aura records' if k == 17 else 'converted (4U em100)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em007_00, its file ID)'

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
    json.dump(dict(monster='em007_02 (Black Diablos)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    # FILE section: the registry manifest of its index and the (path hash, type) of each of our file IDs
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

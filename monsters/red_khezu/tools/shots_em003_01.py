"""shots_em003_01.py : the data of Red Khezu's own 4U shots for build_em003_01_arc.py (notes/shots.md): his PEL u (GU
em003_00u + the code-posted effects of his shells) and the shell family his module's shells arm their hits from
(module/em003_01_shots.c). C = read in code / data, S = strong, G = guess.

The shots (4U v1.1, C; notes/shots.md has the addresses): 7/75 and 7/83 (GU d1d200 / d1ef4c, which keep the aim but post
nothing) fire uShell012 subtype 23 / 22: a ball on 4U's ballistic aim (flight effect em036_009 element mask 2, hit
record 22, life 180, start sound 209, impact sound 210). On any map hit it leaves uShell018 subtype 1 / 0: an
electric field there (em036_011, hit record 0, 78 / 180 frames, sound 230 every 75 frames from frame 60),
which at its end plays 230 on Red and posts uShell003 subtype 79 / 33: the blast (em036_018 at scale 1.2 / 1.0, hit
record 79 / 33, window 25). GU's Khezu has none of these (C: no HDS entry of em003_00's families converts uShell012 22,
uShell018 0 or uShell003 33 / 79; em003_00.arc has no em003_00_011 / _018 EFL), so the module brings the three shells
as its own classes (the G-rank Crimson Fatalis pattern: module/shell.c) and this file their data:
  - the family shell\\em\\em003_01_shell01\\em003_01_01: GU em003_00_shell01 (row 102 of the shell table, param class
    EmBase01 = the core request's) under his path by same-length renames (the family path, the def's PEL path), its
    HDS / HTS rebuilt from the 4U records (Stygian Zinogre's hds_rule / hts_rule, the em089 rule checked on GU's own
    families there). The kind files stay GU's bytes: the module's classes read only the hit data.
  - PEL u effect\\pel\\em\\em003_01u = GU em003_00u (lists 0 / 1 as they are: GU's PSLs and his bank-2 PSL name
    them) + list 2 = GU's records + CODE_FX (his field and blast, converted from 4U by tools/efl4u2gu.py). The ball's
    flight effect is GU's own list-2 record 32 = em003_00_009 element mask 2 (S: Capcom's conversion of em036_009,
    which keeps 4U's two element sets as masks 1 / 2; GU's own Khezu shell13 kinds 6..11 post it), kept in the copy.

His uShell001 shots (phase 3, C; notes/shots.md has the addresses):
  - 7/76 (GU d17010, which dropped 4U's frame-85 post) fires uShell001 kind 80 (7/60, never started: 79, equal in every
    table): the same electric ball as 7/75's (em036_009 element mask 2, life 180, start sound 209, impact sound 210),
    which leaves the same field uShell018 1 (79: 0) on any map hit (0xc4e91c), hit record 73. The module's class
    uShellRk001 (em003_01_shots.c) arms it from HDS entry 4 of the shell01 family above (SHELL_HDS).
  - 7/65 (GU d199b4 mode 1, which skips its three posts when the mode is not 0) fires kind 18 = Khezu's 17 but for the
    hit record (17 against 16) and the code colour (bcc280 against b2b2b2); 7/86 (GU d1f3ec, which dropped the post)
    fires kind 106 = Khezu's 43 but for the gravity (-2.25 against -1.25). GU keeps 17 and 43 as kinds 0 / 1 of
    family 101 = shell\\em\\em003_00_shell00\\em003_00_00 on its own class uShellEm003_sp_00 (EmBase00 = GU's
    uShell001: its sh FUP = joint, (forward, up) speed, life, offset, gravity; its slot 83 d245d4 tests kind == 1 for
    43's ground child). His copy FAM00 (file ID EXTRA_ORDER 'shell00', em003_01_shots.c RK_SHELL00_FILE), swapped in
    by the core (module/shellswap.c) for the requests his hooks mark only: kind 0 = his 18 (HDS entry 0 with record
    17's bytes where 16 and 17 differ and GU kept 16's), kind 1 = his 106 (sh001 gravity by the tuning rule:
    -2.25 x GU's -1.75 / 4U's -1.25 = -3.15), every other file GU's bytes under his paths, on his PEL u. His colour
    sits in his copies of the EFLs his PEL u's records 90 / 92 / 93 (GU's kind-0 flight / ground / wall records)
    and 290 (the mouth drool) name (DROOL_EFL); the ids stay GU's: GU's PTS u ties the kind's sounds 208 / 202 to
    them, so new ids would play silent.
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu
# Stygian Zinogre's 4U shell record rules and 4U EFL lookup, as G-rank Crimson Fatalis reuses them
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'stygian_zinogre', 'tools'))
from build_em057_01_arc import hds_rule, hts_rule, rec_4u, vol_4u, efl_4u, gu_world_tail   # noqa: E402

CODE_4U = os.path.join(ROOT, 'dump', 'exefs_v11', 'code.bin')      # MH4U v1.1 code, loaded at 0x100000
CODE_4U_BASE = 0x100000
SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em037.arc')
MEF_OWN = 'effect\\mef\\em\\em037_1'
T_PEL, T_HDS, T_HTS, T_SHELL, T_FUP = 0x5A525C16, 0x4EB68CEE, 0x5653C1B0, 0x4AA69872, 0x496F8F22
SHELL_SRC = 'shell\\em\\em003_00_shell01\\em003_00_01'
SHELL_DST = 'shell\\em\\em003_01_shell01\\em003_01_01'
PEL_GU = 'effect\\pel\\em\\em003_00u'
PEL_U = 'effect\\pel\\em\\em003_01u'
PEL_FIELD = 17                                   # manifest field of PEL u
# 4U shell attack data (C): (40-B records, volume pointer table); record byte 0x19 = volume
U012 = (0x1028958, 0x1028904)    # uShell012 init 0xc61a84: 0x9ab120(this, 0x1028904 + 84, 0x1028904, 0x10290b0[sub])
U018 = (0x102c368, 0x102c330)    # uShell018 init 0xc725c0: 0x9ab120(this, 0x102c330 + 56, 0x102c330, 0x102c390[sub])
U003 = (0x101f230, 0x101efbc)    # uShell003 init 0xc54530: 0x9ab120(this, 0x101efbc + 628, .., subtype)
U001 = (0x1019f30, 0x1019e50)    # uShell001 init 0xc4d814: 0x9ab120(this, 0x1019e50 + 224, 0x1019e50, 0x101ae30[kind])
U001_RECT = 0x101ae30            # uShell001 kind -> record (u32)
# HDS entries in the module's order (em003_01_shots.c RK_HDS_*), byte 0x19 = the HTS group of the same index
SHELL_HDS = [('ball (uShell012 22 / 23, record 22)', U012, 22), ('field (uShell018 0 / 1, record 0)', U018, 0),
             ('blast (uShell003 33)', U003, 33), ('blast (uShell003 79)', U003, 79),
             ('ball (uShell001 79 / 80, record 73)', U001, 73)]
# his copy of GU family 101 (docstring "His uShell001 shots"); GU kind -> his 4U kind, GU's 4U kind
FAM00_SRC = 'shell\\em\\em003_00_shell00\\em003_00_00'
FAM00_DST = 'shell\\em\\em003_01_shell00\\em003_01_00'
FAM00_KINDS = {0: (18, 17), 1: (106, 43)}
# 4U per-kind tables of uShell001 (C; bss ones emulated from the static init 0xd34794 in phase 2, scratch u001k.py):
# kind 18's code colour 0x10ba3fc[18] (bss) against Khezu's 17; GU's records 90 / 92 / 93 carry 17's (asserted)
COLOUR_17, COLOUR_18 = bytes((0xb2, 0xb2, 0xb2, 0xff)), bytes((0xbc, 0xc2, 0x80, 0xff))
COLOUR_FX = (90, 92, 93)         # GU em003_00u list 2: em003_00_016 (flight), em003_00_015 masks 1 / 2 (ground, wall)
# 4U 0x7fdacc(this, mode) after each 7/1 / 7/65 post: the muzzle effect (47, 3) = em036_003 on the owner, colour
# b2b2b2 (mode 0) / bcc280 (mode 1) (0x7fdbb4 / 0x7fdbfc, C); its only callers are 0x7f457c's three posts (C). GU's
# twin: em003_00u list-1 record 290 = em003_00_003 on joint 3 with b2b2b2, switch off (C), posted from a PSL (S)
COLOUR_FX1 = (290,)
# His drool in 7/65 (the user's test 1, 2026-11-30: "on the ceiling saliva runs out of him, that looks weird, and on the
# ground it is not shown right either, it lies there briefly"; notes/shots.md "His drool's colour"): 4U draws the mouth
# drool em036_003, the falling drop em036_016 and the puddle em036_015 (ground mask 1 / wall mask 2) with his code
# colour bcc280 multiplied in (C: each EFL's header block selects the code colour, 0xc48378 sets it, 0xc48274
# multiplies it into the units of colour mode 0: every unit of _003 / _016, units 1 / 3 of _015). GU draws Khezu's
# drool with its own rebuilds em003_00_003 / _016 (model units only) and _015 (3 particle + 2 model units); its PEL
# colour switch is off on 290 / 90 and an RGB lerp at 0.5 on 92 / 93, and the PEL colour reaches particle units only
# (efl4u2gu's em089 notes, S). Until test 1 his records took bcc280 in that switch: a white drop and mouth drool and
# a puddle whose particles turned half yellow and whose slime models stayed white. Now his copies of the three GU EFLs
# (DROOL_EFL, under em003_01_ paths of the same length) carry 4U's multiply by bcc280 in every unit's colour words
# and colour keys (4U 0xc48274, efl4u2gu.area_multiply; GU's units do not map one to one onto 4U's, so every unit
# takes it, S), and records 290 / 90 / 92 / 93 name them with the switch off (no second tint). GU's em003_00u and
# files stay as they are (GU's family 101 and a GU Khezu next to him keep Khezu's white drool). Record 290 is also in
# GU's PSL of motions 0x209 / 0x230, where 4U posts no drool (no MEF record of em036_003, C): GU's own addition,
# which takes his colour with it.
DROOL_EFL = {290: 'em003_00_003', 90: 'em003_00_016', 92: 'em003_00_015', 93: 'em003_00_015'}
DROOL_4U = {'em003_00_003': (3, (0,)), 'em003_00_016': (16, (0, 0, 0, 0)), 'em003_00_015': (15, (2, 0, 3, 0))}
EFL_GU = 'effect\\em\\em003\\'
# accelerations 0x10babbc[k] (bss): 43 (0, -1.25, 0), 106 (0, -2.25, 0); GU's twin of 43 (FAM00 kind 1) has -1.75
GRAVITY_43_4U, GRAVITY_106_4U = -1.25, -2.25
SH_GRAVITY = 0x14 + 4 + 12 + 12 + 4     # sh FUP (1 int, 3 floats, 2 vectors): y of vector 1 (the acceleration)
# code-posted effects (PEL list 2 after GU's records; em003_01_shots.c RK_EFX_*): (id, 4U group, element, scale, 4U post)
CODE_FX_IDS = range(4300, 4400)
CODE_FX = [
    (4300, 47, 11, 1.0, 'uShell018 0 / 1 init 0xc72504: 0xc0a2f8 (47, 11) + 0xc08060 (all elements), put at the shell '
                        'with its angles (x, y) every frame (0xc72c58): the field'),
    (4301, 47, 18, 1.0, 'uShell003 33 init 0xc5540c: 0x101dfcc[33] (47, 18, mask -1), scale 0x1021a08[33] = 1.0'),
    (4302, 47, 18, 1.2, 'uShell003 79 init 0xc5540c: 0x101dfcc[79] (47, 18, mask -1), scale 0x1021a08[79] = 1.2'),
]
BALL_FX = 32                     # GU em003_00u list 2: em003_00_009, element mask 2 (docstring)


def u32(code, a): return struct.unpack_from('<I', code, a - CODE_4U_BASE)[0]
def s32(code, a): return struct.unpack_from('<i', code, a - CODE_4U_BASE)[0]
def f32(code, a): return struct.unpack_from('<f', code, a - CODE_4U_BASE)[0]
def raw(code, a, n): return code[a - CODE_4U_BASE:a - CODE_4U_BASE + n]


def check_4u(code):
    """the 4U facts the module and this file stand on (module em003_01_shots.c, notes/shots.md)"""
    for s in (22, 23):
        assert raw(code, 0x1027488 + 8 * s, 8) == bytes((47, 9, 0, 0)) + struct.pack('<i', 2), ('flight fx', s)
        assert raw(code, 0x10278d8 + 8 * s, 2) == b'\xff\xff', ('impact fx', s)
        assert u32(code, 0x10290b0 + 4 * s) == 22 and f32(code, 0x10291c8 + 4 * s) == 180.0, ('record / life', s)
        assert raw(code, u32(code, 0xc61b44) + 8 * s, 8) == bytes((2, 255, 0, 0)) + struct.pack('<i', 209), s
        assert raw(code, 0x10278d8 + 1104 + 24 * s, 24) == (bytes((2, 0, 0, 0)) + struct.pack('<i', 210)) * 3, s
        assert raw(code, u32(code, 0xc62cf4) + 4 * s, 1) == b'\0' and raw(code, u32(code, 0xc62cf8) + 4 * s, 1) == b'\0'
        assert u32(code, 0xc63058) == 0x10283a0 and s32(code, 0x10283a0 + 12 * s + 8) == -1, ('flight sound', s)
    for s, life in ((0, 180.0), (1, 78.0)):
        assert raw(code, u32(code, 0xc72754) + 2 * s, 2) == bytes((47, 11)) and s32(code, 0x102c390 + 4 * s) == 0
        assert f32(code, 0x102c344 + 4 * s) == life, ('field life', s)
        assert raw(code, u32(code, 0xc72da4) + 12 * s, 12) == bytes((2, 0, 0, 0)) + struct.pack('<fi', 75.0, 230)
        assert raw(code, u32(code, 0xc72778) + 8 * s, 8) == bytes((0, 255, 0, 0)) + struct.pack('<i', -1), s
    assert f32(code, 0xc72770) == 60.0 and u32(code, 0xc72760) == U018[1] and U018[0] == U018[1] + 56
    for s, scale in ((33, 1.0), (79, 1.2)):
        assert raw(code, 0x101dfcc + 8 * s, 8) == bytes((47, 18, 0, 0)) + struct.pack('<i', -1), ('blast fx', s)
        assert abs(f32(code, 0x1021a08 + 4 * s) - scale) < 1e-6 and s32(code, 0x101e7c4 + 4 * s) == -1, s
        assert raw(code, 0x101ddcc + 2 * s, 2) == bytes((2, 31)), ('blast arm', s)
    assert efl_4u(code, 47, 9).endswith('em036_009') and efl_4u(code, 47, 11).endswith('em036_011') and \
        efl_4u(code, 47, 18).endswith('em036_018')
    # uShell001 kinds 17 / 18 / 43 / 106 / 79 / 80 (docstring "His uShell001 shots"): record, flight / wall / ground
    # effect {group, element, mask}, life, start sound {type, joint, .., id}, impact sounds 3 x {type, id}, loop sound,
    # wall / ground follow-ups {type, id, .., shake}; the init case (jump table 0xc4c83c: 0xc4ca74 adds the post's
    # offset through the joint's matrix, 0xc4d720 turns the velocity by the angles)
    fx = lambda a, k: (code[a + 8 * k - CODE_4U_BASE], code[a + 8 * k + 1 - CODE_4U_BASE], s32(code, a + 8 * k + 4))
    none = (255, 255, -1)
    for kind, rec, flight, wall, ground, life, snd_start, snd_hit, wall_fu, ground_fu, init in (
            (17, 16, (47, 16, -1), (47, 15, 2), (47, 15, 1), 2000.0, 208, 202, 0xffffff00, 0xffffff00, 0xc4d720),
            (18, 17, (47, 16, -1), (47, 15, 2), (47, 15, 1), 2000.0, 208, 202, 0xffffff00, 0xffffff00, 0xc4d720),
            (43, 40, (47, 14, -1), none, none, 72.0, 216, 217, 0xffffff00, 0xff008f01, 0xc4d720),
            (106, 40, (47, 14, -1), none, none, 72.0, 216, 217, 0xffffff00, 0xff008f01, 0xc4d720),
            (79, 73, (47, 9, 2), none, none, 180.0, 209, 210, 0xffffff00, 0xffffff00, 0xc4ca74),
            (80, 73, (47, 9, 2), none, none, 180.0, 209, 210, 0xffffff00, 0xffffff00, 0xc4ca74)):
        assert u32(code, U001_RECT + 4 * kind) == rec and f32(code, 0x101b024 + 4 * kind) == life, ('u001', kind)
        assert (fx(0x1017980, kind), fx(0x1018140, kind), fx(0x1017d60, kind)) == (flight, wall, ground), kind
        assert raw(code, 0x1018520 + 8 * kind, 8) == bytes((2, 255, 0, 0)) + struct.pack('<i', snd_start), kind
        assert raw(code, 0x1018900 + 24 * kind, 24) == (bytes((2, 0, 0, 0)) + struct.pack('<i', snd_hit)) * 3, kind
        assert s32(code, 0x10194a0 + 12 * kind + 8) == -1, ('u001 loop sound', kind)
        assert (u32(code, 0x1019c60 + 4 * kind), u32(code, 0x1019a70 + 4 * kind)) == (wall_fu, ground_fu), kind
        assert u32(code, 0xc4c83c + 8 + 4 * kind) == init, ('u001 init case', kind)
    d = [i for i in range(40) if rec_4u(code, U001, 16)[i] != rec_4u(code, U001, 17)[i]]
    assert d == [0x11, 0x18, 0x1a, 0x20], ('uShell001 records 16 / 17', d)
    # the posts: 7/76 0x7eff6c frame 85 (0x7f0254), offset (0, 30, 0) (0x7f0234), group 0xffff (0x7f024c); 7/86
    # 0x7f8f04 group 0xffff (0x7f9194)
    assert (f32(code, 0x7f0254), f32(code, 0x7f0234), u32(code, 0x7f024c), u32(code, 0x7f9194)) == \
        (85.0, 30.0, 0xffff, 0xffff), '7/76 / 7/86 post literals'


def shell_hds_hts(code, gu_hds, gu_hts, notes):
    """our HDS / HTS (SHELL_HDS order) from the 4U records: hds_rule / hts_rule (Stygian's, the em089 rule)"""
    assert gu_hds[:4] == b'HDS\0' and gu_hts[:4] == b'HTS\0'
    n = struct.unpack_from('<I', gu_hts, 8)[0]
    tab = [struct.unpack_from('<II', gu_hts, 16 + 8 * k) for k in range(n)]
    recs = [gu_hts[o + 48 * j:o + 48 * (j + 1)] for c, o in tab for j in range(c)]
    hds, hts = [], []
    for k, (name, sh, i) in enumerate(SHELL_HDS):
        r4 = rec_4u(code, sh, i)
        v4 = vol_4u(code, sh, r4[0x19])
        hds.append(hds_rule(r4, k))
        hts.append(hts_rule(v4, recs[0]))
        h = hts[-1]
        notes.append('  HDS %d %s: window %d+%d power %d type 0x%x level %d -> HTS %d: volume %d bone %d r%g' % (
            k, name, *struct.unpack_from('<hHH', hds[-1], 0), hds[-1][6], hds[-1][0x2c], k, r4[0x19],
            struct.unpack_from('<H', h, 0)[0], struct.unpack_from('<f', h, 0x0c)[0]))
    d_hds = struct.pack('<4sIII', b'HDS\0', struct.unpack_from('<I', gu_hds, 4)[0], len(hds), 0) + b''.join(hds)
    head = bytearray(gu_hts[:16])
    struct.pack_into('<I', head, 8, len(hts))
    table = b''.join(struct.pack('<II', 1, 16 + 8 * len(hts) + 48 * k) for k in range(len(hts)))
    return d_hds, bytes(head) + table + b''.join(hts)


def shell_family(gents, code, notes):
    """[(path, type, data)] of his family in GU's order (def last), from GU em003_00_shell01 (docstring)"""
    assert len(SHELL_SRC) == len(SHELL_DST) and len(PEL_GU) == len(PEL_U)
    src = [(p, t, d) for p, t, d in gents if p.startswith(SHELL_SRC)]
    by_t = {t: d for p, t, d in src if t in (T_HDS, T_HTS)}
    hds, hts = shell_hds_hts(code, by_t[T_HDS], by_t[T_HTS], notes)
    out = []
    for p, t, d in src:
        if t == T_SHELL:
            assert d.count(PEL_GU.encode()) == 1, 'def PEL path'
            d = d.replace(SHELL_SRC.encode(), SHELL_DST.encode()).replace(PEL_GU.encode(), PEL_U.encode())
            # left as GU's: its PEL c and PEL-tied sounds (shared files of the arc)
            left = set(re.findall(rb'[ -~]*em003_00[ -~]*', d))
            assert left == {b'effect\\pel\\em\\em003_00c', b'sound\\pts\\em\\em003_00c', b'sound\\pts\\em\\em003_00u'}, left
        elif t == T_HDS:
            d = hds
        elif t == T_HTS:
            d = hts
        else:
            assert b'em003' not in d and b'shell\\' not in d, p
        out.append((SHELL_DST + p[len(SHELL_SRC):], t, d))
    assert out[-1][:2] == (SHELL_DST, T_SHELL) and sum(t == T_SHELL for _, t, _ in out) == 1, 'def not last'
    notes.append('shell family %s: %d files from GU %s (PEL %s); HDS / HTS: %d entries' % (
        SHELL_DST, len(out), SHELL_SRC, PEL_U, len(SHELL_HDS)))
    return out


def fup(d):
    """an FUP v2 file -> (ints, floats, vectors) (tools/stage4u2gu.py fup_parse)"""
    assert d[:4] == b'FUP\0' and struct.unpack_from('<I', d, 4)[0] == 2, 'not an FUP v2'
    ni, nf, nv = struct.unpack_from('<3I', d, 8)
    o = 0x14
    ints = list(struct.unpack_from('<%di' % ni, d, o)); o += 4 * ni
    fl = list(struct.unpack_from('<%df' % nf, d, o)); o += 4 * nf
    vs = [struct.unpack_from('<3f', d, o + 12 * i) for i in range(nv)]
    assert o + 12 * nv == len(d), 'FUP size'
    return ints, fl, vs


def fam00(gents, code, notes):
    """[(path, type, data)] of his copy of GU family 101 (FAM00_DST, GU's entry order, def last; docstring "His
    uShell001 shots"): every file GU's under his paths but the HDS (entry 0 = his 18) and sh001 (his 106)"""
    assert len(FAM00_SRC) == len(FAM00_DST) and len(PEL_GU) == len(PEL_U)
    src = [(p, t, d) for p, t, d in gents if p.startswith(FAM00_SRC)]
    F = {(p[len(FAM00_SRC):], t): d for p, t, d in src}
    # GU's kinds 0 / 1 = 4U 17 / 43: the sh FUPs (joint 3, (forward, up) speed 0, life, offset 0, gravity) and hit
    # files (HDS entry = the kind) as Capcom converted them (C); 43's gravity -1.75 is GU's retune of 4U's -1.25
    assert fup(F[('_sh000', T_FUP)]) == ([3], [0.0, 0.0, 2000.0], [(0.0, 0.0, 0.0), (0.0, -2.0, 0.0)]), 'GU sh000'
    assert fup(F[('_sh001', T_FUP)]) == ([3], [0.0, 0.0, 72.0], [(0.0, 0.0, 0.0), (0.0, -1.75, 0.0)]), 'GU sh001'
    assert [fup(F[('_hit%03d' % k, T_FUP)]) for k in (0, 1)] == [([0], [], []), ([1], [], [])], 'GU hit files'
    hds = F[('_hitdata', T_HDS)]
    assert hds[:4] == b'HDS\0' and struct.unpack_from('<I', hds, 8)[0] == 4 and len(hds) == 16 + 56 * 4
    r16, r17 = rec_4u(code, U001, 16), rec_4u(code, U001, 17)
    e0 = bytearray(hds[16:72])
    conv = lambda r, i: r[i] & 3 if i == 0x12 else r[i]
    gu_retuned = [i for i in range(0x24) if i not in (0x19, 0x1c) and e0[i] != conv(r16, i)]
    assert gu_retuned == [0x08, 0x1a] and e0[0x2c] == r16[0x12] >> 2 == r17[0x12] >> 2, ('GU HDS 0', gu_retuned)
    # the tuning rule: where 4U's 16 and 17 differ and GU kept 16's value, his 17's; byte 0x1a GU changed (0 -> 43,
    # not a scale of 0; its meaning was not traced, G) and 4U changes (0 -> 1): GU's 43 kept for him
    for i in (0x11, 0x18, 0x20):
        e0[i] = r17[i]
    out_hds = bytearray(hds)
    out_hds[16:72] = e0
    sh1 = bytearray(F[('_sh001', T_FUP)])
    g106 = GRAVITY_106_4U * (fup(sh1)[2][1][1] / GRAVITY_43_4U)          # -2.25 x 1.75 / 1.25 = -3.15
    struct.pack_into('<f', sh1, SH_GRAVITY, g106)
    assert fup(sh1)[2][1] == (0.0, struct.unpack('<f', struct.pack('<f', g106))[0], 0.0), 'sh001 gravity offset'
    out = []
    for p, t, d in src:
        k = (p[len(FAM00_SRC):], t)
        if t == T_SHELL:
            assert d.count(PEL_GU.encode()) == 1, 'FAM00 def PEL path'
            d = d.replace(FAM00_SRC.encode(), FAM00_DST.encode()).replace(PEL_GU.encode(), PEL_U.encode())
            left = set(re.findall(rb'[ -~]*em003_00[ -~]*', d))
            assert left == {b'sound\\pts\\em\\em003_00u'}, left        # PEL-tied sounds stay GU's (docstring)
        elif k == ('_hitdata', T_HDS):
            d = bytes(out_hds)
        elif k == ('_sh001', T_FUP):
            d = bytes(sh1)
        else:
            assert b'em003' not in d and b'shell\\' not in d, p
        out.append((FAM00_DST + p[len(FAM00_SRC):], t, d))
    assert out[-1][:2] == (FAM00_DST, T_SHELL) and sum(t == T_SHELL for _, t, _ in out) == 1, 'FAM00 def not last'
    notes.append('shell family %s: %d files = GU %s under his paths on %s; kind 0 = 4U 18: HDS 0 bytes 0x11 / 0x18 / '
                 '0x20 %s -> %s (4U record 17; GU\'s 0x08 / 0x1a retunes kept); kind 1 = 4U 106: gravity %g -> %g '
                 '(4U %g x GU %g / 4U %g)' % (
                     FAM00_DST, len(out), FAM00_SRC, PEL_U, [hds[16 + i] for i in (0x11, 0x18, 0x20)],
                     [e0[i] for i in (0x11, 0x18, 0x20)], fup(F[('_sh001', T_FUP)])[2][1][1], fup(sh1)[2][1][1],
                     GRAVITY_106_4U, fup(F[('_sh001', T_FUP)])[2][1][1], GRAVITY_43_4U))
    return out


def pel_ids(body):
    """the record ids of a PEL list body (record = u8 path length, path, 2 bytes, 160 bytes: u16 id at +0x30)"""
    out, i = [], 0
    while i < len(body):
        L = body[i]
        out.append(struct.unpack_from('<H', body, i + 3 + L + 0x30)[0])
        i += 3 + L + 160
    return out


def drool_efls(gents, notes):
    """[(path, type, data)] of his copies of GU's drool EFLs (DROOL_EFL docstring): every unit's colour words and
    colour-curve keys x his 4U code colour (4U 0xc48274), alpha kept; the 4U facts asserted"""
    S4 = {p: d for p, t, d in arcpack.read(open(SRC_4U, 'rb').read())[1] if t == efl4u2gu.T['EFL']}
    G = {p: d for p, t, d in gents if t == efl4u2gu.T['EFL']}
    out = []
    for name, (n4, modes4) in sorted(DROOL_4U.items()):
        d4 = S4['effect\\efl\\em\\em036\\em036_%03d' % n4]
        b = efl4u2gu.efl_colour_block(d4)
        assert b and b[0] & 0x10 and (b[3] >> 16) & 0xFF, ('4U em036_%03d: no code-colour block' % n4)
        p4 = efl4u2gu.efl_parse(d4)
        assert tuple(struct.unpack_from('<I', d4, (e[1] >> 8) + 0x30 + 0x18)[0] & efl4u2gu.UNIT_COLOUR_MODE
                     for e in p4['ents'] if e[1] >> 8) == modes4, ('4U em036_%03d unit colour modes' % n4)
        d = bytearray(G[EFL_GU + name])
        p = efl4u2gu.efl_parse(bytes(d))
        assert p['ver'] == 0x20120306, name
        units = keys = 0
        for o, size, k in p['blocks']:
            if not (k and k[0] == 1) or k[1] == 9:            # unit blocks; a filter keeps its colour elsewhere
                continue
            for c in (0x48, 0x4c):
                struct.pack_into('<I', d, o + c, mul(struct.unpack_from('<I', d, o + c)[0]))
            units += 1
            a = struct.unpack_from('<I', d, o + 0x40)[0] >> 16   # colour curve (prop 0): efl4u2gu.unit_4u_to_gu
            while a and a + 4 <= size:
                h = struct.unpack_from('<I', d, o + a)[0]
                if not h & 0xFF or (h >> 8) & 0xFF != 2:
                    break
                if h >> 24 == 0:
                    for i in range(h & 0xFF):
                        for c in (a + 8 + 12 * i, a + 12 + 12 * i):
                            struct.pack_into('<I', d, o + c, mul(struct.unpack_from('<I', d, o + c)[0]))
                            keys += 1
                a += 4 + 12 * (h & 0xFF)
        _, bad = efl4u2gu.check_efl(bytes(d))
        assert units and not bad and len(d) == len(G[EFL_GU + name]), (name, bad)
        out.append((EFL_GU + drool_name(name), efl4u2gu.T['EFL'], bytes(d)))
        notes.append('drool %s -> %s: %d units x %s (4U em036_%03d, code colour on its mode-0 units), %d colour keys'
                     % (name, drool_name(name), units, COLOUR_18.hex(), n4, keys))
    return out


def drool_name(name):
    return name.replace('em003_00_', 'em003_01_')


def mul(word):
    """one unit colour word (bytes R, G, B, A) x his code colour: 4U 0xc48274 (efl4u2gu.area_multiply), alpha kept"""
    w = efl4u2gu.area_multiply(word, COLOUR_18)
    return (w & 0x00FFFFFF) | (word & 0xFF000000)


def effects(gu_pel, code, notes, gents):
    """([(path, type, data)] in load order: the converted 4U files, his drool EFLs, then our PEL u), {manifest field:
    (path, type)}"""
    gu_lists = efl4u2gu.pel_lists(gu_pel)
    assert gu_lists[0][0] == 0, 'GU em003_00u list 0 not empty'
    ids2 = pel_ids(gu_lists[2][1])
    assert BALL_FX in ids2 and not set(ids2) & set(CODE_FX_IDS), 'GU em003_00u list 2 changed'
    assert sorted(DROOL_EFL) == sorted(COLOUR_FX + COLOUR_FX1)
    drooled = []

    def drool(li, ids):
        """GU's records of list li that carry 4U Khezu's 7/1 colour: his drool EFL copy, colour switch off
        (DROOL_EFL docstring)"""
        i, body = 0, bytearray(gu_lists[li][1])
        while i < len(body):
            L = body[i]
            st = body[i + 3 + L:i + 3 + L + 160]
            rid = struct.unpack_from('<H', st, 0x30)[0]
            if li == 2 and rid == BALL_FX:     # GU's record 32 = em003_00_009 element mask 2 (docstring)
                assert body[i + 1:i + 1 + L] == b'effect\\em\\em003\\em003_00_009' and \
                    struct.unpack_from('<I', st, 0x48)[0] == 2
            if rid in ids:
                o = i + 3 + L + efl4u2gu.PEL_COLOUR_RGBA
                assert bytes(body[o:o + 4]) == COLOUR_17, ('GU record %d colour' % rid, bytes(body[o:o + 4]).hex())
                path = (EFL_GU + DROOL_EFL[rid]).encode()
                assert bytes(body[i + 1:i + 1 + L]) == path, ('GU record %d EFL' % rid, body[i + 1:i + 1 + L])
                body[i + 1:i + 1 + L] = path.replace(b'em003_00_', b'em003_01_')
                was = body[i + 3 + L + efl4u2gu.PEL_COLOUR_ON]
                body[i + 3 + L + efl4u2gu.PEL_COLOUR_ON] = 0
                drooled.append('%d/%d (%s, switch %d -> 0)' % (li, rid, DROOL_EFL[rid], was))
            i += 3 + L + 160
        gu_lists[li] = (gu_lists[li][0], bytes(body))

    drool(1, COLOUR_FX1)
    drool(2, COLOUR_FX)
    assert len(drooled) == len(COLOUR_FX1) + len(COLOUR_FX), drooled
    drool_files = drool_efls(gents, notes)
    notes.append('PEL u lists 1 / 2: records %s name his drool copies em003_01_003 / _015 / _016 in his 4U 7/65 '
                 'colour %s (GU: Khezu\'s files; 4U Khezu 7/1\'s colour %s left in the records, unused)' % (
                     drooled, COLOUR_18.hex(), COLOUR_17.hex()))
    assert gu_world_tail() == efl4u2gu.PEL_TAIL_WORLD, "GU's world code-post tail (em001_00u record 31) changed"
    extra2 = []
    for rid, grp, elem, scl, _ in CODE_FX:
        path = efl_4u(code, grp, elem)
        assert path.startswith('effect\\efl\\em\\em036\\em036_') and rid in CODE_FX_IDS, (rid, path)
        extra2.append((path, dict(id=rid, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                  scl=(scl, scl, scl), follow=False, world=True, once=False)))
    # effect_set converts the EFLs extra2 names and what they name; no MEF record maps (groups empty: his em037_1
    # records are GU's list-1 records 200 / 201 / 210 / 211, effects_em003_01.py) and no family prefix is converted
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF_OWN, em_efl='effect\\efl\\em\\em036\\none_', groups={},
                extra=[], lmts=[], pel=PEL_U, soil=efl4u2gu.M19A03_AREA_SOIL, list2=gu_lists[2], extra2=extra2)
    log = []
    out = efl4u2gu.effect_set(spec, log)
    mine = efl4u2gu.pel_lists(out.pop((PEL_U, T_PEL)))
    assert mine[1][0] == 0 and mine[2][0] == gu_lists[2][0] + len(CODE_FX), 'PEL list 2 = GU + ours'
    assert pel_ids(mine[2][1]) == ids2 + [r['id'] for _, r in extra2]
    pel = b'PEL\0' + struct.pack('<II', 15, 0) + struct.pack('<I', gu_lists[1][0]) + gu_lists[1][1] + \
        struct.pack('<I', mine[2][0]) + mine[2][1]
    lists = efl4u2gu.pel_lists(pel)
    assert lists[1] == gu_lists[1] and lists[2] == mine[2], 'merged PEL u layout'
    notes.append('effects: PEL u = GU em003_00u (list 1: %d, list 2: %d) + code records %s (list 2); %d converted 4U '
                 'files; the ball flies GU\'s list-2 record %d (em003_00_009, element mask 2)' % (
                     gu_lists[1][0], gu_lists[2][0], [r['id'] for _, r in extra2], len(out), BALL_FX))
    notes += ['  ' + l for l in log if not l.startswith('MEF id')]
    notes += ['  code post %d: %s scale %g; 4U %s' % (r['id'], p.split('\\')[-1], r['scl'][0], src)
              for (p, r), src in zip(extra2, [x[-1] for x in CODE_FX])]
    return [(p, t, d) for (p, t), d in out.items()] + drool_files + [(PEL_U, T_PEL, pel)], {PEL_FIELD: (PEL_U, T_PEL)}


def code_4u():
    code = open(CODE_4U, 'rb').read()
    check_4u(code)
    return code

"""shells_em032_02.py : the data of Molten Tigrex's own 4U shell (uShell041, his blast shot) for build_em032_02_arc.py:
the shell family module/em032_02_shell.c arms its hit from, and the checks of the 4U constants the module copies.
C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1 (code.bin loaded at 0x100000).

uShell041 (C; vtable 0xe6e480: init 0xc85da4, frame 0xc86024, kill 0xc8615c; ctor 0xc86184; posted through 0x6627b8 =
0x660e88 type 41 with {owner, sub, subb, &point, &angles, group}):
  - sub 0 (every Molten site posts sub 0): effect 0x102fe80[0] = (62, 19) = em080_020 on the shell (effects_em032_02
    CODE_FX_ID), life 0x102fe88[0] = 240 frames, velocity (0, 0, 8) (static init 0xd38704 -> 0x10bc134, acc 0) turned by
    the shell's angles, arm 0x9ab120(this, records 0x102fe98, volumes 0x102fe84, record 0x102fe8c[0] = 0, 31, 2):
    window 0 + 99, element byte 0x01 (copied), volume 0 = one sphere on bone 1001, r180.
  - sub 1: effect (0, 0) = cm000_000, life 0, record 0xffffffff (no hit): no Molten site posts it (C), not built.
The family shell\\em\\em032_02_shell01\\em032_02_01 = GU em032_00_shell01 (row 190 of the shell table 0x1763448, param
class EmBase01 = the core request's, file 0x8a11; C: tools' fileid table) under its path by a same-length rename; its
HDS / HTS rebuilt from the 4U record above (Stygian Zinogre's hds_rule / hts_rule, as Oroshi Kirin's). The def keeps
GU's effect\\pel\\em\\em032_00c / sound\\pts\\em\\em032_00c (shared GU files of the arc); the kind files stay GU's bytes:
the module's class reads only the hit data.

0.1.4, his 7/58 frame 70 (4U 0x709ee0..0x709f8c, C, ROCK_SITE): GU's twin e2d8e8 makes the group, the joint point and
the aim there but posts nothing (C), so module/em032_02.c posts both of 4U's shells at e2dab8:
  - the burst: uShell003 subtype 137 (default init path: angles 0, position = the request's; no effect, no sound;
    arm 31 / 2; record 137: window 4 + 10, power 60, element byte 0x01, volume 111 = sphere bone 255 r350, C) =
    HDS entry 1 of the shell01 family (SHELL_HDS), on the core's default uShell003 class (G-rank Crimson's pattern).
  - the rock: uShell001 kind 19. 4U kind 19 = kind 3 in every table of the class (life 180, scale, loop sound
    {2, 22.0, 201}, no spawn / impact sounds, no follow-ups, mode-0 kinematics (0, 6.125, 69.05), acc (0, -0.125,
    -0.05); C, emulated static init) except its effects (group 62: em080_002 / 004 / 003 against kind 3's group 24
    cm files) and its record (70 against 3: +0x12 0x0a, +0x18 0x0a, volume 41 = sphere bone 1001 r210 against r120).
    GU kind 1 of em032_00_shell00 is Capcom's port of 4U kind 3 (C: sh 69.05 / 6.125 / acc (0, -0.125, -0.05); HDS 0
    = hds_rule(record 3) but GU's window 9999; HTS = volume 3). His family ROCK_DST = GU's under his path + kind 18 =
    GU kind 1's object, sh and snd files, a hit file naming HDS entry 4 = hds_rule(record 70) with GU's window bytes
    (HTS group 1 = volume 41), an ef file with his effects (ROCK_FX); the def on his PEL u / tied SE list. So the
    flight is GU's class running 4U kind 3's numbers (S that the class is 4U's in every frame: GU's port).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'stygian_zinogre', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'azure_rathalos', 'tools'))   # def_list / def_with / kind_object
from build_em057_01_arc import hds_rule, hts_rule, rec_4u, vol_4u   # noqa: E402

CODE_4U = os.path.join(ROOT, 'dump', '4u', 'exefs_v11', 'code.bin')      # MH4U v1.1 code, loaded at 0x100000
B4U = 0x100000
T_HDS, T_HTS, T_SHELL = 0x4EB68CEE, 0x5653C1B0, 0x4AA69872
SHELL_SRC = 'shell\\em\\em032_00_shell01\\em032_00_01'
SHELL_DST = 'shell\\em\\em032_02_shell01\\em032_02_01'
SHELL_ROW = 190          # GU shell table row of em032_00_shell01 (file 0x8a11, param DTI 0x188cb88 = EmBase01; C)
U041 = (0x102fe98, 0x102fe84)   # uShell041 init 0xc85da4: records, volumes (C)
U003 = (0x101f230, 0x101efbc)   # uShell003: records, volumes (C, Stygian / Dalamadur)
U001 = (0x1019f30, 0x1019e50)   # uShell001: records, volumes (C, Azure / Pink)
BURST_SUB = 137                 # 4U 7/58 frame 70: uShell003 subtype 137 (0x709f60 `mov r2, #137`)
SHELL_HDS = [('blast shot (uShell041 sub 0, record 0)', U041, 0),
             ('magma burst (uShell003 137)', U003, BURST_SUB)]
CODE_FX_ID = 6219        # effects_em032_02.CODE_FX_ID: em080_020, the shell's live effect (module MT_EFX_BLAST)

# 4U values the module's class copies (asserted against the code, so a wrong address fails the build)
CHECKS = [(0x102fe80, '<BB', (62, 19)),             # sub 0 effect (group, element) = em080_020
          (0x102fe88, '<f', 240.0),                 # sub 0 life (life table 0x102fe88[sub])
          (0x102fe8c, '<I', 0),                     # sub 0 attack record (record table 0x102fe8c[sub]; the same
          (0x102fe90, '<I', 0xffffffff),            # word is sub 1's life 0.0); sub 1: no hit
          (0x101dfcc + 4 * BURST_SUB, '<I', 0xffffffff),   # uShell003 137: no effect ({group, element, ..} = ff)
          (0x101e7c4 + 4 * BURST_SUB, '<i', -1),            # no sound
          (0x101ddcc + 2 * BURST_SUB, '<BB', (2, 31)),      # arm b / a = 2 / 31
          (0x101ae30 + 4 * 3, '<I', 3),                     # uShell001 record table: kind 3 -> record 3
          (0x101ae30 + 4 * 19, '<I', 70)]                   # kind 19 (his 7/58 rock) -> record 70
POST = 0x6627b8          # the post wrapper every Molten site calls (bl)
# 4U 7/58 (0x709c18 r1 4) frame 70 (0x709ee0..0x709f8c, C): okAtFrame 70, new group 0xbe9a0c, joint 50 0x93093c,
# uShell003 post 0x663c58 (sub 137, the joint point, area W+0x14c, that group), then 0x7137c4(this, 50, group) = one
# aimed uShell001 rock of kind [holder+0x29] = 19 (C, the static init of 4U's holder tables)
ROCK_SITE = [(0x709ee8, 0x941dbc), (0x709f04, 0xbe9a0c), (0x709f18, 0x93093c), (0x709f70, 0x663c58),
             (0x709f80, 0x7137c4)]
ROCK_WORDS = [(0x709f60, 0xe3a02089), (0x709f10, 0xe3a01032), (0x709f78, 0xe3a01032)]   # mov r2, #137; mov r1, #50
ROCK_FRAME = (0x709fc4, 70.0)
# his rock family: GU em032_00_shell00 (row 189 = [this+0xcac8] for variants != 4, file 0x8a10, param class
# cSetupParamEmBase00; C) under his path, + kind ROCK_KIND (module/em032_02.h MT_ROCK_KIND)
ROCK_SRC = 'shell\\em\\em032_00_shell00\\em032_00_00'
ROCK_DST = 'shell\\em\\em032_02_shell00\\em032_02_00'
ROCK_ROW = 189
ROCK_SLOTS, ROCK_KIND, ROCK_FROM = 74, 18, 1      # 74 ShellInfoList slots, GU fills 0..17; his kind 18 from GU kind 1
EF_HEAD = 393                                     # ef file: head, then 24-byte slots of 6 u32 (+20 = the PEL u id)
GU_ROCK_FX = (0, 30, 30, 30)                      # GU kind 1: flight cm202_200, impacts cm202_250 (PEL u list 2)
# his: 4U kind 19's effects (group 62 elements 4 / 6 / 5, mask 1, scale 1.0, C) = em080_002 in flight, em080_004 /
# em080_003 at the impacts (wall slots 1 / 3, ground slot 2: Khezu's family layout, S); effects_em032_02.ROCK_FX
ROCK_FX = (6204, 6206, 6205, 6206)

# the Molten post sites (function start, end, the bl 0x6627b8 addresses, the frames / offsets each one uses, C):
SITES = [
    (0x70913c, 0x7093c0, [0x7092a8], [142.0, 180.0, 200.0, 50.0, -400.0, -500.0, -200.0]),           # 7/0
    (0x7093c0, 0x709600, [0x709528, 0x709594], [78.0, 88.0, 400.0, -400.0, 50.0, 300.0]),            # 7/1
    (0x709600, 0x709a48, [0x70990c, 0x70997c], [110.0, 130.0, 400.0, -400.0, 50.0, 200.0]),          # 7/2 3 5
    (0x709fd0, 0x70a584, [0x70a3d0, 0x70a43c], [130.0, 400.0, -400.0, 50.0]),                        # 7/13 45..
    (0x70ab08, 0x70b000, [0x70aca4, 0x70acf8], [116.0, 400.0, -400.0, 50.0]),                        # 7/15
    (0x70c134, 0x70c900, [0x70c6b4, 0x70c720], [46.0, 80.0, 400.0, -400.0, 50.0, 600.0]),            # 7/20 40..
    (0x70e0b0, 0x70e43c, [0x70e268, 0x70e2e0, 0x70e364, 0x70e3c4],
     [128.0, 138.0, 300.0, -300.0, 50.0, 1000.0, 400.0, -400.0, 200.0]),                              # 7/43 44
    (0x70e43c, 0x70ea4c, [0x70e838], [66.0, 90.0, 124.0, 300.0, -300.0, 50.0, 310.0, 260.0, -260.0,
                                      160.0, 190.0, -190.0]),                                         # 7/48 49 62..65
    (0x70ea4c, 0x70f838, [0x70f08c], [62.0, 92.0, 128.0, 270.0, -270.0, 50.0, 360.0, 450.0]),        # 7/50..55 57 74 75
    (0x70f838, 0x70fdf8, [0x70fc28], [66.0, 90.0, 124.0, 300.0, -300.0, 50.0, 310.0, 260.0, -260.0,
                                      160.0, 190.0, -190.0]),                                         # 7/68..71
]


def code_4u():
    return open(CODE_4U, 'rb').read()


def _bl_target(code, a):
    w = struct.unpack_from('<I', code, a - B4U)[0]
    assert w >> 24 == 0xEB, ('not a bl', hex(a))
    off = w & 0xFFFFFF
    if off & 0x800000: off -= 0x1000000
    return a + 8 + 4 * off


def check_code(code, notes):
    """the 4U constants module/em032_02_shell.c and em032_02.c copy"""
    for a, f, v in CHECKS:
        got = struct.unpack_from(f, code, a - B4U)
        assert (got[0] if len(got) == 1 else got) == v, ('4U value changed', hex(a), got)
    for start, end, posts, floats in SITES:
        for p in posts:
            assert _bl_target(code, p) == POST, ('4U uShell041 post moved', hex(p))
        pool = {struct.unpack_from('<f', code, a - B4U)[0] for a in range(start, end + 0x400, 4)}
        missing = [f for f in floats if f not in pool]
        assert not missing, ('4U site constants changed', hex(start), missing)
    for a, t in ROCK_SITE:
        assert _bl_target(code, a) == t, ('4U 7/58 frame-70 call moved', hex(a))
    for a, w in ROCK_WORDS:
        assert struct.unpack_from('<I', code, a - B4U)[0] == w, ('4U 7/58 frame-70 argument changed', hex(a))
    assert struct.unpack_from('<f', code, ROCK_FRAME[0] - B4U)[0] == ROCK_FRAME[1], '4U 7/58 rock frame'
    notes.append('shells: 4U uShell041 constants and its %d post sites checked; 7/58 frame 70 (uShell003 %d + '
                 'uShell001 kind 19 = record 70) checked' % (sum(len(s[2]) for s in SITES), BURST_SUB))


def shell_hds_hts(code, gu_hds, gu_hts, notes):
    """our HDS / HTS (SHELL_HDS order) from the 4U record: hds_rule / hts_rule (Stygian's, the em089 rule)"""
    assert gu_hds[:4] == b'HDS\0' and gu_hts[:4] == b'HTS\0'
    n = struct.unpack_from('<I', gu_hts, 8)[0]
    tab = [struct.unpack_from('<II', gu_hts, 16 + 8 * k) for k in range(n)]
    recs = [gu_hts[o + 48 * j:o + 48 * (j + 1)] for c, o in tab for j in range(c)]
    hds, hts = [], []
    for k, (name, sh, i) in enumerate(SHELL_HDS):
        r4 = rec_4u(code, sh, i)
        assert r4[0x0c] == 0x01, ('element byte of %s' % name, hex(r4[0x0c]))
        v4 = vol_4u(code, sh, r4[0x19])
        hds.append(hds_rule(r4, k))
        hts.append(hts_rule(v4, recs[0]))
        h = hts[-1]
        notes.append('  HDS %d %s: window %d+%d power %d element 0x%x -> HTS %d: volume %d bone %d r%g' % (
            k, name, *struct.unpack_from('<hHH', hds[-1], 0), hds[-1][0x0c], k, r4[0x19],
            struct.unpack_from('<H', h, 0)[0], struct.unpack_from('<f', h, 0x0c)[0]))
    d_hds = struct.pack('<4sIII', b'HDS\0', struct.unpack_from('<I', gu_hds, 4)[0], len(hds), 0) + b''.join(hds)
    head = bytearray(gu_hts[:16])
    struct.pack_into('<I', head, 8, len(hts))
    table = b''.join(struct.pack('<II', 1, 16 + 8 * len(hts) + 48 * k) for k in range(len(hts)))
    return d_hds, bytes(head) + table + b''.join(hts)


def shell_family(gents, code, notes):
    """[(path, type, data)] of his family in GU's order (def last), from GU em032_00_shell01 (docstring)"""
    assert len(SHELL_SRC) == len(SHELL_DST)
    src = [(p, t, d) for p, t, d in gents if p.startswith(SHELL_SRC)]
    by_t = {t: d for p, t, d in src if t in (T_HDS, T_HTS)}
    hds, hts = shell_hds_hts(code, by_t[T_HDS], by_t[T_HTS], notes)
    out = []
    for p, t, d in src:
        if t == T_SHELL:
            d = d.replace(SHELL_SRC.encode(), SHELL_DST.encode())
            left = set(re.findall(rb'[ -~]*em032_00[ -~]*', d))
            assert left == {b'effect\\pel\\em\\em032_00c', b'sound\\pts\\em\\em032_00c'}, left
        elif t == T_HDS:
            d = hds
        elif t == T_HTS:
            d = hts
        else:
            assert b'em032' not in d and b'shell\\' not in d, p
        out.append((SHELL_DST + p[len(SHELL_SRC):], t, d))
    assert out[-1][:2] == (SHELL_DST, T_SHELL) and sum(t == T_SHELL for _, t, _ in out) == 1, 'def not last'
    notes.append('shell family %s: %d files from GU %s (row %d); HDS / HTS: %d entries' % (
        SHELL_DST, len(out), SHELL_SRC, SHELL_ROW, len(SHELL_HDS)))
    return out


def rock_family(gents, code, notes):
    """[(path, type, data)] of his rock family (GU em032_00_shell00 under ROCK_DST + kind ROCK_KIND, docstring), def
    last"""
    import shots_em002_01 as A
    import effects_em032_02 as E
    src, dst = ROCK_SRC, ROCK_DST
    assert len(src) == len(dst)
    fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
    F = {(p[len(src):], t): d for p, t, d in fam}
    assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, 'GU shell00 def not last'
    defs = F[('', T_SHELL)]
    h, objs = A.def_list(defs)
    assert len(objs) == ROCK_SLOTS and A.is_null(objs[ROCK_KIND]) and not A.is_null(objs[ROCK_FROM]), \
        'GU em032_00_shell00 slots changed'
    assert all(A.is_null(o) for o in objs[ROCK_KIND:]) and not any(A.is_null(o) for o in objs[:ROCK_KIND])
    hds, hts = A.hds_entries(F[('_hitdata', A.T_HDS)]), A.hts_groups(F[('_hitsize', A.T_HTS)])
    assert len(hds) == 4 and len(hts) == 1 and len(hts[0]) == 1, 'GU shell00 hit data layout'
    # GU kind 1 = 4U kind 3 (C): HDS 0 = hds_rule(4U record 3) but its window (GU 9999 frames, 4U 99), HTS = volume 3
    r3, r70 = rec_4u(code, U001, 3), rec_4u(code, U001, 70)
    e3 = hds_rule(r3, 0)
    retuned = [i for i in range(len(e3)) if hds[0][i] != e3[i]]
    assert retuned == [2, 3], ('GU HDS 0 vs 4U record 3', retuned)
    assert A.fup_ints(F[('_hit%03d' % ROCK_FROM, A.T_FUP)]) == [0], 'GU kind 1 no longer hits with HDS 0'
    assert hts[0][0] == hts_rule(vol_4u(code, U001, r3[0x19]), hts[0][0]), 'GU HTS 0 is not 4U volume 3'
    new_g = len(hts)
    entry = bytearray(hds_rule(r70, new_g))
    assert all(entry[i] == e3[i] for i in retuned), 'record 70 differs from record 3 in GU\'s retuned bytes'
    for i in retuned: entry[i] = hds[0][i]                       # GU's retune of the same 4U rock (window)
    new_h = len(hds)
    d_hds = bytearray(F[('_hitdata', A.T_HDS)][:16]) + b''.join(hds) + bytes(entry)
    struct.pack_into('<I', d_hds, 8, new_h + 1)
    d_hts = A.hts_build(F[('_hitsize', A.T_HTS)], hts + [[hts_rule(vol_4u(code, U001, r70[0x19]), hts[0][0])]])
    hit = bytearray(F[('_hit%03d' % ROCK_FROM, A.T_FUP)])
    struct.pack_into('<i', hit, 0x14, new_h)
    assert A.fup_ints(bytes(hit)) == [new_h]
    ef = bytearray(F[('_ef%03d' % ROCK_FROM, A.T_EF)])
    assert len(ef) == EF_HEAD + 24 * len(ROCK_FX) and [struct.unpack_from('<6I', ef, EF_HEAD + 24 * k)[5]
                                                       for k in range(len(ROCK_FX))] == list(GU_ROCK_FX), \
        'GU ef001 slots changed'
    for k, i in enumerate(ROCK_FX):
        struct.pack_into('<I', ef, EF_HEAD + 24 * k + 20, i)
    extra = [('_ef%03d' % ROCK_KIND, A.T_EF, bytes(ef)),
             ('_snd%03d' % ROCK_KIND, A.T_FUP, F[('_snd%03d' % ROCK_FROM, A.T_FUP)]),
             ('_hit%03d' % ROCK_KIND, A.T_FUP, bytes(hit)),
             ('_sh%03d' % ROCK_KIND, A.T_FUP, F[('_sh%03d' % ROCK_FROM, A.T_FUP)])]
    F[('_hitdata', A.T_HDS)], F[('_hitsize', A.T_HTS)] = bytes(d_hds), d_hts
    slot = A.kind_object(objs[ROCK_FROM], src, dst, ROCK_FROM, ROCK_KIND)
    d = A.def_with(defs, {ROCK_KIND: slot}).replace(src.encode(), dst.encode())
    for a, b in ((E.PEL_GU, E.PEL_U), (E.PTS_GU, E.PTS_U)):
        assert len(a) == len(b) and d.count(a.encode()) == 1, a
        d = d.replace(a.encode(), b.encode())
    left = set(re.findall(rb'[ -~]*em032_00[ -~]*', d))
    assert left == {b'sound\\se\\em\\em032_00\\snd_em032_00'}, left
    files = []
    for p, t, data in fam[:-1]:
        k = (p[len(src):], t)
        assert b'em032' not in F[k] and b'shell\\' not in F[k], p
        files.append((dst + k[0], t, F[k]))
    files += [(dst + suf, t, data) for suf, t, data in extra]
    files.append((dst, T_SHELL, d))
    notes.append('rock family %s: GU %s (row %d) + kind %d = GU kind %d (4U uShell001 kind 3, which 4U kind 19 equals '
                 'but its effects and record) with HDS %d = hds_rule(4U record 70) + GU\'s window bytes %s (HTS group '
                 '%d: 4U volume %d), ef slots %s (GU %s), def on %s / %s' % (
                     dst, src, ROCK_ROW, ROCK_KIND, ROCK_FROM, new_h, retuned, new_g, r70[0x19], list(ROCK_FX),
                     list(GU_ROCK_FX), E.PEL_U, E.PTS_U))
    return files


def code_fx():
    """his shell's code-posted effects: none beyond effects_em032_02.code_fx() (em080_020 = CODE_FX_ID, already in his
    PEL u list 2); sub 1's cm000_000 is never posted by a Molten site (docstring)"""
    return []


def check_header(hdr_text, shell_file, rock_file):
    """module/em032_02.h names the families by file ID and row, the HDS entries, the rock kind and the effect id in
    our order"""
    assert int(re.search(r'MT_SHELL_FILE\s+(0x[0-9a-f]+)u', hdr_text).group(1), 16) == shell_file, \
        'em032_02.h MT_SHELL_FILE != the shell01 file ID'
    assert int(re.search(r'MT_ROCK_FILE\s+(0x[0-9a-f]+)u', hdr_text).group(1), 16) == rock_file, \
        'em032_02.h MT_ROCK_FILE != the shell00 file ID'
    assert int(re.search(r'MT_ROCK_ROW\s+(\d+)u', hdr_text).group(1)) == ROCK_ROW, 'em032_02.h MT_ROCK_ROW'
    assert int(re.search(r'MT_ROCK_KIND\s+(\d+)u', hdr_text).group(1)) == ROCK_KIND, 'em032_02.h MT_ROCK_KIND'
    assert int(re.search(r'MT_SHELL_ROW\s+(\d+)u', hdr_text).group(1)) == SHELL_ROW, 'em032_02.h MT_SHELL_ROW'
    assert [int(x) for x in re.findall(r'MT_HDS_\w+ = (\d+)', hdr_text)] == list(range(len(SHELL_HDS))), \
        'em032_02.h MT_HDS_* != SHELL_HDS'
    assert int(re.search(r'#define MT_EFX_BLAST\s+(\d+)u', hdr_text).group(1)) == CODE_FX_ID, \
        'em032_02.h MT_EFX_BLAST != effects_em032_02.CODE_FX_ID'


def check_b0(c_text):
    """module/em032_02.c k_b0 (the b0 gate's records) == effects_em032_02.b0_table()"""
    import effects_em032_02
    assert effects_em032_02.CODE_FX_ID == CODE_FX_ID, 'effects_em032_02.CODE_FX_ID moved'
    body = re.search(r'k_b0\[\] = \{(.*?)\};', c_text, re.S).group(1)
    got = {int(i): int(b) for i, b in re.findall(r'\{(\d+), (\d+)\}', body)}
    assert got == effects_em032_02.b0_table(), ('em032_02.c k_b0 != effects_em032_02.b0_table()', got)

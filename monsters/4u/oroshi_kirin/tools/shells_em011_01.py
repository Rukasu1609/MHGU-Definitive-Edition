"""shells_em011_01.py : the data of Oroshi Kirin's own 4U shells for build_em011_01_arc.py: the shell family its module's
shells arm their hits from (module/em011_01_shell.c) and the code-posted effects of those shells (records of its PEL u
list 2, after build_em011_01_arc.py's CODE_FX). C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1.

The shells (4U, C; notes/plan.md section 13):
  - uShell003 subtype 108 (0x7edf2c -> 0x663c58 -> 0x661c5c): the ice burst's hit, 200 ahead of it in the ice actions
    7/29, 7/41..44, 7/63. Default init / frame path of uShell003 (no effect: 0x101dfcc[108] = ffff, no sound:
    0x101e7c4[108] = -1); arm 0x9ab120(records 0x101f230, volumes 0x101efbc, 108, 31, 2) (0x101ddcc[2 x 108] = 2, 31).
  - uShell039 (vtable 0xe6e39c: init 0xc84c0c, frame 0xc84d40, kill 0xc84ff4; posted by 0x662728 from the strike
    processor 0x7ebaa8 with r1 = 1, i.e. Oroshi's strikes): records 0x102fbc8, volumes 0x102fbc0; record 0 = the
    first hit, record 1 (quest rank below 4) / 2 (rank 4 and up: G) the second (they differ only in byte 0x0b).
  - uShell054 (init 0xc92904, frame 0xc92ab4, kill 0xc92d18; posted by 7/57 0x7e9ee0 at the target): no hit (no
    0x9ab120 in its code), effects and sounds only.
The family shell\\em\\em011_01_shell01\\em011_01_01 = GU em011_00_shell01 (row 126 of the shell table 0x1763448, param
class EmBase01 = the core request's, C) under its path by same-length renames (the family path, the def's PEL path);
its HDS / HTS rebuilt from the 4U records above (Stygian Zinogre's hds_rule / hts_rule: the em089 rule, checked on GU's
own families there; the element byte 0x0c is copied: 0x81 on all four, Kirin's lightning uShell003 106 has 0x41 =
thunder, S: 0x81 = ice). The kind files stay GU's bytes: the module's classes read only the hit data. The def keeps
GU's sound\\pts\\em\\em011_00u (a shared file of the arc).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'stygian_zinogre', 'tools'))
from build_em057_01_arc import hds_rule, hts_rule, rec_4u, vol_4u   # noqa: E402

CODE_4U = os.path.join(ROOT, 'dump', '4u', 'exefs_v11', 'code.bin')      # MH4U v1.1 code, loaded at 0x100000
T_HDS, T_HTS, T_SHELL = 0x4EB68CEE, 0x5653C1B0, 0x4AA69872
SHELL_SRC = 'shell\\em\\em011_00_shell01\\em011_00_01'
SHELL_DST = 'shell\\em\\em011_01_shell01\\em011_01_01'
PEL_GU = 'effect\\pel\\em\\em011_00u'
PEL_U = 'effect\\pel\\em\\em011_01u'
SHELL_ROW = 126          # GU shell table row of em011_00_shell01 (file 0x89d1, param DTI 0x188cb88 = EmBase01; C)
U003 = (0x101f230, 0x101efbc)    # uShell003: record = subtype (dala_shell003.c)
U039 = (0x102fbc8, 0x102fbc0)    # uShell039 frame 0xc84e64 / 0xc84f34: r1 = [0xc84fc8] + 8, r2 = [0xc84fc8] (C)
# HDS entries in the module's order (module/em011_01.h OK_HDS_*), byte 0x19 = the HTS group of the same index
SHELL_HDS = [('ice burst (uShell003 108)', U003, 108),
             ('strike, first hit (uShell039 record 0)', U039, 0),
             ('strike, second hit below rank 4 (uShell039 record 1)', U039, 1),
             ('strike, second hit rank 4 and up (uShell039 record 2)', U039, 2)]
# 4U values the module's classes copy (asserted against the code here, so a wrong address fails the build)
CHECKS = [(0x101e7c4 + 8 * 108 + 4, '<i', -1),          # uShell003 108: no sound
          (0x101dfcc + 4 * 108, '<H', 0xffff),          # no effect
          (0x101ddcc + 2 * 108, '<BB', (2, 31))]        # arm b, a
FLOATS = {0xc84fcc: 20.0, 0xc84fe0: 100.0, 0xc84fe4: 360.0, 0xc84fe8: 60.0, 0xc84fec: 106.0,   # uShell039
          0xc92ce4: 1090.0, 0xc92cec: 420.0, 0xc92cf0: 70.0, 0xc92d08: 30.0, 0xc92d0c: 60.0,   # uShell054
          0x7ea044: 27.0, 0x7ee19c: 2.5}                                                     # 7/57, ice burst
T039 = (0xc84fb0, (46.0, 36.0, 46.0))           # uShell039's first-hit time per subtype (pointer, values)

# its code-posted effects of these shells (PEL u list 2 ids after CODE_FX's 3500..3504; group 46 elements, C):
# (id, 4U element, file, k = element mask bit or -1, the 4U post)
EFL_4U = 'effect\\efl\\em\\em035\\em035_%03d'
SHELL_FX = [
    (3505, 3, EFL_4U % 1, -1, 'uShell039 frame 0xc84e60: at its first-hit time, on the shell (mask -1)'),
    (3506, 4, EFL_4U % 2, 0, 'uShell039 init 0xc84cf8: subtype 0 (kinds 0..11, 14..), mask 1'),
    (3507, 4, EFL_4U % 2, 1, 'uShell039 init: subtype 2 (kinds 12 / 13), mask 2'),
    (3508, 9, EFL_4U % 11, -1, 'uShell039 kill 0xc85094: at the shell (mask -1)'),
    (3509, 12, EFL_4U % 202, -1, 'uShell054 init 0xc92a64: on the shell (mask -1)'),
    (3510, 10, EFL_4U % 200, -1, 'uShell054 frame 0xc92c58: 70 frames in, on the shell (mask -1)'),
    (3511, 11, EFL_4U % 201, -1, 'uShell054 kill 0xc92e44: at the shell (mask -1)'),
]


def code_4u():
    return open(CODE_4U, 'rb').read()


def check_code(code, notes):
    """the 4U constants module/em011_01_shell.c copies"""
    B = 0x100000
    for a, f, v in CHECKS:
        got = struct.unpack_from(f, code, a - B)
        assert (got[0] if len(got) == 1 else got) == v, ('4U value changed', hex(a), got)
    for a, v in FLOATS.items():
        assert struct.unpack_from('<f', code, a - B)[0] == v, ('4U float changed', hex(a))
    p = struct.unpack_from('<I', code, T039[0] - B)[0]
    assert struct.unpack_from('<3f', code, p - B) == T039[1], 'uShell039 first-hit times changed'
    notes.append('shells: 4U constants of uShell003 108 / uShell039 / uShell054 / 7/57 / the burst sounds checked')


def shell_hds_hts(code, gu_hds, gu_hts, notes):
    """our HDS / HTS (SHELL_HDS order) from the 4U records: hds_rule / hts_rule (Stygian's, the em089 rule)"""
    assert gu_hds[:4] == b'HDS\0' and gu_hts[:4] == b'HTS\0'
    n = struct.unpack_from('<I', gu_hts, 8)[0]
    tab = [struct.unpack_from('<II', gu_hts, 16 + 8 * k) for k in range(n)]
    recs = [gu_hts[o + 48 * j:o + 48 * (j + 1)] for c, o in tab for j in range(c)]
    hds, hts = [], []
    for k, (name, sh, i) in enumerate(SHELL_HDS):
        r4 = rec_4u(code, sh, i)
        assert r4[0x0c] == 0x81, ('element byte of %s' % name, hex(r4[0x0c]))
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
    """[(path, type, data)] of its family in GU's order (def last), from GU em011_00_shell01 (docstring)"""
    assert len(SHELL_SRC) == len(SHELL_DST) and len(PEL_GU) == len(PEL_U)
    src = [(p, t, d) for p, t, d in gents if p.startswith(SHELL_SRC)]
    by_t = {t: d for p, t, d in src if t in (T_HDS, T_HTS)}
    hds, hts = shell_hds_hts(code, by_t[T_HDS], by_t[T_HTS], notes)
    out = []
    for p, t, d in src:
        if t == T_SHELL:
            assert d.count(PEL_GU.encode()) == 1, 'def PEL path'
            d = d.replace(SHELL_SRC.encode(), SHELL_DST.encode()).replace(PEL_GU.encode(), PEL_U.encode())
            left = set(re.findall(rb'[ -~]*em011_00[ -~]*', d))
            assert left == {b'sound\\pts\\em\\em011_00u'}, left
        elif t == T_HDS:
            d = hds
        elif t == T_HTS:
            d = hts
        else:
            assert b'em011' not in d and b'shell\\' not in d, p
        out.append((SHELL_DST + p[len(SHELL_SRC):], t, d))
    assert out[-1][:2] == (SHELL_DST, T_SHELL) and sum(t == T_SHELL for _, t, _ in out) == 1, 'def not last'
    notes.append('shell family %s: %d files from GU %s (row %d, PEL %s); HDS / HTS: %d entries' % (
        SHELL_DST, len(out), SHELL_SRC, SHELL_ROW, PEL_U, len(SHELL_HDS)))
    return out


def code_fx():
    """[(EFL path, record dict)] for efl4u2gu effect_set extra2 (world records: the module posts them at the shell's
    point; the shells never move, so the 4U posts on the shell land on the same point, S)"""
    z = (0.0, 0.0, 0.0)
    return [(p, dict(id=i, joint=-1, k=k, pos=z, rot=z, scl=(1.0, 1.0, 1.0), world=True)) for i, _, p, k, _ in SHELL_FX]


def check_header(hdr_text, shell_file):
    """module/em011_01.h names the family by file ID and row, the HDS entries and the effect ids in our order"""
    assert int(re.search(r'OK_SHELL_FILE\s+(0x[0-9a-f]+)u', hdr_text).group(1), 16) == shell_file, \
        'em011_01.h OK_SHELL_FILE != the shell01 file ID'
    assert int(re.search(r'OK_SHELL_ROW\s+(\d+)u', hdr_text).group(1)) == SHELL_ROW, 'em011_01.h OK_SHELL_ROW'
    assert [int(x) for x in re.findall(r'OK_HDS_\w+ = (\d+)', hdr_text)] == list(range(len(SHELL_HDS))), \
        'em011_01.h OK_HDS_* != SHELL_HDS'
    ids = sorted(int(x) for x in re.findall(r'#define OK_EFX_\w+\s+(\d+)u', hdr_text))
    assert ids == list(range(3500, 3505)) + [i for i, *_ in SHELL_FX], ('em011_01.h OK_EFX_*', ids)

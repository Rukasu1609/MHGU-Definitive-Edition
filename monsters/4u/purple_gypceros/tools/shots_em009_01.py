"""shots_em009_01.py : Purple Gypceros' own 4U shots as copies of GU Gypceros' six shell families, for
build_em009_01_arc.py (module/em009_01_shots.c swaps each copy in for his requests). C = read in code /
data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.

4U (C, the phase-1 study and its verify, re-read 2026-11-30): Gypceros' class uEm009 runs both species and picks the
kind of every shot by species, so each 4U shot of his is its own kind with its own 40-B record:
  - uShell001 spit (helper 0x6fb968): Gypceros 29 / 108 / 115 / 21, Purple 30 / 109 / 116 / 22, all records 26 / 27:
    poison 50 (+0x10 bit 1, value +0x18) -> deadly poison 30 (+0x12 bit 0, value +0x18). Impact children: uShell003 42
    / 43 (the residue: poison 50 -> deadly poison 30) and uShell037 kinds 0 / 2 / 4 -> 1 / 3 / 5 (tables 0x1019c60 /
    0x1019a70).
  - uShell012 (7/23, 0x6fddfc mode 2): 18 / 48 -> 19 / 49, records 16 / 33 -> 17 / 34: poison 50 -> deadly poison 75;
    children uShell037 0 / 2 / 4 -> 1 / 3 / 5 (tables 0x10286dc / 0x10287f0). Aimed at the target less 350 (em 9) /
    480 (else) times his size along his facing (literals 0x6fe198 / 0x6fe194).
  - uShell037 gas clouds (vtable 0xe6e2bc, ctor 0xc8459c, init 0xc836a8): kind -> record 0x102f998, records
    0x102f830, volumes 0x102f808 (record +0x19). Gypceros' even kinds poison 50, his odd kinds deadly poison 25 (1 /
    3) and 50 (5 / 7); kinds 1 / 3 on volume 1 (bone 1001 r300) where Gypceros' are on volume 0 (r150). The cloud's
    drift +0x278 = table 0x102f7c0[kind * 2 + byte +0xf3] (0xc83d48), +0xf3 = request byte 2 = 1 when the impact
    ground is flatter than the slope limit (uShell001 0xc4f75c / uShell012 0xc62bb4: 5 degrees for his kinds, 10 for
    Gypceros' 29 / 108 / 18 / 48): kind 0 600 / 300 (flat), kind 1 700 / 200, kinds 2 / 4 / 6 600, kinds 3 / 5 / 7 700.
  - mode 0 of 0x6fddfc (7/25, 7/35 ..): the angle by index from 0xfd40bc {u16 frame, Gypceros, Purple}: index 3 =
    10923 / 9648 (60 / 53 degrees), indexes 0..2 equal.
GU (C): uEm009_00's slot 86 d56094 preloads the families 118..123 for any variant, its class posts 118 (d592a4, d58838,
d5e044), 119 (d5d57c, slot 130) and 120 (d5e384 mode 2, skipped for variant 1: module/em009_01_shots.c), its shell
classes post 119 / 121 / 122 / 123 with the shot's owner (0x4a1b6c; d62c74 d62f9c d633ac d63c48 d63fa8 d643b8 d64838).
GU's def of a family names its kind files (ef / snd / hit / sh), its PEL u, its hit data and hit sizes by path (XFS,
NUL-terminated). Every HDS entry of these families is Gypceros' 4U record converted (bytes 0..0x23, +0x12 & 3, its level
in +0x2c; +0x19 = GU's HTS group, +0x1c GU's) or GU's own (shell00 entry 1, shell01 entries 1..3), so each copy = GU's
def with his PEL u (effects_em009_01.py), his hit data and, where 4U's numbers differ, his hit sizes and kind
parameters (sh FUPs: GU kept 4U's literals there, matched value for value below):
  shell00 (118) entry 0 = 4U record 26 -> his 27; entry 1 (GU's own, window 0 + 1000: kinds 12..14, the 7/70..82 shots)
          takes record 27's status; kind 3 (mode 0 index 3; sh +64 = 60.0 = 4U's 10923) -> 53.0 (his 9648). Kind 9
          (index 3 with d592a4's flag) is posted by no caller (all four pass r2 = 0) and stays GU's.
  shell01 (119) entry 0 = uShell003 42 -> his 43 (kind 0, the residue); entries 1..3 (the flash) stay GU's.
  shell13 (120) entries 0 / 1 = uShell012 records 16 / 33 (kinds 0 / 1 = below G / G, d5e4b8 / d5e540) -> 17 / 34; sh
          +92 = 350.0 = 4U's em-9 aim distance -> 480.0 (both kinds; the other floats are 0x6fddfc's literals too:
          20, 0.0152, -0.75, 200, 1500, 35, 700, 830).
  shell44 (121) entry 0 = uShell037 record 0 -> his record 1; HTS group 0 = 4U volume 0 (r150) -> volume 1 (r300); sh
          +20 = float param 0 = the drift: GU's cloud class (request 0x422ca8, ctor 0x422ce8; params read by d6451c)
          copies it to +0x15f0 (0x423074) and scales it by the remaining part of param 1 (70 = the record's window)
          into +0x15ec (0x423310..0x423354), 4U's +0x278 -> +0x27c at 0xc84080..0xc840b4 (C). Kind 0 (below G,
          d62cc0 / d63ccc's rank test) 300 = 4U kind 0 on flat ground -> his kind 1's 200, kind 1 (G) 600 = 4U kind 2
          -> his kind 3's 700. GU has no flat / sloped split there (4U's kind 0 on sloped ground, 600, is lost for
          Gypceros: GU's change, left alone). His kind 1 on sloped ground drifts 700, as his kind 3 on any ground:
          module/em009_01_shots.c (section 4) writes that value into the param of a cloud his sloped post makes
          (check_module asserts its constant), so his copies need no data for it.
  shell52 (122) entry 0 = uShell037 record 7 (kind 4) -> his 8 (kind 5).
  shell53 (123) entry 0 = uShell037 record 4 (kind 6) -> his 5 (kind 7).
GU's kinds keep their effects, timing and children; GU's kind files the copies do not change stay GU's (shared
paths). The status bytes follow GU's own deadly-poison entries (Dreadqueen Rathian em001_04, Nerscylla em070_00: +0x10
0, +0x12 bit 0, the value in +0x18, 4U's value 1:1, asserted in check_gu_status): deadly poison = +0x12 bit 0 is S.
4U's +0x1c 28 -> 29 (uShell003 43) stays GU's 8: 4U's 28 / 29 mark records with and without status alike (S).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack   # noqa: E402
from romfs import RomFS   # noqa: E402

MEM4 = open(os.path.join(paths.DUMP_4U, 'exefs_v11', 'mem.bin'), 'rb').read()
BASE4 = 0x100000
T_HDS, T_HTS, T_DEF, T_FUP = 0x4EB68CEE, 0x5653C1B0, 0x4AA69872, 0x496F8F22
PEL_GU, PEL_OURS = 'effect\\pel\\em\\em009_00u', 'effect\\pel\\em\\em009_01u'
# 4U shell attack data (C): (kind -> record index table or None = record by subtype, 40-B records, volume pointer table)
U001 = (0x101ae30, 0x1019f30, None)        # uShell001 (shots_seltas.py U001_RECT / U001_REC)
U003 = (None, 0x101f230, 0x101efbc)        # uShell003 (dala_shell003.c)
U012 = (0x10290b0, 0x1028958, 0x1028904)   # uShell012 init 0xc61a84
U037 = (0x102f998, 0x102f830, 0x102f808)   # uShell037 init 0xc836a8 (G-rank Crimson Fatalis' U037)
ANGLES = 0xfd40bc                          # 0x6fddfc mode 0: {u16 frame, Gypceros angle, his angle} by index
AIM_GYP, AIM_HIS = 0x6fe198, 0x6fe194      # 0x6fdffc: f32 350 (em 9) / 480 (else), x size
DRIFT = 0x102f7c0                          # uShell037 0xc83d48: f32 [kind * 2 + byte +0xf3]
STATUS = (0x10, 0x11, 0x12, 0x13, 0x18)    # status flags / value of a hit record (+0x12 as & 3, the rest as is)
GU_STATUS2 = 0x14                          # GU's second status bitfield (shots_seltas.py), kept GU's
SH_ANGLE, SH_AIM, SH_DRIFT = 64, 92, 20    # f32 offsets in the sh FUPs of shell00 / shell13 / shell44


def u32(a): return struct.unpack_from('<I', MEM4, a - BASE4)[0]
def f32(a): return struct.unpack_from('<f', MEM4, a - BASE4)[0]


def rec(table, kind):
    """the 40-B record of a 4U kind (or subtype)"""
    it, rt, _ = table
    i = u32(it + 4 * kind) if it else kind
    return MEM4[rt + 40 * i - BASE4:rt + 40 * i + 40 - BASE4]


def rec_index(table, kind):
    return u32(table[0] + 4 * kind) if table[0] else kind


def vol(table, kind):
    """the one 40-B hit-size record of a kind's volume (the next record is the 0xFFFF end)"""
    p = u32(table[2] + 4 * rec(table, kind)[0x19]) - BASE4
    assert struct.unpack_from('<H', MEM4, p + 40)[0] == 0xFFFF, (hex(table[2]), kind)
    return MEM4[p:p + 40]


def deg(a16): return round(a16 * 360 / 65536)


def angle_row(k):
    """{frame, Gypceros, his} of index k, the angles as signed 16-bit turns (65536 = 360 degrees; 63717 = -10)"""
    return struct.unpack_from('<Hhh', MEM4, ANGLES + 6 * k - BASE4)


def drift(kind, flat): return struct.unpack_from('<f', MEM4, DRIFT + 4 * (kind * 2 + flat) - BASE4)[0]


def check_4u():
    """the 4U facts the families stand on (docstring)"""
    for t, pairs, recs in ((U001, ((29, 30), (108, 109), (115, 116), (21, 22)), (26, 27)),
                           (U012, ((18, 19),), (16, 17)), (U012, ((48, 49),), (33, 34)),
                           (U037, ((0, 1), (2, 3)), (0, 1)), (U037, ((4, 5),), (7, 8)), (U037, ((6, 7),), (4, 5))):
        for g, h in pairs:
            assert (rec_index(t, g), rec_index(t, h)) == recs, ('4U kind -> record', hex(t[1]), g, h)
    d = lambda a, b: [i for i in range(40) if a[i] != b[i]]
    assert d(rec(U001, 29), rec(U001, 30)) == [0x10, 0x12, 0x18], 'uShell001 26 -> 27'
    assert d(rec(U012, 18), rec(U012, 19)) == d(rec(U012, 48), rec(U012, 49)) == [0x10, 0x12, 0x18], 'uShell012'
    assert d(rec(U003, 42), rec(U003, 43)) == [0x10, 0x12, 0x18, 0x1c], 'uShell003 42 -> 43'
    assert d(rec(U037, 0), rec(U037, 1)) == [0x10, 0x12, 0x18, 0x19], 'uShell037 0 -> 1'
    assert d(rec(U037, 4), rec(U037, 5)) == d(rec(U037, 6), rec(U037, 7)) == [0x10, 0x12], 'uShell037 4 / 6'
    for g, h, val in ((29, 30, 30), (21, 22, 30)):
        assert rec(U001, g)[0x10] == 2 and rec(U001, h)[0x10] == 0 and rec(U001, h)[0x12] & 3 == 1 and \
            rec(U001, h)[0x18] == val, 'his spit: deadly poison 30'
    assert (rec(U012, 19)[0x12] & 3, rec(U012, 19)[0x18]) == (1, 75)
    assert (rec(U003, 43)[0x12] & 3, rec(U003, 43)[0x18]) == (1, 30)
    assert [(rec(U037, k)[0x12] & 3, rec(U037, k)[0x18]) for k in (1, 3, 5, 7)] == [(1, 25), (1, 25), (1, 50), (1, 50)]
    v0, v1 = vol(U037, 0), vol(U037, 1)
    assert d(v0, v1) and set(d(v0, v1)) <= set(range(0x0c, 0x10)), 'uShell037 volumes 0 / 1 differ only in radius'
    radius = lambda v: struct.unpack_from('<f', v, 0x0c)[0]
    assert (struct.unpack_from('<H', v0, 0)[0], radius(v0), radius(v1)) == (1001, 150.0, 300.0)
    assert all(vol(U037, k) == v0 for k in (2, 4, 5, 6, 7)) and vol(U037, 3) == v1
    rows = [angle_row(k) for k in range(4)]
    assert all(r[1] == r[2] for r in rows[:3]) and rows[3][1:] == (10923, 9648), rows
    assert (f32(AIM_GYP), f32(AIM_HIS)) == (350.0, 480.0)
    assert (drift(0, 1), drift(0, 0), drift(1, 1), drift(1, 0)) == (300.0, 600.0, 200.0, 700.0)
    assert drift(2, 0) == drift(2, 1) == 600.0 and drift(3, 0) == drift(3, 1) == 700.0
    assert drift(1, 0) == drift(3, 0), 'his kind 1 on a slope drifts as his kind 3 (module/em009_01_shots.c section 4)'


def check_gu_status(R):
    """GU's own deadly-poison shell entries (+0x12 bit 0): +0x10 0, the value in +0x18 (the layout our copies take)"""
    seen = 0
    for arc in ('/nativeNX/arc/enemy/em001_04.arc', '/nativeNX/arc/enemy/em070_00.arc'):
        for p, t, d in arcpack.read(R.read(arc))[1]:
            if t != T_HDS or 'shell' not in p: continue
            for k in range(struct.unpack_from('<I', d, 8)[0]):
                e = d[16 + 56 * k:72 + 56 * k]
                if e[0x12] & 1:
                    assert e[0x10] == 0 and e[0x18], (p, k)
                    seen += 1
    assert seen == 3, 'GU\'s deadly-poison entries (em001_04 1, em070_00 2) changed: %d' % seen


def entry(d, k):
    n = struct.unpack_from('<I', d, 8)[0]
    assert d[:4] == b'HDS\0' and len(d) == 16 + 56 * n and k < n
    return d[16 + 56 * k:72 + 56 * k]


def conv_same(g, r4):
    """GU entry g = 4U record r4 converted (bytes 0..0x23 but +0x19 / +0x1c, +0x12 & 3, +0x2c = the level)"""
    return all(g[i] == (r4[i] & 3 if i == 0x12 else r4[i]) for i in range(0x24) if i not in (0x19, 0x1c)) and \
        g[0x2c] == r4[0x12] >> 2


def his_entry(g, gyp, his, notes, what):
    """GU's entry of Gypceros' 4U record with his record's status bytes"""
    assert conv_same(g, gyp), ('GU entry is not 4U\'s record converted', what)
    e = bytearray(g)
    for i in STATUS:
        e[i] = his[i] & 3 if i == 0x12 else his[i]
    assert e[0x2c] == his[0x12] >> 2, ('the level changes', what)
    assert conv_same(bytes(e), his)
    notes.append('  %s: status %s -> %s' % (what, ' '.join('%02x' % g[i] for i in STATUS),
                                            ' '.join('%02x' % e[i] for i in STATUS)))
    return bytes(e)


def status_entry(g, gyp, his, notes, what):
    """GU's own entry (no 4U record behind it) that carries Gypceros' status: his status instead"""
    assert all(g[i] == (gyp[i] & 3 if i == 0x12 else gyp[i]) for i in STATUS), \
        ('GU entry without Gypceros\' status', what)
    e = bytearray(g)
    for i in STATUS:
        e[i] = his[i] & 3 if i == 0x12 else his[i]
    notes.append('  %s (GU\'s own): status %s -> %s' % (what, ' '.join('%02x' % g[i] for i in STATUS),
                                                      ' '.join('%02x' % e[i] for i in STATUS)))
    return bytes(e)


def his_hds(gu, hits, own, notes, fam):
    d = bytearray(gu)
    for k, (table, g, h) in hits.items():
        what = 'shell%s HDS %d' % (fam, k)
        d[16 + 56 * k:72 + 56 * k] = his_entry(entry(gu, k), rec(table, g), rec(table, h), notes, what)
    for k, (table, g, h) in own.items():
        what = 'shell%s HDS %d' % (fam, k)
        d[16 + 56 * k:72 + 56 * k] = status_entry(entry(gu, k), rec(table, g), rec(table, h), notes, what)
    return bytes(d)


def his_hts(gu, notes):
    """shell44: GU's one group (4U uShell037 volume 0, r150) with volume 1's radius (his kinds 1 / 3, r300)"""
    assert gu[:4] == b'HTS\0' and struct.unpack_from('<I', gu, 8)[0] == 1
    c, o = struct.unpack_from('<II', gu, 16)
    assert c == 1 and len(gu) == o + 48
    g, v0, v1 = gu[o:o + 48], vol(U037, 0), vol(U037, 1)
    assert g[0:0x0a] == v0[0:0x0a] and g[0x0c:0x28] == v0[0x0c:0x28], 'GU shell44 HTS is not 4U uShell037 volume 0'
    d = bytearray(gu)
    d[o + 0x0c:o + 0x10] = v1[0x0c:0x10]
    notes.append('  shell44 HTS group 0: radius %g -> %g (4U uShell037 volume 1)' % (
        struct.unpack_from('<f', g, 0x0c)[0], struct.unpack_from('<f', d, o + 0x0c)[0]))
    return bytes(d)


def his_sh(gu, at, old, new, notes, what):
    assert len(gu) in (44, 96) and gu[:4] == b'FUP\0' and struct.unpack_from('<f', gu, at)[0] == old, (what, old)
    d = bytearray(gu)
    struct.pack_into('<f', d, at, new)
    notes.append('  %s +%d: %g -> %g' % (what, at, old, new))
    return bytes(d)


def sh_changes():
    """{(family, kind file): (offset, GU's value, his value)} from the 4U tables (docstring)"""
    a3 = angle_row(3)
    out = {('00', 'sh003'): (SH_ANGLE, float(deg(a3[1])), float(deg(a3[2])))}
    for k in ('sh000', 'sh001'):
        out[('13', k)] = (SH_AIM, f32(AIM_GYP), f32(AIM_HIS))
    out[('44', 'sh000')] = (SH_DRIFT, drift(0, 1), drift(1, 1))        # below G: 4U kind 0 / 1 on flat ground
    out[('44', 'sh001')] = (SH_DRIFT, drift(2, 0), drift(3, 0))        # G: 4U kind 2 / 3
    return out


def check_gu_sh(G):
    """GU's sh values equal the 4U literals (the angles of all four mode-0 indexes, the 7/23 literals)"""
    sh = lambda f, k: G[('shell\\em\\em009_00_shell%s\\em009_00_%s_%s' % (f, f, k), T_FUP)]
    for k in range(4):
        assert struct.unpack_from('<f', sh('00', 'sh%03d' % k), SH_ANGLE)[0] == deg(angle_row(k)[1]), k
    s13 = struct.unpack_from('<24f', sh('13', 'sh000'), 0)
    for v in (20.0, -0.75, 200.0, 1500.0, 35.0, 700.0, 830.0, 350.0):
        assert v in s13, ('GU shell13 sh000 lacks the 4U literal', v)
    assert abs(struct.unpack_from('<f', sh('13', 'sh000'), 48)[0] - f32(0x6fe1a4)) < 1e-6


def check_module():
    """module/em009_01_shots.c section 4 writes 4U's sloped-ground drift of his kinds 1 / 3 as a constant"""
    src = os.path.join(os.path.dirname(HERE), 'module', 'em009_01_shots.c')
    with open(src, encoding='utf-8') as f:
        m = re.search(r'#define DRIFT_SLOPE_4U +([0-9.]+)f', f.read())
    assert m and float(m.group(1)) == drift(1, 0) == drift(3, 0), 'em009_01_shots.c DRIFT_SLOPE_4U is not 4U\'s'


# the families: GU shell id, family number, {GU HDS entry: (4U table, Gypceros' kind, his kind)} of entries that are
# 4U records, the same for GU's own entries that only carry the status, whether the HTS changes, the module's file ID
FAMILIES = [
    dict(id=118, fam='00', hits={0: (U001, 29, 30)}, own={1: (U001, 29, 30)}, hts=False, fid=0x10d8a),
    dict(id=119, fam='01', hits={0: (U003, 42, 43)}, own={}, hts=False, fid=0x10d8b),
    dict(id=120, fam='13', hits={0: (U012, 18, 19), 1: (U012, 48, 49)}, own={}, hts=False, fid=0x10d8c),
    dict(id=121, fam='44', hits={0: (U037, 0, 1)}, own={}, hts=True, fid=0x10d8d),
    dict(id=122, fam='52', hits={0: (U037, 4, 5)}, own={}, hts=False, fid=0x10d8e),
    dict(id=123, fam='53', hits={0: (U037, 6, 7)}, own={}, hts=False, fid=0x10d8f),
]


def files(G, fid_next, notes):
    """(arc entries in load order: each family's own kind files, hit data and sizes, then its def; [(path, type)] of
    the defs, which get file IDs after the manifest's from fid_next). G = GU em009_00.arc {(path, type): bytes}."""
    check_4u()
    check_gu_status(RomFS(paths.GU_ROMFS))
    check_gu_sh(G)
    check_module()
    sh = sh_changes()
    out, extra = [], []
    for f in FAMILIES:
        gp, op = 'shell\\em\\em009_00_shell%s\\em009_00_%s' % (f['fam'], f['fam']), \
            'shell\\em\\em009_01_shell%s\\em009_01_%s' % (f['fam'], f['fam'])
        assert len(gp) == len(op)
        notes.append('own shot family for GU shell %d (em009_00_shell%s):' % (f['id'], f['fam']))
        d = G[(gp, T_DEF)]
        renames = [(PEL_GU, PEL_OURS)]
        own = [(gp + '_hitdata', T_HDS, his_hds(G[(gp + '_hitdata', T_HDS)], f['hits'], f['own'], notes, f['fam']))]
        if f['hts']:
            own.append((gp + '_hitsize', T_HTS, his_hts(G[(gp + '_hitsize', T_HTS)], notes)))
        for (fam, k), (at, old, new) in sorted(sh.items()):
            if fam == f['fam']:
                new_sh = his_sh(G[(gp + '_' + k, T_FUP)], at, old, new, notes, 'shell%s %s' % (fam, k))
                own.insert(0, (gp + '_' + k, T_FUP, new_sh))
        for p, t, data in own:
            renames.append((p, p.replace(gp, op)))
            out.append((p.replace(gp, op), t, data))
        for a, b in renames:
            assert len(a) == len(b) and d.count(b'\0' + a.encode('ascii') + b'\0') == 1, ('def path', gp, a)
            d = d.replace(b'\0' + a.encode('ascii') + b'\0', b'\0' + b.encode('ascii') + b'\0')
        assert PEL_GU.encode('ascii') not in d and d.count(op.encode('ascii')) == len(own)
        out.append((op, T_DEF, d))
        assert fid_next + len(extra) == f['fid'], \
            ('module/em009_01_shots.c expects file ID 0x%x for %s' % (f['fid'], op))
        extra.append((op, T_DEF))
        notes.append('  def %s (file ID 0x%x): GU\'s on %s, own %s' % (op, f['fid'], PEL_OURS,
                                                                      [p.split('_')[-1] for p, _, _ in own]))
    return out, extra

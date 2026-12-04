"""shots_apex.py : Apex Deviljho's own shell family em043_03_shell04 (a copy of GU Deviljho's family 04, the stomp
shockwaves, with the two kinds GU's class posts for an Apex and the family lacks) for build_apex_arc.py; swapped in for
his posts by the core (module/shellswap.c, monsters/apex/module/apex_shells.c). C = read in code / data, S = strong.

GU (C): uEm043_00's 7/49 / 7/50 (0xe7f1ac: GU's 7/6 / 7/7 alike) post a family-04 shell on [this+0xcacc] (row 213 for
variants other than Savage's, setup 0xe75948) with kind 0, or kind 1 (7/6, 7/7) / 2 (7/49, 7/50) when Savage or Apex
(0xa1fc8(rec, 0x20)). Family 04 of GU Deviljho (em043_00_shell04) holds kind 0 only (slots 1 / 2 empty), so an Apex's
stomp posted nothing: no hit (issue #67). GU caches one def per shell row for every monster (0x48c388) and a GU
Deviljho can share his quests, so row 213 stays GU's: every request of it he owns takes this copy.
4U (C): 0x80ebd0 posts uShell026 (0x662348) kind 0, or 1 / 2 when Apex (0x936418(m, 0x20)) or rec+0x1c0 == 43. The
uShell026 init 0xc7879c reads per kind only its attack record (0x102d618 + 40 * kind, volume 0x102d5f0[byte 0x19]),
the floats 0x102d870 / 0x102d8ac / 0x102d924 and sound 220 for kinds 0..2: records 0..2 differ only in their volume,
radius 200 / 240 / 360 = GU's family-04 HDS entries 0..2 and HTS groups 0..2 (both already in GU's family), and
0x102d870 = 1000 / 1200 / 1700 = the float at +40 of GU's sh file. So kind k = GU's kind-0 files with the sh float
0x102d870[k] and the hit file's HDS entry k; GU Savage's sh001 / sh002 / hit001 / hit002 are those bytes (asserted).
Effects: GU Savage's kind 2 posts PEL u record 70 (Savage's own EFL em043_05_002, an MHX file), which GU Deviljho's
PEL u lacks; 4U's uShell026 has no effect per kind (S), so every kind posts Deviljho's record 60 (the ef000 bytes =
Savage's ef001). Sound: the snd000 bytes (220, = Savage's snd001 / snd002).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'red_khezu', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'azure_rathalos', 'tools'))
import arcpack                                      # noqa: E402 (tools/, on the path of build_apex_arc.py)
import shots_em003_01 as rk                         # noqa: E402 (4U code: rk.code_4u, its base)
import shots_em002_01 as ar                         # noqa: E402 (family def helpers)

T_SHELL, T_FUP, T_EF = ar.T_SHELL, ar.T_FUP, ar.T_EF
FAM = ('shell\\em\\em043_00_shell04\\em043_00_04', 'shell\\em\\em043_03_shell04\\em043_03_04')
SAVAGE = ('/nativeNX/arc/enemy/em043_05.arc', 'shell\\em\\em043_05_shell04\\em043_05_04')
SHELL_ID = 213                                      # GU shell table row of em043_00_shell04 (0xe75948, variant 0)
KINDS = (1, 2)
U026_REC, U026_VOL = 0x102d618, 0x102d5f0           # 4U uShell026 records (kind) / volume pointers
U026_SH = 0x102d870                                 # 4U uShell026 float per kind = GU sh +40
SH_AT, HIT_AT = 40, 0x14                            # GU sh float, hit file HDS entry


def u4(code, a, fmt='<I'):
    return struct.unpack_from(fmt, code, a - rk.CODE_4U_BASE)[0]


def family(rom, gents, notes):
    """[(path, type, data)] of the copy in GU's entry order, def last"""
    code = rk.code_4u()
    src, dst = FAM
    fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
    F = {(p[len(src):], t): d for p, t, d in fam}
    assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, 'em043_00_shell04: def not last'
    h, objs = ar.def_list(F[('', T_SHELL)])
    assert len(objs) == 3 and not ar.is_null(objs[0]) and all(ar.is_null(objs[k]) for k in KINDS), 'GU family 04 slots'
    # 4U: records 0..2 differ only in their volume (= kind), radius = GU's HTS group of the same index
    rec = [code[U026_REC + 40 * k - rk.CODE_4U_BASE:][:40] for k in range(3)]
    assert all(r[0x19] == k and r[:0x19] + r[0x1a:] == rec[0][:0x19] + rec[0][0x1a:] for k, r in enumerate(rec)), \
        '4U uShell026 records 0..2 changed'
    hds = ar.hds_entries(F[('_hitdata', ar.T_HDS)])
    hts = F[('_hitsize', 0x5653C1B0)]
    for k in range(3):
        assert hds[k][0x19] == k and hds[k][:0x19] + hds[k][0x1a:] == hds[0][:0x19] + hds[0][0x1a:], ('GU HDS', k)
        vol = u4(code, U026_VOL + 4 * k)
        assert u4(code, vol + 12, '<f') == struct.unpack_from('<f', hts, 0x28 + 48 * k + 12)[0], ('volume radius', k)
    sh0, hit0 = F[('_sh000', T_FUP)], F[('_hit000', T_FUP)]
    assert struct.unpack_from('<f', sh0, SH_AT)[0] == u4(code, U026_SH, '<f') and ar.fup_ints(hit0) == [0]
    assert ar.fup_ints(F[('_snd000', T_FUP)]) == [220, 1980], 'GU snd000 is not sound 220'
    sav = {(p, t): d for p, t, d in arcpack.read(rom.read(SAVAGE[0]))[1] if p.startswith(SAVAGE[1])}
    extra, slots = [], {}
    for k in KINDS:
        sh, hit = bytearray(sh0), bytearray(hit0)
        struct.pack_into('<f', sh, SH_AT, u4(code, U026_SH + 4 * k, '<f'))
        struct.pack_into('<i', hit, HIT_AT, k)
        assert ar.fup_ints(bytes(hit)) == [k]
        assert bytes(sh) == sav[(SAVAGE[1] + '_sh%03d' % k, T_FUP)] and bytes(hit) == sav[(SAVAGE[1] + '_hit%03d' % k, T_FUP)], \
            ('GU Savage kind %d is not 4U uShell026 %d' % (k, k))
        slots[k] = ar.kind_object(objs[0], src, src, 0, k)
        assert slots[k] == ar.kind_object(ar.def_list(sav[(SAVAGE[1], T_SHELL)])[1][k], SAVAGE[1], src, k, k), \
            ('GU Savage ShellInfo %d' % k)
        for s, T, data in (('ef', T_EF, F[('_ef000', T_EF)]), ('snd', T_FUP, F[('_snd000', T_FUP)]),
                           ('hit', T_FUP, bytes(hit)), ('sh', T_FUP, bytes(sh))):
            extra.append(('_%s%03d' % (s, k), T, data))
    d = ar.def_with(F[('', T_SHELL)], slots).replace(src.encode(), dst.encode())
    left = set(re.findall(rb'[ -~]*em043_0[0-9][ -~]*', d)) - set(re.findall(rb'[ -~]*em043_03[ -~]*', d))
    assert left == {b'effect\\pel\\em\\em043_00u', b'sound\\pts\\em\\em043_00u', b'sound\\se\\em\\em043_00\\snd_em043_00'}, left
    files = []
    for p, t, data in fam[:-1]:
        assert b'em043' not in data and b'shell\\' not in data, p
        files.append((dst + p[len(src):], t, data))
    files += [(dst + suf, t, data) for suf, t, data in extra]
    files.append((dst, T_SHELL, d))
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    notes.append('shell family %s: GU %s (row %d) + kinds %s = 4U uShell026 kinds (sh float, HDS entry), ef / snd of '
                 'kind 0 (%d files, def %d -> %d bytes)' % (dst, src, SHELL_ID, list(KINDS), len(files),
                                                            len(F[('', T_SHELL)]), len(d)))
    return files

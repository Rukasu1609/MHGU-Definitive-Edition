"""shots_apex.py : Apex Deviljho's own shell family em043_03_shell04 (a copy of GU Deviljho's family 04, the stomp
shockwaves, with the two kinds GU's class posts for an Apex and the family lacks) for build_apex_arc.py; swapped in for
his posts by the core (module/shellswap.c, monsters/4u/apex/module/apex_shells.c). C = read in code / data, S = strong.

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
Effects (C): 4U's uShell026 posts none for kinds 0..2 (init 0xc7879c: sound 220 only; update 0xc78a2c: effect and
sounds 212 / 205 for kinds 5..14 only; ctor 0xc794f0). 4U's stomp look comes from its motions 0x219 / 0x21a (set by
0x80ebd0 for every kind): MEF 37 (em042_003) and 62 (em043_001, Savage's file, which only the Apex and Savage arcs
carry). GU replaced those with its own effects: the PSL's list-1 record 203 (em043_00_003) and the shell's ef
(cParam {list, id}), which GU's uShellEmBase04 (slot 87 0x400f44) posts once from the PEL u its def names, then
moves with the shell. GU Savage converts the same 4U kinds (sh / hit / ShellInfo asserted above): kind 1 posts record
60 (em043_00_004_s), kind 2 record 70 (its own em043_05_002_s) for the wave that runs to 1700 instead of 1000. Our
kind 2 posted 60, the effect sized for kind 0, so the Apex big stomp's look ended before its hit (S, Discord report).
Now both kinds take Savage's ef files, the def names his own PEL u (em043_03u), and effects() adds record 70 =
Deviljho's 60 (Savage's 60 / 70 differ from it only in their height) on Savage's EFL. GU Deviljho's arc already
holds every file that EFL uses. Not ported (S): 4U's MEF 62, em043_001 on both Apex stomp motions; GU has no
conversion of that file. Sound: the snd000 bytes (220, = Savage's snd001 / snd002).

Breath (em043_03_shell01, a copy of GU's family 01, row 212), C: 4U's breath 0x80f918(this, mode, 0, apex) ->
0x817efc posts at frame 128 (96 for motions 0x21d / 0x227) uShell003 record 80, or 241 when Apex; GU's twin 0xe7cb10
posts family-01 kind 4 (= 4U 80: GU's HDS 3 = hds_rule(80), asserted) and nothing when Apex (r9 = 1): GU has no kind
for 241, which is 80 with a 10-frame window (byte 2) instead of 4. Kind 5 = kind 4's files hitting with HDS 4 =
hds_rule(241). When Apex, 4U also arms two WORK slots that its 0x817420 steps every 10 frames: 8 uShell003 hits
(record 200, 151 in state 4: the same bytes, asserted) at 780 + 450 k ahead, on the ground. GU's twin 0xe771dc steps
the slots and dropped the posts: HDS 5 = hds_rule(200) with HTS group 4 (sphere r300), armed by the module's own
shell (monsters/4u/apex/module/apex_shells.c). Their effect (83, 20) and sound 219 are not ported: no GU file for the
effect (the regular breath's look, the maintainer: same visual), and 219 is in neither Deviljho's 4U request list
(snd_em042) nor GU's (S: 4U plays nothing).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
for _d in ('red_khezu', 'azure_rathalos', 'stygian_zinogre', 'tidal_najarala'):
    sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', _d, 'tools'))
import arcpack, efl4u2gu, paths                     # noqa: E402 (tools/, on the path of build_apex_arc.py)
from romfs import RomFS                             # noqa: E402 (paths.GU_PY, on the path of build_apex_arc.py)
import shots_em003_01 as rk                         # noqa: E402 (4U code: rk.code_4u, its base, rk.U003)
import shots_em002_01 as ar                         # noqa: E402 (family def helpers)
from build_em057_01_arc import hds_rule, hts_rule, rec_4u, vol_4u   # noqa: E402 (the em089 record rule)
from build_em068_01_arc import extend_def           # noqa: E402 (a def with more kinds)

T_SHELL, T_FUP, T_EF, T_HDS, T_HTS = ar.T_SHELL, ar.T_FUP, ar.T_EF, ar.T_HDS, ar.T_HTS
FAM = ('shell\\em\\em043_00_shell04\\em043_00_04', 'shell\\em\\em043_03_shell04\\em043_03_04')
SAVAGE = ('/nativeNX/arc/enemy/em043_05.arc', 'shell\\em\\em043_05_shell04\\em043_05_04')
SHELL_ID = 213                                      # GU shell table row of em043_00_shell04 (0xe75948, variant 0)
KINDS = (1, 2)
U026_REC, U026_VOL = 0x102d618, 0x102d5f0           # 4U uShell026 records (kind) / volume pointers
U026_SH = 0x102d870                                 # 4U uShell026 float per kind = GU sh +40
SH_AT, HIT_AT = 40, 0x14                            # GU sh float, hit file HDS entry
EF_ID_AT = 413                                      # GU ef file: its PEL u record (cParam id)
PEL_U = ('effect\\pel\\em\\em043_00u', 'effect\\pel\\em\\em043_03u')   # GU Deviljho's PEL u / his own (field 17)
SAV_PEL = 'effect\\pel\\em\\em043_05u'
REC_KIND0, REC_KIND2 = 60, 70                       # PEL u list-2 records of kinds 0 / 1 and of kind 2 (GU Savage)
FAM01 = ('shell\\em\\em043_00_shell01\\em043_00_01', 'shell\\em\\em043_03_shell01\\em043_03_01')
SHELL01_ID = 212                                    # GU shell table row of em043_00_shell01 (0xe75948, variant 0)
KIND_MOUTH = 5                                      # his family-01 kind of 4U uShell003 241 (apex_shells.c)
HDS_MOUTH, HDS_LINE = 4, 5                          # his family-01 HDS entries of 4U 241 / 200 (apex_shells.c)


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
    ef0 = F[('_ef000', T_EF)]
    assert struct.unpack_from('<i', ef0, EF_ID_AT)[0] == REC_KIND0, 'GU ef000 is not PEL u record 60'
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
        ef = sav[(SAVAGE[1] + '_ef%03d' % k, T_EF)]
        assert ef[:EF_ID_AT] + ef[EF_ID_AT + 4:] == ef0[:EF_ID_AT] + ef0[EF_ID_AT + 4:] and \
            struct.unpack_from('<i', ef, EF_ID_AT)[0] == (REC_KIND2 if k == 2 else REC_KIND0), ('GU Savage ef%03d' % k)
        for s, T, data in (('ef', T_EF, ef), ('snd', T_FUP, F[('_snd000', T_FUP)]),
                           ('hit', T_FUP, bytes(hit)), ('sh', T_FUP, bytes(sh))):
            extra.append(('_%s%03d' % (s, k), T, data))
    d = ar.def_with(F[('', T_SHELL)], slots).replace(src.encode(), dst.encode())
    assert d.count(PEL_U[0].encode() + b'\0') == 1
    d = d.replace(PEL_U[0].encode() + b'\0', PEL_U[1].encode() + b'\0')     # his PEL u holds record 70 (effects())
    left = set(re.findall(rb'[ -~]*em043_0[0-9][ -~]*', d)) - set(re.findall(rb'[ -~]*em043_03[ -~]*', d))
    assert left == {b'sound\\pts\\em\\em043_00u', b'sound\\se\\em\\em043_00\\snd_em043_00'}, left
    files = []
    for p, t, data in fam[:-1]:
        assert b'em043' not in data and b'shell\\' not in data, p
        files.append((dst + p[len(src):], t, data))
    files += [(dst + suf, t, data) for suf, t, data in extra]
    files.append((dst, T_SHELL, d))
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    notes.append('shell family %s: GU %s (row %d) + kinds %s = 4U uShell026 kinds (sh float, HDS entry), snd of kind '
                 '0, ef = GU Savage\'s (PEL u %d / %d), def on his PEL u (%d files, def %d -> %d bytes)' % (
                     dst, src, SHELL_ID, list(KINDS), REC_KIND0, REC_KIND2, len(files), len(F[('', T_SHELL)]), len(d)))
    return files


def family01(gents, notes):
    """[(path, type, data)] of the breath family's copy in GU's entry order, def last (docstring: Breath)"""
    code = rk.code_4u()
    src, dst = FAM01
    fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
    F = {(p[len(src):], t): d for p, t, d in fam}
    assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, 'em043_00_shell01: def not last'
    _, objs = ar.def_list(F[('', T_SHELL)])
    assert len(objs) == KIND_MOUTH and not ar.is_null(objs[4]), 'GU family 01 slots'
    hds, hts = ar.hds_entries(F[('_hitdata', T_HDS)]), ar.hts_groups(F[('_hitsize', T_HTS)])
    r80, r241, r151, r200 = (rec_4u(code, rk.U003, s) for s in (80, 241, 151, 200))
    assert len(hds) == len(hts) == HDS_MOUTH and hds[3] == hds_rule(r80, 3), 'GU family-01 HDS 3 is not 4U 80'
    assert hts[3] == [hts_rule(vol_4u(code, rk.U003, r80[0x19]), hts[3][0])], 'GU family-01 HTS 3 is not 4U 80'
    assert [i for i in range(40) if r241[i] != r80[i]] == [2] and r151 == r200, '4U uShell003 241 / 151 changed'
    assert ar.fup_ints(F[('_hit004', T_FUP)]) == [3], 'GU kind 4 no longer hits with HDS entry 3'
    hds += [hds_rule(r241, 3), hds_rule(r200, 4)]
    hts += [[hts_rule(vol_4u(code, rk.U003, r200[0x19]), hts[3][0])]]
    d_hds = bytearray(F[('_hitdata', T_HDS)][:16]) + b''.join(hds)
    struct.pack_into('<I', d_hds, 8, len(hds))
    F[('_hitdata', T_HDS)], F[('_hitsize', T_HTS)] = bytes(d_hds), ar.hts_build(F[('_hitsize', T_HTS)], hts)
    hit = bytearray(F[('_hit004', T_FUP)])
    struct.pack_into('<i', hit, HIT_AT, HDS_MOUTH)
    assert ar.fup_ints(bytes(hit)) == [HDS_MOUTH]
    extra = [('_ef005', T_EF, F[('_ef004', T_EF)]), ('_snd005', T_FUP, F[('_snd004', T_FUP)]),
             ('_hit005', T_FUP, bytes(hit)), ('_sh005', T_FUP, F[('_sh004', T_FUP)])]
    d = extend_def(F[('', T_SHELL)], KIND_MOUTH, KIND_MOUTH + 1)
    d = ar.def_with(d, {KIND_MOUTH: ar.kind_object(objs[4], src, src, 4, KIND_MOUTH)}).replace(src.encode(), dst.encode())
    left = set(re.findall(rb'[ -~]*em043_0[0-9][ -~]*', d)) - set(re.findall(rb'[ -~]*em043_03[ -~]*', d))
    assert not left, left                           # family 01's def names no shared file of GU's
    files = []
    for p, t, data in fam[:-1]:
        k = (p[len(src):], t)
        assert b'em043' not in F[k] and b'shell\\' not in F[k], p
        files.append((dst + k[0], t, F[k]))
    files += [(dst + suf, t, data) for suf, t, data in extra]
    files.append((dst, T_SHELL, d))
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    notes.append('shell family %s: GU %s (row %d) + kind %d = kind 4 hitting with HDS %d (4U uShell003 241), HDS %d '
                 '(4U 200, HTS group 4 r%g) for the module\'s line shell (%d files, def %d -> %d bytes)' % (
                     dst, src, SHELL01_ID, KIND_MOUTH, HDS_MOUTH, HDS_LINE,
                     struct.unpack_from('<f', hts[4][0], 12)[0], len(files), len(F[('', T_SHELL)]), len(d)))
    return files


def effects(p4a, ents, pel, notes):
    """ents with kind 2's effect in (docstring: Effects): GU Savage's EFL of record 70 before the PEL u (path pel), and
    record 70 = Deviljho's record 60 on that EFL appended to its list 2 (p4a unused: no 4U file)"""
    E = efl4u2gu
    assert pel == PEL_U[0], pel
    sav = {(p, t): d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(SAVAGE[0]))[1]}
    have = {(p, t): d for p, t, d in ents}

    def records(d):
        n, body = E.pel_lists(d)[2]
        out, i = {}, 0
        for _ in range(n):
            r = body[i:i + 3 + body[i] + 160]
            out[struct.unpack_from('<H', r, len(r) - 160 + 0x30)[0]] = r
            i += len(r)
        return out
    ours, theirs = records(have[(pel, E.T['PEL'])]), records(sav[(SAV_PEL, E.T['PEL'])])
    assert REC_KIND2 not in ours and REC_KIND0 in ours
    s60, s70, d60 = theirs[REC_KIND0][-160:], theirs[REC_KIND2][-160:], ours[REC_KIND0][-160:]
    # Savage's 70 = its 60 but the id; its 60 = Deviljho's 60 but the height (pos y -60, Savage's own offset)
    assert [i for i in range(160) if s70[i] != s60[i]] == [0x30] and \
        [i for i in range(160) if s60[i] != d60[i]] == [6, 7], 'GU Savage records 60 / 70 changed'
    efl = theirs[REC_KIND2][1:-162].decode('ascii')
    rec = bytearray(d60)
    struct.pack_into('<H', rec, 0x30, REC_KIND2)
    rec = theirs[REC_KIND2][:-160] + bytes(rec)
    assert (efl, E.T['EFL']) not in have
    for name in E.efl_paths(sav[(efl, E.T['EFL'])]):    # its files: all in GU Deviljho's arc, the same bytes
        got = sorted((t, d) for (p, t), d in have.items() if p == name)
        assert got and got == sorted((t, d) for (p, t), d in sav.items() if p == name), name
    lists = E.pel_lists(have[(pel, E.T['PEL'])])
    n2, body2 = lists[2]
    pel_out = b'PEL\0' + struct.pack('<I', 15) + b''.join(struct.pack('<I', n) + b for n, b in lists[:2]) + \
        struct.pack('<I', n2 + 1) + body2 + rec
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, E.T['PEL']):
            out.append((efl, E.T['EFL'], sav[(efl, E.T['EFL'])]))
            d = pel_out
        out.append((p, t, d))
    notes.append('stomp kind 2: PEL u list 2 record %d = record %d on GU Savage\'s %s' % (REC_KIND2, REC_KIND0, efl))
    return out


def families(rom, gents, notes):
    """his family copies for build_apex_arc.py, each [(path, type, data)] with the def last: stomps (04), breath (01)"""
    return [family(rom, gents, notes), family01(gents, notes)]

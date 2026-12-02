"""shots_em001_01.py : Pink Rathian's own shell family em001_01_shell01 (a copy of GU Rathian's family 90 with the kinds
GU's class posts for variant 1 and Rathian's family lacks) for build_em001_01_arc.py; swapped in for her posts by the
core (module/shellswap.c, monsters/pink_rathian/module/em001_01.c section 6). C = read in code / data, S = strong, G =
guess. notes/plan.md "Shell families" has how it was found.

GU (C): her preload (em001_01.c section 1) gives her Rathian's families 84 / 90 / 96 (variant 0's branch of slot 86).
GU caches one def per shell id for every monster (0x48c388), so Rathian's 90 must stay GU's (a GU Rathian can share her
quests). Two of her actions post family-01 kinds that family 90 (em001_00_shell01: kinds 0..2, 6..9, 13..15, 20,
44..46) lacks, through d0ccfc on [this+0xcac8]: 7/77 (d008e8 mode 1 -> d0d1ec) kinds 3 / 4 / 5, above rank 4 38 / 39 /
40, and 7/117 (d06cd8 mode 1 -> d0eba4) the same (review 2026-12-01, scratch ap/p2/rv_posts.py). GU holds them only in
Gold's family 91 (em001_02_shell01) and Dreadqueen's 92. 4U posts her uShell003 records 85 / 86 there, 201 / 202 at G
rank (the records she shares with Gold, phase 1, C). Gold's kinds name HDS entries 9 / 10 / 16 / 17 of Gold's family
hit data, which are hds_rule(4U uShell003 85 / 86 / 201 / 202) byte for byte (asserted below), and Rathian's family-90
hit data holds the same four entries (asserted; the two families differ only in entry 8). So her copy = family 90 with
Gold's six ShellInfo objects filled into their empty slots (the def is a fixed-length kind array, Azure Rathalos'
def_with) and Gold's sh / snd / hit / ef files of those kinds under her paths. Their ef files post PEL u records 60 /
61 / 62, which the def's PEL u (GU Rathian's em001_00u, shared) holds (asserted): in 4U she draws Rathian's effect files
(em003.arc ships them from em001.arc, phase 1, C), so GU Rathian's records are hers (S: 4U's own record for these hits
is not traced). Their snd files name no sound (empty FUP, asserted). Everything else of the family is GU Rathian's bytes
under her paths (same-length renames of the family path; the def's PEL c / u and PEL-tied sound paths stay GU
Rathian's, the shared files of her arc; family 90's def names no sound request file).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu
# the 4U shell record rule (Stygian Zinogre's), Red Khezu's 4U shell tables, Azure Rathalos' family def helpers
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'stygian_zinogre', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'red_khezu', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'azure_rathalos', 'tools'))
from build_em057_01_arc import hds_rule, rec_4u   # noqa: E402
import shots_em003_01 as rk                         # noqa: E402
import shots_em002_01 as ar                         # noqa: E402

T_SHELL, T_HDS, T_HTS, T_FUP, T_EF, T_PEL = ar.T_SHELL, ar.T_HDS, ar.T_HTS, ar.T_FUP, ar.T_EF, 0x5A525C16
GU_GOLD = '/nativeNX/arc/enemy/em001_02.arc'
FAM = {'shell01': ('shell\\em\\em001_00_shell01\\em001_00_01', 'shell\\em\\em001_01_shell01\\em001_01_01')}
GOLD01 = 'shell\\em\\em001_02_shell01\\em001_02_01'
SHELL_ID = {'shell01': 90}                         # GU shell table row of em001_00_shell01 (slot 86 d0cad0..)
SLOTS01 = 56                                       # ShellInfoList length of every GU em001 shell01 def (C)
KINDS = (3, 4, 5, 38, 39, 40)                      # the kinds 7/77 / 7/117 post (d0d1ec / d0eba4)
HDS_4U = {9: 85, 10: 86, 16: 201, 17: 202}         # Gold's family-01 HDS entry -> 4U uShell003 record (C)
PEL_IDS = (60, 61, 62)                             # the PEL u records Gold's ef files of KINDS post (C)


def ef_ids(d):
    """the (u32 x 6) slots of an ef file (Azure Rathalos' fam scripts' reading: 393-byte head, 24-byte slots); the last
    word is the PEL record id, -1 = none"""
    n, r = divmod(len(d) - 393, 24)
    assert r == 0, 'ef file layout'
    return [struct.unpack_from('<6i', d, 393 + 24 * k) for k in range(n)]


def pel_ids(pel):
    out = set()
    lists = efl4u2gu.pel_lists(pel)
    for li in (1, 2):
        n, body = lists[li]
        i = 0
        for _ in range(n):
            L = body[i]
            out.add(struct.unpack_from('<H', body, i + 3 + L + 0x30)[0])
            i += 3 + L + 160
    return out


def families(rom, gents, notes):
    """{'shell01': [(path, type, data)] in GU's entry order, def last}"""
    code = rk.code_4u()
    gold = arcpack.read(rom.read(GU_GOLD))[1]
    S = {(p, t): d for p, t, d in gold if p.startswith(GOLD01)}
    pel_u = [d for p, t, d in gents if t == T_PEL and p == 'effect\\pel\\em\\em001_00u']
    assert len(pel_u) == 1, 'GU em001_00.arc: its PEL u'
    have = pel_ids(pel_u[0])
    out = {}
    for name, (src, dst) in FAM.items():
        assert len(src) == len(dst)
        fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
        F = {(p[len(src):], t): d for p, t, d in fam}
        assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, (name, 'def not last')
        defs = F[('', T_SHELL)]
        h, objs = ar.def_list(defs)
        _, gobjs = ar.def_list(S[(GOLD01, T_SHELL)])
        assert len(objs) == len(gobjs) == SLOTS01, (name, len(objs), len(gobjs))
        hds = ar.hds_entries(F[('_hitdata', T_HDS)])
        ghds = ar.hds_entries(S[(GOLD01 + '_hitdata', T_HDS)])
        for e, rec in HDS_4U.items():
            assert ghds[e] == hds_rule(rec_4u(code, rk.U003, rec), e), ('Gold HDS %d is not 4U uShell003 %d' % (e, rec))
            assert hds[e] == ghds[e], ('GU Rathian\'s family-01 HDS %d differs from Gold\'s' % e)
        slots, extra = {}, []
        for k in KINDS:
            assert ar.is_null(objs[k]) and not ar.is_null(gobjs[k]), ('slot %d: Rathian empty / Gold filled' % k)
            slots[k] = ar.kind_object(gobjs[k], GOLD01, dst, k, k)
            hit = S[(GOLD01 + '_hit%03d' % k, T_FUP)]
            e = ar.fup_ints(hit)
            assert e[1:] == [-1] and e[0] in HDS_4U, ('Gold hit%03d' % k, e)
            snd = S[(GOLD01 + '_snd%03d' % k, T_FUP)]
            assert ar.fup_ints(snd) == [], ('Gold snd%03d names a sound' % k)
            ef = S[(GOLD01 + '_ef%03d' % k, T_EF)]
            ids = [x[5] for x in ef_ids(ef) if x[5] != -1]
            assert ids and set(ids) <= set(PEL_IDS) <= have, ('Gold ef%03d' % k, ids)
            for s, T in (('ef', T_EF), ('snd', T_FUP), ('hit', T_FUP), ('sh', T_FUP)):
                extra.append(('_%s%03d' % (s, k), T, S[(GOLD01 + '_%s%03d' % (s, k), T)]))
        notes.append('%s: slots %s = GU Gold Rathian\'s (4U uShell003 85 / 86 / 201 / 202 by their HDS entries 9 / 10 / '
                     '16 / 17, equal in Rathian\'s hit data; ef PEL u records %s of GU Rathian\'s em001_00u)' % (
                         dst, list(KINDS), list(PEL_IDS)))
        d = ar.def_with(defs, slots).replace(src.encode(), dst.encode())
        left = set(re.findall(rb'[ -~]*em001_0[0-9][ -~]*', d)) - set(re.findall(rb'[ -~]*em001_01[ -~]*', d))
        assert left == {b'effect\\pel\\em\\em001_00c', b'effect\\pel\\em\\em001_00u', b'sound\\pts\\em\\em001_00c',
                        b'sound\\pts\\em\\em001_00u'}, (name, left)
        files = []
        for p, t, data in fam[:-1]:
            k = (p[len(src):], t)
            assert b'em001' not in F[k] and b'shell\\' not in F[k], p
            files.append((dst + k[0], t, F[k]))
        for suf, t, data in extra:
            assert b'em001' not in data and b'shell\\' not in data, suf
            files.append((dst + suf, t, data))
        files.append((dst, T_SHELL, d))
        back, bo = ar.def_list(d)
        named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
        assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
        notes.append('shell family %s: %d files from GU %s (+%d from Gold), def %d -> %d bytes' % (
            dst, len(files), src, len(extra), len(defs), len(d)))
        out[name] = files
    return out

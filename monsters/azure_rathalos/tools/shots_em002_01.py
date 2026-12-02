"""shots_em002_01.py : Azure Rathalos' own shell families em002_01_shell00 / shell01 (copies of GU Rathalos' families
87 / 93 with the kinds GU's class posts for variant 1 and Rathalos' families lack) for build_em002_01_arc.py; swapped
in for his posts by the core (module/shellswap.c, monsters/azure_rathalos/module/em002_01.c). C = read in code / data,
S = strong, G = guess. notes/plan.md "Shell families" has how it was found.

GU (C): uEm001_00's slot 86 (d0ca90) gives variant 1 no family (Pink Rathian's em001_01_preload gives him Rathalos'
87 / 93 / none, variant 0's branch). GU caches one def per shell id for every monster (0x48c388), so Rathalos' 87 / 93
must stay GU's (a GU Rathalos can share his quests: 4U m10613). Every shell request of his class (owner = the unit) goes
through 0x48c4f0 with id [this+0xcac4] / [this+0xcac8] and a kind (the def's ShellInfoList slot). Of the actions he can
start (GU's em001_00_cmdtbl species-2 variant-1 bodies from g0 s0, groups 2.., area_act_tbl 186..197; categories
10..13; the code chains 7/111 -> 7/112, 7/17 -> 7/78: scratchpad ap/p2/az/reach.py), only two post kinds Rathalos'
families lack; every other kind he reaches is one GU's Rathalos (variant 0) posts through the same code, or sits behind
a variant-4 test (the verify agent's scan of all 99 #0xb5f5 reads):
  - 7/112 (d061b4 -> d0e97c, a G move): family 00 kind 37 for every variant, aimed at [this+0xcac0]+24 for variant 1
    (4U's [rec+24], C). GU's kind 37 is Silver's 4U uShell001 kind 2 (C: GU HDS 1 = Stygian's hds_rule of 4U record 2,
    life 72 = 4U kind 2's), but 4U posts kind 0 for em 4 (0x6e62c0: 0x661bec(mgr, owner, pos, 0, 0xffff); kind 2 for
    em 6 at 0x6e5fec, C): GU's kind 0 = 4U kind 0 (C: GU HDS 0 = hds_rule(4U record 0) byte for byte, life 180). So his
    slot 37 = kind 0's object, its files kind 0's under the 037 names.
  - 7/17 and 7/78 (d02328 -> d0d990): three bursts, family 01 kinds 12 / 11 / 10, and at G for species 2 variant 1 / 2
    kinds 43 / 42 / 41 (C); 4U posts uShell003 sub 89 at all three, 205 at G for em 4 / 6 (0x6e1954 / 0x6e1a94, C; sub
    205 = 89 but byte 0 and the volume byte, effect (18, 23) element mask 2 at scale 1.15 against mask 1 at 1.0). GU
    holds 41..43 only in Silver's / Dreadking's families: Silver's sh / snd files of 41..43 = Rathalos' 10..12
    (asserted), its hit files name HDS entry 19 = hds_rule(4U sub 205) (C) with its HTS group 19 (radius 380 against
    Rathalos' 360). His 41..43: Silver's sh / snd, a hit file naming his HDS entry 17 = Silver's entry 19 (its HTS group
    as his group 17), and GU Rathalos' ef010..012 (DEVIATION, S: Silver's ef files post Silver's PEL u records 60 / 62
    with Silver's PEL-tied sounds 207 / 208 / 213 (sound\\pts\\em\\em002_02u); his def stays on GU Rathalos' PEL u and
    sounds, where 62 does not exist, so the G bursts draw GU Rathalos' record 60, em001_02_006 every element, with its
    sound 208, as his bursts below G; 4U's G look is element mask 2 at 1.15: a footage check).
Everything else of both families is GU Rathalos' bytes under his paths (same-length renames of the family path; the
def's PEL c / u, PEL-tied sound and sound request paths stay GU Rathalos', the shared files of his arc).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack
# Stygian Zinogre's 4U shell record rule (the em089 rule) and Red Khezu's 4U shell tables
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'stygian_zinogre', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'red_khezu', 'tools'))
from build_em057_01_arc import hds_rule, rec_4u   # noqa: E402
import shots_em003_01 as rk                         # noqa: E402

T_SHELL, T_HDS, T_HTS, T_FUP, T_EF = 0x4AA69872, 0x4EB68CEE, 0x5653C1B0, 0x496F8F22, 0x1EB12C38
GU_SILVER = '/nativeNX/arc/enemy/em002_02.arc'
FAM = {'shell00': ('shell\\em\\em002_00_shell00\\em002_00_00', 'shell\\em\\em002_01_shell00\\em002_01_00'),
       'shell01': ('shell\\em\\em002_00_shell01\\em002_00_01', 'shell\\em\\em002_01_shell01\\em002_01_01')}
SILVER01 = 'shell\\em\\em002_02_shell01\\em002_02_01'
SHELL_ID = {'shell00': 87, 'shell01': 93}          # GU shell table rows of em002_00_shell00 / 01 (slot 86 d0cb0c..)
SLOTS00 = 38                                       # ShellInfoList length of both GU em002 shell00 defs (C)
SLOTS01 = 56
K37_FROM = 0                                       # his family-00 slot 37 = GU kind 0 (docstring)
G_BURSTS = {41: 10, 42: 11, 43: 12}                # his G kinds -> GU Rathalos' kinds below G (the same sh / snd / ef)
SILVER_HDS = 19                                    # Silver's family-01 HDS entry / HTS group of 41..43
SUB_4U = 205                                       # 4U uShell003 subtype of the G bursts (em 4 / 6)
U001_KIND_4U = 0                                   # 4U uShell001 kind of his 7/112 shot


def def_list(d):
    """(list body start, list end, [object bytes], header fields) of a family def (XFS rShellInfo: root, mQuality,
    ShellInfoList {mAutoDelete, N objects}; Tidal Najarala's extend_def layout)"""
    nobj, dsize = struct.unpack_from('<I', d, 8)[0], struct.unpack_from('<I', d, 0x14)[0]
    root = 0x18 + dsize
    tag, ser, rsize = struct.unpack_from('<HHI', d, root)
    p = root + 8
    assert ser == 0 and struct.unpack_from('<I', d, p)[0] == 1     # mQuality
    p += 8
    assert struct.unpack_from('<I', d, p)[0] == 1                  # ShellInfoList
    p += 4
    list_at = p
    lser = struct.unpack_from('<HHI', d, p)[1]
    assert lser == 1
    p += 8
    assert struct.unpack_from('<I', d, p)[0] == 1                  # mAutoDelete
    p += 5
    n = struct.unpack_from('<I', d, p)[0]
    arr_at = p
    p += 4
    objs = []
    for k in range(n):
        t, s, z = struct.unpack_from('<HHI', d, p)
        assert s == 2 + k, ('def object serial', k, s)
        objs.append(bytes(d[p:p + 4 + z]))
        p += 4 + z
    return dict(root=root, list_at=list_at, arr_at=arr_at, start=arr_at + 4, end=p, nobj=nobj), objs


def def_with(d, slots):
    """family def d with the ShellInfoList objects of `slots` ({slot: object bytes}) replaced (an empty slot's 60-byte
    null object by a filled one): the root's and the list's sizes grow by the difference, the object count stays"""
    h, objs = def_list(d)
    for k, o in slots.items():
        assert struct.unpack_from('<H', objs[k], 2)[0] == struct.unpack_from('<H', o, 2)[0] == 2 + k, k
        objs[k] = o
    body = b''.join(objs)
    grow = len(body) - (h['end'] - h['start'])
    out = bytearray(d[:h['start']]) + body + d[h['end']:]
    struct.pack_into('<I', out, h['list_at'] + 4, struct.unpack_from('<I', d, h['list_at'] + 4)[0] + grow)
    struct.pack_into('<I', out, h['root'] + 4, struct.unpack_from('<I', d, h['root'] + 4)[0] + grow)
    back, bo = def_list(bytes(out))
    assert bo == objs and back['nobj'] == h['nobj'] and len(out) == len(d) + grow
    return bytes(out)


def is_null(o):
    return len(o) == 60 and b'shell\\' not in o


def kind_object(o, src_prefix, dst_prefix, k_from, k_to):
    """a filled ShellInfo object of kind k_from under src_prefix -> kind k_to under dst_prefix (paths of the same
    length, serial 2 + k_to)"""
    assert len(src_prefix) == len(dst_prefix)
    out = bytearray(o.replace(src_prefix.encode(), dst_prefix.encode()))
    for s in ('ef', 'snd', 'hit', 'sh'):
        a, b = ('_%s%03d' % (s, k_from)).encode(), ('_%s%03d' % (s, k_to)).encode()
        assert out.count(a) == 1, (s, k_from)
        out = bytearray(out.replace(a, b))
    struct.pack_into('<H', out, 2, 2 + k_to)
    assert len(out) == len(o) and set(re.findall(rb'shell\\[ -~]*', bytes(out))) == {
        ('%s_%s%03d' % (dst_prefix, s, k_to)).encode() for s in ('ef', 'snd', 'hit', 'sh')}
    return bytes(out)


def fup_ints(d):
    assert d[:4] == b'FUP\0' and struct.unpack_from('<I', d, 4)[0] == 2
    ni = struct.unpack_from('<I', d, 8)[0]
    return list(struct.unpack_from('<%di' % ni, d, 0x14))


def hds_entries(d):
    assert d[:4] == b'HDS\0'
    n = struct.unpack_from('<I', d, 8)[0]
    assert len(d) == 16 + 56 * n
    return [d[16 + 56 * i:16 + 56 * (i + 1)] for i in range(n)]


def hts_groups(d):
    assert d[:4] == b'HTS\0'
    n = struct.unpack_from('<I', d, 8)[0]
    tab = [struct.unpack_from('<II', d, 16 + 8 * k) for k in range(n)]
    return [[d[o + 48 * j:o + 48 * (j + 1)] for j in range(c)] for c, o in tab]


def hts_build(head, groups):
    out = bytearray(head[:16])
    struct.pack_into('<I', out, 8, len(groups))
    at, table, recs = 16 + 8 * len(groups), b'', b''
    for g in groups:
        table += struct.pack('<II', len(g), at + len(recs))
        recs += b''.join(g)
    return bytes(out) + table + recs


def families(rom, gents, notes):
    """{'shell00' / 'shell01': [(path, type, data)] in GU's entry order, def last}"""
    code = rk.code_4u()
    S = {(p, t): d for p, t, d in arcpack.read(rom.read(GU_SILVER))[1] if p.startswith(SILVER01)}
    out = {}
    for name, (src, dst) in FAM.items():
        assert len(src) == len(dst)
        fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
        F = {(p[len(src):], t): d for p, t, d in fam}
        assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, (name, 'def not last')
        defs = F[('', T_SHELL)]
        h, objs = def_list(defs)
        assert len(objs) == (SLOTS00 if name == 'shell00' else SLOTS01), (name, len(objs))
        extra, slots = [], {}
        if name == 'shell00':
            # slot 37 = kind 0 (4U uShell001 kind 0 = GU kind 0: HDS 0 = hds_rule(4U record 0), C)
            assert is_null(objs[37]) and not is_null(objs[K37_FROM]), 'GU em002_00_shell00 slot 37 / 0 changed'
            hds = hds_entries(F[('_hitdata', T_HDS)])
            rec = struct.unpack_from('<I', code, rk.U001_RECT + 4 * U001_KIND_4U - rk.CODE_4U_BASE)[0]
            assert hds[0] == hds_rule(rec_4u(code, rk.U001, rec), 0), 'GU family-00 HDS 0 is not 4U uShell001 kind 0'
            assert fup_ints(F[('_hit%03d' % K37_FROM, T_FUP)]) == [0], 'GU kind 0 no longer hits with HDS entry 0'
            slots[37] = kind_object(objs[K37_FROM], src, dst, K37_FROM, 37)
            for s, T in (('ef', T_EF), ('snd', T_FUP), ('hit', T_FUP), ('sh', T_FUP)):
                extra.append(('_%s%03d' % (s, 37), T, F[('_%s%03d' % (s, K37_FROM), T)]))
            notes.append('%s: slot 37 = GU kind 0 (4U uShell001 kind 0, his 7/112 shot), files %s' % (
                dst, [e[0] for e in extra]))
        else:
            hds, hts = hds_entries(F[('_hitdata', T_HDS)]), hts_groups(F[('_hitsize', T_HTS)])
            shds = hds_entries(S[(SILVER01 + '_hitdata', T_HDS)])
            shts = hts_groups(S[(SILVER01 + '_hitsize', T_HTS)])
            new = len(hds)
            assert new == len(hts) == 17 and hts == shts[:new], 'GU em002_00 / _02 shell01 hit sizes'
            want = hds_rule(rec_4u(code, rk.U003, SUB_4U), SILVER_HDS)
            assert shds[SILVER_HDS] == want, 'Silver\'s family-01 HDS 19 is not 4U uShell003 205'
            entry = bytearray(shds[SILVER_HDS])
            entry[0x19] = new                                         # its HTS group = its index (hds_rule)
            d_hds = bytearray(F[('_hitdata', T_HDS)][:16]) + b''.join(hds) + bytes(entry)
            struct.pack_into('<I', d_hds, 8, new + 1)
            d_hts = hts_build(F[('_hitsize', T_HTS)], hts + [shts[SILVER_HDS]])
            F[('_hitdata', T_HDS)], F[('_hitsize', T_HTS)] = bytes(d_hds), d_hts
            _, sobjs = def_list(S[(SILVER01, T_SHELL)])
            for k, k0 in G_BURSTS.items():
                assert is_null(objs[k]) and not is_null(objs[k0]) and not is_null(sobjs[k]), (k, k0)
                for s in ('sh', 'snd'):
                    assert S[(SILVER01 + '_%s%03d' % (s, k), T_FUP)] == F[('_%s%03d' % (s, k0), T_FUP)], (s, k)
                hit = S[(SILVER01 + '_hit%03d' % k, T_FUP)]
                assert fup_ints(hit) == [SILVER_HDS, -1], ('Silver hit%03d' % k, fup_ints(hit))
                hit = bytearray(hit)
                struct.pack_into('<i', hit, 0x14, new)
                assert fup_ints(bytes(hit)) == [new, -1]
                slots[k] = kind_object(objs[k0], src, dst, k0, k)
                assert slots[k] == kind_object(sobjs[k], SILVER01, dst, k, k), ('Silver\'s slot %d object' % k)
                extra += [('_ef%03d' % k, T_EF, F[('_ef%03d' % k0, T_EF)]),
                          ('_snd%03d' % k, T_FUP, F[('_snd%03d' % k0, T_FUP)]),
                          ('_hit%03d' % k, T_FUP, bytes(hit)),
                          ('_sh%03d' % k, T_FUP, F[('_sh%03d' % k0, T_FUP)])]
            notes.append('%s: slots %s = GU Rathalos\' kinds %s with Silver\'s G hit (HDS %d -> his %d = 4U uShell003 '
                         '%d; HTS group radius %g, Rathalos\' %g), GU Rathalos\' ef (record 60) and sounds' % (
                             dst, sorted(G_BURSTS), sorted(G_BURSTS.values()), SILVER_HDS, new, SUB_4U,
                             struct.unpack_from('<f', shts[SILVER_HDS][0], 12)[0],
                             struct.unpack_from('<f', hts[11][0], 12)[0]))
        d = def_with(defs, slots).replace(src.encode(), dst.encode())
        left = set(re.findall(rb'[ -~]*em002_00[ -~]*', d))
        assert left == {b'effect\\pel\\em\\em002_00c', b'effect\\pel\\em\\em002_00u', b'sound\\pts\\em\\em002_00c',
                        b'sound\\pts\\em\\em002_00u', b'sound\\se\\em\\em002_00\\snd_em002_00'}, (name, left)
        files = []
        for p, t, data in fam[:-1]:
            k = (p[len(src):], t)
            assert b'em002' not in F[k] and b'shell\\' not in F[k], p
            files.append((dst + k[0], t, F[k]))
        files += [(dst + suf, t, data) for suf, t, data in extra]
        files.append((dst, T_SHELL, d))
        notes.append('shell family %s: %d files from GU %s (+%d), def %d -> %d bytes' % (
            dst, len(files), src, len(extra), len(defs), len(d)))
        out[name] = files
    return out

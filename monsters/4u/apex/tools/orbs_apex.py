"""orbs_apex.py : Apex Zinogre's thunderbug orbs, data side for build_apex_arc.py (module: monsters/4u/apex/module/
apex_orbs.c, which holds the 4U trace). C = read in code / data, S = strong.

Shell family em057_03_shell01 = GU Zinogre's em057_00_shell01 (row 247, the family GU's Zinogre slams use) under his
own path, its def (still naming GU's PEL u / PTS / request, kept in his arc by GU's own defs) found by file ID, with
two HDS entries / HTS groups more (C, the em089 rule of build_em057_01_arc.py):
  3 orb    4U uShell044 records 5..9 (all five identical, volume 0 = bone 1001 r130: GU group 0 with that radius, as
           Stygian's orb group); window 0 + 99, the class sets the length to 100 every frame as 4U does
  4 burst  4U uShell003 record 207 (volume 145 = bone 255 r280: GU group 1 with that radius); window 0 + 10
No GU twin holds either record (GU has no Apex): the rule's bytes, no GU retune.
Effects (C): 4U group 84 = em114 (efl table 0xef895c); the orb's effect (84, 26) = em114_000 posted on the shell with
mask 1 << stage (0xc880ec, stages 0..3), the map impact and the burst's (84, 27) = em114_001 mask -1 at a point (the
request ctor 0xc0ca90's default, the uShell003 table 0x101dfcc row 207). PEL u list-2 records (ids FX, after GU's and
the frenzy / Apex ones, asserted free), converted as bank4() does (hide_grey_models: both EFLs draw the chunk models).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
for _d in ('azure_rathalos', 'stygian_zinogre'):
    sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', _d, 'tools'))
import efl4u2gu                                     # noqa: E402 (tools/, on the path of build_apex_arc.py)
import shots_em002_01 as ar                         # noqa: E402 (family helpers)
import build_em057_01_arc as sz                     # noqa: E402 (the em089 record rule, 4U shell tables, PEL ids)

T_SHELL, T_HDS, T_HTS = ar.T_SHELL, ar.T_HDS, ar.T_HTS
FAM = ('shell\\em\\em057_00_shell01\\em057_00_01', 'shell\\em\\em057_03_shell01\\em057_03_01')
SHELL_ID = 247                                      # GU shell table row of em057_00_shell01 (this+0xcafc, variant 0)
HDS_ORB, HDS_BURST = 3, 4                           # apex_orbs.c AZ_HDS_ORB / AZ_HDS_BURST
ORB_SUBS, BURST_SUB = range(5, 10), 207
EFX_ORB, EFX_BURST = 3300, 3310                     # apex_orbs.c AZ_EFX_ORB (+ k) / AZ_EFX_BURST
FX = [(EFX_ORB + k, 84, 26, k, False) for k in range(4)] + [(EFX_BURST, 84, 27, -1, True)]   # (id, group, file, k, world)


def family01(gents, notes):
    """[(path, type, data)] of the copy in GU's entry order, def last"""
    code = open(sz.CODE_4U, 'rb').read()
    src, dst = FAM
    fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
    F = {(p[len(src):], t): d for p, t, d in fam}
    assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, 'em057_00_shell01: def not last'
    hds, hts = ar.hds_entries(F[('_hitdata', T_HDS)]), ar.hts_groups(F[('_hitsize', T_HTS)])
    assert len(hds) == len(hts) == HDS_ORB, 'GU em057_00_shell01 HDS / HTS count'
    orb = [sz.rec_4u(code, sz.U044, s) for s in ORB_SUBS]
    burst = sz.rec_4u(code, sz.U003, BURST_SUB)
    assert all(r == orb[0] for r in orb) and (orb[0][0x19], burst[0x19]) == (0, 145), '4U uShell044 5..9 / 003 207'
    v0, v145 = sz.vol_4u(code, sz.U044, 0), sz.vol_4u(code, sz.U003, 145)
    g0, g1 = hts[0][0], hts[1][0]
    radius = lambda r, v: r[:0x0c] + v[0x0c:0x10] + r[0x10:]
    h3, h4 = radius(g0, v0), radius(g1, v145)
    assert sz.diff(sz.hts_rule(v0, g0), h3) == [4] and sz.hts_rule(v145, g1) == h4, '4U volumes 0 / 145 = GU g0 / g1 + radius'
    hds += [sz.hds_rule(orb[0], HDS_ORB), sz.hds_rule(burst, HDS_BURST)]
    hts += [[h3], [h4]]
    d_hds = bytearray(F[('_hitdata', T_HDS)][:16]) + b''.join(hds)
    struct.pack_into('<I', d_hds, 8, len(hds))
    F[('_hitdata', T_HDS)], F[('_hitsize', T_HTS)] = bytes(d_hds), ar.hts_build(F[('_hitsize', T_HTS)], hts)
    d = F[('', T_SHELL)].replace(src.encode(), dst.encode())
    left = set(re.findall(rb'[ -~]*em057_0[0-9][ -~]*', d)) - set(re.findall(rb'[ -~]*em057_03[ -~]*', d))
    assert left == {b'effect\\pel\\em\\em057_00u', b'sound\\pts\\em\\em057_00u', b'sound\\se\\em\\em057_00\\snd_em057_00'}, left
    files = []
    for p, t, _ in fam[:-1]:
        k = (p[len(src):], t)
        assert b'em057' not in F[k] and b'shell\\' not in F[k], p
        files.append((dst + k[0], t, F[k]))
    files.append((dst, T_SHELL, d))
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    notes.append('shell family %s: GU %s (row %d) + HDS %d (4U uShell044 5..9, HTS r%g) and %d (4U uShell003 %d, HTS r%g) '
                 '(%d files)' % (dst, src, SHELL_ID, HDS_ORB, struct.unpack_from('<f', h3, 12)[0], HDS_BURST, BURST_SUB,
                                 struct.unpack_from('<f', h4, 12)[0], len(files)))
    return files


def families(rom, gents, notes):
    """his family copies for build_apex_arc.py, each [(path, type, data)] with the def last"""
    return [family01(gents, notes)]


def effects(p4a, ents, pel, notes):
    """ents with FX in: the EFLs of the 4U Apex arc p4a and their resources before GU's PEL u (path pel), FX appended
    to its list 2 (bank4()'s conversion)"""
    E = efl4u2gu
    code = open(sz.CODE_4U, 'rb').read()
    S = E.sources(p4a, [])
    have = {(p, t) for p, t, _ in ents}
    new, need, log, recs = {}, set(), [], []
    for rid, grp, fil, k, world in FX:
        path = sz.efl_4u(code, grp, fil)
        assert path == 'effect\\efl\\em\\em114\\em114_%03d' % (fil - 26), (rid, path)
        recs.append((rid, E.pel_record(path, dict(id=rid, joint=-1, k=k, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                  scl=(1.0, 1.0, 1.0), follow=not world, world=world), S)))
        if path in new or (path, E.T['EFL']) in have: continue
        d4 = S[(path, E.T['EFL'])]
        new[path] = E.hide_grey_models(E.convert_efl(d4, log), d4, log, E.CHUNK_MODELS)
        assert not E.check_efl(new[path])[1], path
        need |= set(E.efl_paths(d4))
    conv = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}
    E.resources(S, need, conv, log, {}, new)
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], log
    res = [(p, E.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]
    res = [e for e in res if e[:2] not in have] + [(p, E.T['EFL'], d) for p, d in sorted(new.items())]
    lists = E.pel_lists([d for p, t, d in ents if (p, t) == (pel, E.T['PEL'])][0])
    used = set(sz.pel_ids(lists[0][1]) + sz.pel_ids(lists[1][1]) + sz.pel_ids(lists[2][1]))
    assert not used & {r for r, _ in recs}, ('PEL u ids taken', sorted(used & {r for r, _ in recs}))
    n2, body2 = lists[2]
    pel_out = b'PEL\0' + struct.pack('<I', 15) + b''.join(struct.pack('<I', n) + b for n, b in lists[:2]) + \
        struct.pack('<I', n2 + len(recs)) + body2 + b''.join(r for _, r in recs)
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, E.T['PEL']):
            out += res
            d = pel_out
        out.append((p, t, d))
    notes.append('orbs: PEL u list 2 records %s (em114_000 k 0..3 on the shell, em114_001 k -1 at a point); %d EFLs, %d '
                 'resources converted' % ([r for r, _ in recs], len(new), len(res) - len(new)))
    return out

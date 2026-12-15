"""ai_em024_01.py : Rusted Kushala Daora's own AI table enemy\\cmd_tbl\\em024_01_cmdtbl (manifest field 37), for
build_em024_01_arc.py: 4U em082_cmd's group 0 in GU's area language, GU em024_00_cmdtbl's groups 1..20. C unless marked
(2026-12-10; notes/study-4u.md item 2).

4U (C): em082.arc ships its OWN em082_cmd. Its groups 1..20 are em031_cmd's byte for byte (asserted); its group 0 is its
own (28 selectors against Kushala's 20; only g0 s0 equal): g0 s0 = Kushala's species switch (em 31 -> Kushala's flow,
else `20 01`), g0 s1 = Rusted's root, g0 s2 its idle, g0 s19 its area routing, g0 s3..s6 / s17 / s20..s27 its own
selectors and attack chains, g0 s7..s16 / s18 the scripts of the caravan story quest m01002 (reached only from g0 s1's
cond-6 arm: the story flag, which GU never sets: GU slot 118 0xdf2180 only clears +0x51; study item 1).
GU (C): its em024_00_cmdtbl kept the species switch as `92 00 / 92 01 00` (variant 0) `/ 92 02 20 01`, but its g0 s1 is
GU's engine patrol, so variant 1 would never fight on GU's table (study item 2). Its groups 1..20 = em031's with GU's
adaptations (area / patrol opcodes, stage numbers: g1 s0, s1, s20, s38, s43, s44, s54, s55, s81, g12 s0, g20 s0) and 20
scripts appended to group 1 (s129..s148, the class's own picks).
This table:
  - groups 1..20: GU's, reduced to variant 1 (no switch there, asserted): 4U's are em031's, and GU's adaptations of
    em031's scripts are GU's area language (Tigerstripe's rule, porting guide);
  - g0 s0: GU's, reduced to variant 1 (`20 01`, as 4U's else arm);
  - g0 s1: 4U's root with GU's own two edits of Kushala's twin (asserted: 4U's root = Kushala's 4U g0 s0 body with its own
    g0 targets, and GU's g0 s0 variant-0 body = that body with exactly these edits): `61 00 14 01` -> `61 00 9e 00 00`
    (GU's engine area advance for 4U's routing call) and `54 00 14 00 54 02` -> `54 00 54 02`;
  - g0 s2 (idle) and g0 s19 (area routing): GU's g0 s1 (engine patrol) and g0 s7 (engine area move `94 00 00 95 00 00`):
    4U's scripts are Kushala's 4U g0 s1 / g0 s7 with cases cut out (asserted: every token of Rusted's in Kushala's, in
    order), which GU replaced by these. Its area changes come from its area files (shared GU's: no Polar Field / map-26
    block, so it stays in its area: notes/plan.md Deviations);
  - every other g0 script: 4U's own body (unchanged; 4U ops of the story scripts stay unreached).
Its 11 own actions (1/31, 1/32, 3/7, 3/14, 3/32, 3/34, 3/36, 3/37, 7/18, 7/20, 7/60: GU's table starts none) sit ONLY
in the story scripts g0 s11..s16 / s18 (C, reach() below: none is reached without the story flag), so in its two G
quests, as in 4U's, it never starts them; GU's dispatcher 0xdff868 has a case for each anyway (study item 2).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em024_01_cmdtbl'
PATH_4U = 'enemy\\em082\\data\\em082_cmd'
PATH_4U_PARENT = 'enemy\\em031\\data\\em031_cmd'
EM_KUSHALA, EM_RUSTED = 31, 82                 # 4U
VAR1, OP_VAR = 1, 0x92                         # GU
ROOT_EDITS = ((('6100', '1401', '6102'), ('6100', '9e0000', '6102')),    # GU's edits of Kushala's root (docstring)
              (('5400', '1400', '5402'), ('5400', '5402')))
# Rusted g0 targets -> Kushala's (its root = Kushala's with these: asserted)
ROOT_TARGETS = {'2013': '2007', '2003': '2002', '2002': '2001'}
ENGINE = {2: (1, 1), 19: (1, 7)}               # Rusted g0 script -> (GU g0 script = GU's version, Kushala 4U g0 script)
OWN_ACTIONS = {(1, 31), (1, 32), (3, 7), (3, 14), (3, 32), (3, 34), (3, 36), (3, 37), (7, 18), (7, 20), (7, 60)}
STORY = set(range(7, 17)) | {18}               # g0 scripts of m01002 (behind cond 6)


def hexes(s, lens):
    return [t.hex() for t in emc.tokens(s, lens)]


def edit_root(toks):
    toks = list(toks)
    for old, new in ROOT_EDITS:
        hits = [i for i in range(len(toks)) if tuple(toks[i:i + len(old)]) == old]
        assert len(hits) == 1, ('root edit', old, hits)
        toks[hits[0]:hits[0] + len(old)] = new
    return toks


def subsequence(a, b):
    it = iter(b)
    return all(x in it for x in a)


def reach(g0, g1, lens):
    """(g0 scripts, g1 scripts, native actions) reachable from g0 s0 when cond 6 takes its else arm (no story flag)"""
    seen0, seen1, acts, todo = set(), set(), set(), [(0, 0)]
    while todo:
        grp, k = todo.pop()
        if (grp == 0 and k in seen0) or (grp == 1 and k in seen1): continue
        (seen0 if grp == 0 else seen1).add(k)
        toks = emc.tokens((g0 if grp == 0 else g1)[k], lens)
        skip = 0
        for t in toks:
            if grp == 0 and k == 1 and t.hex() == '6f0006': skip = 1          # g0 s1's story arm: until its else
            elif skip == 1 and t.hex() == '6f02': skip = 0
            if skip: continue
            if t[0] == 0x20 and len(t) == 2: todo.append((0, t[1]))
            elif t[0] == 0x14 and len(t) == 2: todo.append((1, t[1]))
            elif t[0] == 0x00 and len(t) == 3: acts.add((t[1], t[2]))
    return seen0, seen1, acts


def cmdtbl(gu, tbl_4u, tbl_4u_parent, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em024_00_cmdtbl does not rebuild byte for byte'
    u = emc.parse(emc.to_gu(tbl_4u))[1]
    k = emc.parse(emc.to_gu(tbl_4u_parent))[1]
    assert all(u[gi] == k[gi] for gi in range(1, len(u))), '4U em082_cmd groups 1.. are no longer em031_cmd\'s'
    has = lambda s, op: any(t[0] == op for t in emc.tokens(s, lens))
    assert [(gi, i) for gi, grp in enumerate(g) for i, s in enumerate(grp) if has(s, OP_VAR)] == [(0, 0)], \
        'GU variant switches moved'
    # g0 s1: the root
    kb = hexes(emc.em_only(k[0][0], EM_KUSHALA, lens), lens)
    assert edit_root(kb) == hexes(emc.em_only(g[0][0], 0, lens, OP_VAR), lens), 'GU\'s Kushala root edits changed'
    rs1 = hexes(u[0][1], lens)
    i0, i1 = rs1.index('6f02'), len(rs1) - 1 - rs1[::-1].index('6fff')
    assert rs1[0] == '6f0006' and rs1[-2:] == ['6fff', 'ff'], 'Rusted root no longer cond 6 { story } else { flow }'
    arm = rs1[i0 + 1:i1]
    assert [ROOT_TARGETS.get(x, x) for x in arm] == kb[:-1], 'Rusted\'s root is no longer Kushala\'s flow'
    root = bytes.fromhex(''.join(rs1[:i0 + 1] + edit_root(arm) + rs1[i1:]))
    out0 = []
    for i, s in enumerate(u[0]):
        if i == 0:
            assert hexes(emc.em_only(u[0][0], EM_RUSTED, lens), lens) == ['2001', 'ff'], '4U g0 s0 else arm'
            s = emc.em_only(g[0][0], VAR1, lens, OP_VAR)
            assert hexes(s, lens) == ['2001', 'ff'], 'GU g0 s0 variant 1'
        elif i == 1:
            s = root
        elif i in ENGINE:
            gs, ks = ENGINE[i]
            assert subsequence(hexes(s, lens), hexes(k[0][ks], lens)), ('Rusted g0 s%d is no cut of Kushala\'s' % i, ks)
            assert g[0][gs] != k[0][ks] and not has(g[0][gs], 0x2a), ('GU g0 s%d is no engine script' % gs)
            s = g[0][gs]
        out0.append(s)
    out = [out0] + [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g[1:]]
    assert all(out[gi] == g[gi] for gi in range(1, len(g))), 'GU groups 1..20 hold a switch now'
    assert len(out0) >= len(g[0]), 'our group 0 must carry every GU entry number'
    # stage cases left: only in the unreached story scripts
    st = sorted({i for i, s in enumerate(out0) if has(s, 0x2a)})
    assert set(st) <= STORY, ('a reached g0 script still holds 4U stage cases', st)
    r0, r1, acts = reach(out0, out[1], lens)
    assert not r0 & STORY, ('a story script is reached', sorted(r0 & STORY))
    gu_acts = {(t[1], t[2]) for grp in g for s in grp for t in emc.tokens(s, lens) if t[0] == 0 and len(t) == 3}
    mine = acts - gu_acts
    assert mine <= OWN_ACTIONS, ('an action neither GU nor the study lists', sorted(mine - OWN_ACTIONS))
    notes.append('AI table: 4U em082_cmd group 0 (g0 s0 GU\'s variant-1 `20 01`; g0 s1 its root with GU\'s two edits of '
                 'Kushala\'s root; g0 s2 / s19 = GU\'s engine patrol g0 s1 / area move g0 s7) + GU em024_00\'s groups '
                 '1..20 (= em031\'s with GU\'s adaptations, %d group-1 scripts); reached without the story flag: g0 %s; '
                 'its own actions reached: %s (not reached: %s); 4U stage cases left only in the story scripts %s' % (
                     len(out[1]), sorted(r0), sorted(mine), sorted(OWN_ACTIONS - mine), st))
    return emc.build(out, ver), sorted(mine), sorted(OWN_ACTIONS - mine)

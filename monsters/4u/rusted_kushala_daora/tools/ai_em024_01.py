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
0.1.12 (PR 89 Nachtrag 3, 2026-12-15; side-session audit-missing-moves.md; C unless marked):
  - g0 s2 (idle) = 4U's em082 body in GU's language (tools/ai4u.py patrol_4u) on his two maps: Battlequarters (4U
    stage 19; GU's op 0x2a reads the Fortress' 26 on the alias): areas 2 / 3 -> g1 s30 = 4U's route patrol only
    (`4e .. 36 .. 4d`, no-ops in GU) -> GU's engine patrol in place; any other area and the Polar Field (4U has no
    stage-20 case: its else arm) -> g1 s88 (a point of kind 5 sub 3 / 1 / 0 / 2 around him, 2/0 or 2/1 weakened, 1/6;
    GU's g1 s88 = 4U's, kind 5 subs 0..3 the same in both games: Oroshi Kirin's g1 s71 check). Until 0.1.11 GU's
    engine patrol ran there. Dropped: the stage-13 case (1/9 behind a 4U route walk; no quest of his on stage 13);
  - g1 s54 = 4U's: `6a CASE 4 -> 7/46, ELSE -> 7/44`. GU's adds `CASE 2 -> 7/44, ELSE -> 7/66`. Proof that 4U never
    starts 7/66 (the user's rule 2026-12-15): no script of em082_cmd or em031_cmd (any species, any group, any stage)
    holds `00 07 42` (asserted below), so no root, stage, area move or flight of 4U's AI reaches it. In game nothing
    changes on his quests: op 0x6a holds a case when its value <= the quest rank (GU 0x3a8d68: 5 on G, C, Oroshi
    Kirin's note), and both of his quests are G, so both tables take 7/46;
  - his flight (the user's check 2026-12-15): his area moves exist on the Battlequarters only (2 <-> 3 at 100 %, AR4U
    way 5 + walk-over in the map's data file since 2026-12-13); the Polar Field is one arena (4U em082 has no stage-20
    hop). 4U's leave on stage 19 is g0 s19 -> g1 s0's stage else -> g1 s3 (`0c CASE 0 -> 3/31 3/15`, `CASE 3 -> 3/15`)
    + g1 s1 (`0c CASE 0 -> 3/31`, then 3/15 3/40 3/18 3/8). GU's fly types (his record: 0 / 1, handlers 0x95abc /
    0x96374; their kind-script requests 0xb4e58 at 0x95ad8 kind 7, 0x96dcc kind 9, 0x96684 / 0x96fa0 kind 8, C; their
    order S) run his record's kind 7 = g1 s133 (`0c CASE
    0 -> 3/31`, 3/15) and kind 9 = g1 s134 (3/40 3/18 3/8): the same actions in the same order (S that GU's 3/15 once
    stands for 4U's 3/15 of s3 and s1: one take-off). 3/38 (g1 s0 / g20 s0) is 4U's stage-18 area-5 case only. So
    his flight is 4U's already: nothing built. His landing stays GU's kind 8 (3/12 3/30): 4U's g20 s0 on stages 19 /
    20 plays `0c CASE 1 -> 3/30`; GU's 3/12 before it (a GU-only action, kept: the user's rule that his flight stays
    intact; S that it is GU's descent from its fly-in height);
  - asserted: on 4U stages 19 / 20 every action 4U em082's table can start is started by a script reachable here
    (from g0 s0, groups 2.. and his area kinds 0..3 / 7 / 8 / 9); the GU-only ones left there are his area kinds' (0/2
    wait, 2/3 2/13 move, 1/9 sleep and 1/13 meat: no sleep / eating area on either map, 3/12 landing).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ai4u, emc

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
# 0.1.12 (PR 89 Nachtrag 3)
DONOR_INDEX = 23                               # allocations.toml donor_index: GU Kushala's area_act_tbl record
IDLE_STAGES = {19: 26, 20: 20}                 # 4U stage -> the stage GU's op 0x2a reads in his quests: Battlequarters
                                               # = the alias of GU's Fortress (26; no ai_stage), Polar Field = 20
S54 = 54
S54_GU = ['6a0102', '00072c', '6a02', '000742'] # GU's `6a CASE 2 -> 7/44, ELSE -> 7/66` where 4U has `6a ELSE -> 7/44`
# 4U em082 actions on stages 19 / 20 not started by a reachable script of this table: none (asserted)
GAP_4U = {}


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
    # 0.1.12 (PR 89 Nachtrag 3): g0 s2 = 4U's idle in GU's language on his maps, g1 s54 = 4U's
    assert ai4u.hexes(out0[2], lens) == ['1402'] + ai4u.PATROL_GU + ['ff'], 'GU g0 s1 changed'
    out0[2] = ai4u.patrol_4u(u[0][2], lens, IDLE_STAGES, notes, g1=out[1], what='g0 s2')
    a, b = ai4u.hexes(out[1][S54], lens), ai4u.hexes(u[1][S54], lens)
    assert a == b[:-4] + S54_GU + b[-2:] and (7, 66) not in {(t[1], t[2]) for T in (k, u) for grp in T for s in grp
                                                             for t in emc.tokens(s, lens) if t[0] == 0 and len(t) == 3}, \
        'g1 s54: GU\'s and 4U\'s differ otherwise now, or 4U em031 / em082 starts 7/66'
    out[1][S54] = u[1][S54]
    # stage cases left: only in the unreached story scripts and his idle (GU numbers of his two maps)
    st = sorted({i for i, s in enumerate(out0) if has(s, 0x2a)})
    assert set(st) <= STORY | {2}, ('a reached g0 script still holds 4U stage cases', st)
    ai4u.check_reach(u, out, lens, [(19, 26), (20, 20)], ai4u.aat_kinds(DONOR_INDEX), GAP_4U, notes, label='Rusted')
    r0, r1, acts = reach(out0, out[1], lens)
    assert not r0 & STORY, ('a story script is reached', sorted(r0 & STORY))
    gu_acts = {(t[1], t[2]) for grp in g for s in grp for t in emc.tokens(s, lens) if t[0] == 0 and len(t) == 3}
    mine = acts - gu_acts
    assert mine <= OWN_ACTIONS, ('an action neither GU nor the study lists', sorted(mine - OWN_ACTIONS))
    notes.append('AI table: 4U em082_cmd group 0 (g0 s0 GU\'s variant-1 `20 01`; g0 s1 its root with GU\'s two edits of '
                 'Kushala\'s root; g0 s2 = 4U\'s idle in GU\'s language, g0 s19 = GU\'s engine area move g0 s7) + GU '
                 'em024_00\'s groups 1..20 (= em031\'s with GU\'s adaptations, %d group-1 scripts; g1 s54 4U\'s); '
                 'reached without the story flag: g0 %s; its own actions reached: %s (not reached: %s); stage cases left '
                 'in the story scripts and g0 s2 %s' % (
                     len(out[1]), sorted(r0), sorted(mine), sorted(OWN_ACTIONS - mine), st))
    return emc.build(out, ver), sorted(mine), sorted(OWN_ACTIONS - mine)

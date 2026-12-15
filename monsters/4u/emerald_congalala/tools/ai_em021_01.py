"""ai_em021_01.py : Emerald Congalala's own AI table enemy\\cmd_tbl\\em021_01_cmdtbl (manifest field 37), for
build_em021_01_arc.py: GU's em021_00_cmdtbl with 4U's em-18 bodies put back. C unless marked (2026-12-05; the site map
of the side-session notes, emerald-4u-sites.md, "AI table").

4U em018.arc ships em017.arc's em017_cmd byte for byte: Congalala and Emerald share one table whose op-0x46 blocks are
all `case 17 / else` (Emerald = the else arm), in 7 scripts: g0 s2 (the selector, 6 blocks), g1 s5 / s67 / s83 (em 18
calls g1 s18 where em 17 calls g1 s9), g5 s1 (g1 s19 for g1 s8), g1 s10 / s11 (em 18 adds an op-1c test whose arm runs
7/23 where em 17 runs 7/4). Scripts only em 18 reaches: g0 s4, g0 s17, g1 s18, g1 s19. GU's table holds the same 7
scripts as op 0x92 `case 0 / else` with every else arm `a6` (a stub) and the 4 em-18-only scripts as `a6 ff`.
This table (asserted below):
  - a script whose GU variant-0 body equals 4U's em-17 body (GU did not retune it): 4U's em-18 body;
  - a switch script GU retuned (g0 s2, g1 s5, g1 s83: GU took the not-frenzied arm of 4U's op-0x80 block, its op 0x9b
    selector, op 0x55 for 0x71): GU's script, each op-0x92 block's case-0 arm (= 4U's case-17 arm, asserted) swapped
    for 4U's else arm, then reduced to variant 1;
  - the em-18-only scripts: 4U's bodies (every op in them GU's language, asserted; 4U stage cases on GU's numbers as GU's
    twin g0 s3 has them, OP_STAGE below), 7/21 -> 7/10 and 7/22 -> 7/11: GU's
    dispatcher has no case for 7/21 / 7/22, 4U's jump table sends 7/10 and 7/21 to the same handler 0x72b420, 7/11 and
    7/22 to 0x72b42c (C, disp4u);
  - every other script GU's variant-1 body (equal to its variant-0 body there).
7/23 (g1 s10 / s11) stays: GU's dispatcher has no case for it, module/em021_01_moves.c gives it 4U's handler
(GU's twin dd7a78 with 4U's arguments). DEVIATION kept from GU: 4U's 1/90 in g0 s10 / s13 / s14 is out (GU cut it for
Congalala too: GU has no action 1/90 / 1/91); g0 s2's last block: GU's addition for Congalala (its own g0 s20 first)
not carried to Emerald (4U's arm).
0.1.4 (PR 89 Nachtrag 3, 2026-12-15; side-session audit-missing-moves.md, C unless marked):
  - g1 s16 / s17 / s52: 4U's em-18 bodies (7/19, 7/20 after g1 s84's 2/3; 2/4 then 7/21 / 7/22 = 7/10 / 7/11 by
    condition 13 and op 0x58, else g1 s13). GU stubbed all three (`a6 ff`) and no GU script calls them; 4U's em-18-only
    g0 s4 / g0 s17 (ours: 4U's) call them, so until 0.1.3 those picks did nothing. module/em021_01_moves.c already
    gives 7/19 / 7/20 4U's handler;
  - g0 s1 (his patrol): 4U's em-18 body in GU's language (tools/ai4u.py patrol_4u) on 4U stages 1 / 2 (GU 11 / 254):
    per area `24 IF -> g0 s9` and the idle calls g1 s59 (4U's route patrol = GU's engine patrol in place) / g1 s60
    (points around him, 2/x walk); the weakened arms (4U: a route walk to his sleep spot, then 1/15) are GU's patrol,
    which walks him there and sleeps him by his sleep kind (S: GU's sleep runs through its patrol); the stage-3 / 5 /
    13 cases are dropped (no quest of his there; the else arm is 4U's);
  - arrival: 4U's g20 s0 has an action only on stage 13 (3/56; no Everwood quest of his): GU's `88 a0 00 00 a1 00`
    stays;
  - asserted (Oroshi's rule): on 4U stages 1 / 2 every action 4U's em-18 table can start is started by a script
    reachable here (from g0 s0, groups 2.. and his area kinds), but GAP_4U below.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ai4u, emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em021_01_cmdtbl'
PATH_4U = 'enemy\\em017\\data\\em017_cmd'      # em018.arc's AI table = em017.arc's (C)
EM_CONGA, EM_EMERALD, OP_EM = 17, 18, 0x46     # 4U
VAR0, VAR1, OP_VAR = 0, 1, 0x92                # GU
SWITCHED = {(0, 2), (1, 5), (1, 67), (1, 83), (5, 1), (1, 10), (1, 11)}
EM18_ONLY = {(0, 4), (0, 17), (1, 18), (1, 19)}
# 0.1.4 (PR 89 Nachtrag 3): three more em-18 scripts GU stubbed (`a6 ff`, called by no GU script, C) that 4U's em-18-only
# g0 s4 / g0 s17 call (C16, C17, C52): 4U's bodies back
EM18_CALLED = {(1, 16), (1, 17), (1, 52)}
STUB, STUB_SCRIPT = b'\xa6', b'\xa6\xff'
ACT_MAP = {(7, 21): (7, 10), (7, 22): (7, 11)}
# 4U stage -> GU stage in a `2a 01 NN` case of an em-18-only script: GU's own numbers in its twin g0 s3 (4U's cases 2 /
# 3 / 5 there are GU's 254 / 13 / 182 in the same order, asserted in stage_map; GU re-weighted that script's calls too:
# a retune of Congalala's, not carried to Emerald's g0 s4, whose weights stay 4U's)
OP_STAGE = 0x2a
DONOR_INDEX = 121                              # allocations.toml donor_index: his area_act_tbl record (area kinds)
PATROL_STAGES = {1: 11, 2: 254}                # 4U stage -> the number GU's stage op reads on his maps (Ancestral Steppe
                                               # 11; Sunken Hollow alias: ai_stage 254, allocations.toml ai_stage_maps)
# 4U em-18 actions not started by a reachable script of this table on his maps (C unless marked):
GAP_4U = {(1, 68): 'g16 s0 frenzy start: run by the core, module/frenzy.c START_ROW(0x115, em017)',
          (1, 72): 'g16 s0 frenzy start: run by the core, module/frenzy.c START_ROW(0x115, em017)',
          (1, 90): 'DEVIATION kept: g0 s10..s14, GU cut it for Congalala (GU has no action 1/90, cat 1 ends at 71)'}

def stage_map(gs3, us3, lens):
    cases = lambda s: [t[2] for t in emc.tokens(s, lens) if t[0] == OP_STAGE and t[1] == 0x01]
    g, u = cases(gs3), cases(us3)
    assert len(g) == len(u) == len(set(u)), ('g0 s3 stage cases', g, u)
    return dict(zip(u, g))


def map_stages(s, lens, smap):
    out = []
    for t in emc.tokens(s, lens):
        if t[0] == OP_STAGE and t[1] == 0x01:
            assert t[2] in smap, ('4U stage case without a GU number', t.hex())
            t = bytes([OP_STAGE, 0x01, smap[t[2]]])
        out.append(t)
    return b''.join(out)


def arms(toks, op):
    """[(start, end, {key: (i, j)})] of the top-level `op` blocks: token index of the block's open / end, and per arm
    (case value or 'else') its token range"""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t[0] != op or t[1] != 0x00:
            i += 1; continue
        depth, k, arm, cur = 0, i, {}, None
        while True:
            t = toks[k]
            if t[0] == op and t[1] == 0x00:
                depth += 1
            elif t[0] == op and t[1] == 0xff:
                depth -= 1
                if depth == 0:
                    if cur: arm[cur[0]] = (cur[1], k)
                    break
            elif t[0] == op and depth == 1:
                if cur: arm[cur[0]] = (cur[1], k)
                cur = (t[2] if t[1] == 0x01 else 'else', k + 1)
            k += 1
        out.append((i, k, arm))
        i = k + 1
    return out


def graft(gs, us, lens, wrapped=None):
    """GU's script with each op-0x92 block's variant-1 arm = the matching 4U op-0x46 block's else arm. A GU case-0 arm
    may wrap 4U's case-17 arm in a GU addition for Congalala (g0 s2's last block: `4b 00 00 13 00, 20 14` = GU's own
    g0 s20 first): listed in `wrapped`, the Emerald arm stays 4U's"""
    gt, ut = emc.tokens(gs, lens), emc.tokens(us, lens)
    gb, ub = arms(gt, OP_VAR), arms(ut, OP_EM)
    assert len(gb) == len(ub), ('switch blocks differ', len(gb), len(ub))
    out, pos = [], 0
    for n, ((gi, gj, ga), (ui, uj, ua)) in enumerate(zip(gb, ub)):
        assert set(ga) == {VAR0, 'else'} and set(ua) == {EM_CONGA, 'else'}, (ga, ua)
        a, b = ga[VAR0]; c, d = ua[EM_CONGA]
        if gt[a:b] != ut[c:d]:
            inner = b''.join(ut[c:d])
            assert inner in b''.join(gt[a:b]) and wrapped is not None, 'GU case-0 arm is not 4U\'s case-17 arm'
            wrapped.append((n, b''.join(gt[a:b]).replace(inner, b'').hex(' ')))
        a, b = ga['else']
        assert gt[a:b] == [STUB], 'GU\'s variant-1 arm is no stub'
        c, d = ua['else']
        out += gt[pos:gi] + ut[c:d]
        pos = gj + 1
    return b''.join(out + gt[pos:])


def map_actions(s, lens):
    out = []
    for t in emc.tokens(s, lens):
        if t[0] == 0x00 and len(t) == 3 and (t[1], t[2]) in ACT_MAP:
            t = bytes([0x00, *ACT_MAP[t[1], t[2]]])
        out.append(t)
    return b''.join(out)


def cmdtbl(gu, tbl_4u, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em021_00_cmdtbl does not rebuild byte for byte'
    _, u = emc.parse(tbl_4u)
    has = lambda s, op: any(t[0] == op for t in emc.tokens(s, lens))
    gu_ops = {t[0] for grp in g for s in grp for t in emc.tokens(s, lens)}
    smap = stage_map(g[0][3], u[0][3], lens)
    out, direct, grafted, own = [], [], [], []
    for gi, grp in enumerate(g):
        scripts = []
        for k, gs in enumerate(grp):
            us = u[gi][k] if k < len(u[gi]) else None
            assert has(gs, OP_VAR) == ((gi, k) in SWITCHED), ('GU switch scripts changed', gi, k)
            if us is not None:
                assert has(us, OP_EM) == ((gi, k) in SWITCHED), ('4U switch scripts changed', gi, k)
            if (gi, k) in EM18_ONLY | EM18_CALLED:
                assert gs == STUB_SCRIPT, ('GU em-18-only script is no stub', gi, k)
                body = map_stages(map_actions(emc.em_only(us, EM_EMERALD, lens), lens), lens, smap)
                assert {t[0] for t in emc.tokens(body, lens)} <= gu_ops, ('4U op GU does not use', gi, k)
                scripts.append(body); own.append((gi, k)); continue
            if (gi, k) not in SWITCHED:
                scripts.append(emc.em_only(gs, VAR1, lens, OP_VAR)); continue
            if emc.em_only(gs, VAR0, lens, OP_VAR) == emc.em_only(us, EM_CONGA, lens):
                scripts.append(emc.em_only(us, EM_EMERALD, lens)); direct.append((gi, k))
            else:
                w = []
                scripts.append(emc.em_only(graft(gs, us, lens, w), VAR1, lens, OP_VAR)); grafted.append((gi, k, w))
        out.append(scripts)
    for gi, grp in enumerate(out):                    # no stub left, no 4U-only action of its own
        for k, s in enumerate(grp):
            assert STUB not in [t[:1] for t in emc.tokens(s, lens)] or (gi, k) not in SWITCHED | EM18_ONLY, (gi, k)
    calls = {(1, t[1]) for grp in out for s in grp for t in emc.tokens(s, lens) if t[0] == 0x14}
    assert all(k < len(out[1]) for _, k in calls), 'a call past group 1'
    assert not any(emc.tokens(g[gi][k], lens) != [STUB, b'\xff'] for gi, k in EM18_CALLED) and not any(
        (1, k) in {(1, t[1]) for grp in g for s in grp for t in emc.tokens(s, lens) if t[0] == 0x14}
        for _, k in EM18_CALLED), 'GU now has its own g1 s16 / s17 / s52'
    # 0.1.4: g0 s1 = 4U's patrol in GU's language (tools/ai4u.py patrol_4u) on his maps (4U stages 1 / 2 = GU 11 / 254)
    u18 = [[emc.em_only(s, EM_EMERALD, lens) for s in grp] for grp in u]
    assert ai4u.hexes(out[0][1], lens) == ai4u.PATROL_GU + ['ff'], 'GU g0 s1 is no longer its engine patrol'
    out[0][1] = ai4u.patrol_4u(u18[0][1], lens, PATROL_STAGES, notes, g1=out[1])
    # reachability (Oroshi's rule): every action 4U em 18 can start on his maps is started by a reachable script here
    ai4u.check_reach([[map_actions(s, lens) for s in grp] for grp in u18], out, lens, list(PATROL_STAGES.items()),
                     ai4u.aat_kinds(DONOR_INDEX), GAP_4U, notes, label='Emerald')
    notes.append('AI table: GU em021_00_cmdtbl with 4U em017_cmd\'s em-18 bodies: whole 4U body in %s (GU\'s variant 0 = '
                 '4U\'s em 17 there), 4U else arms grafted into GU\'s retuned %s, 4U\'s em-18-only scripts %s (7/21 -> '
                 '7/10, 7/22 -> 7/11, 4U stage cases -> GU %s); the rest GU\'s variant-1 body' % (
                     sorted(direct), sorted(grafted), sorted(own), smap))
    return emc.build(out, ver)

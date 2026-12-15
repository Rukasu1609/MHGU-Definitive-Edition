"""ai_em009_01.py : Purple Gypceros' own AI table enemy\\cmd_tbl\\em009_01_cmdtbl (manifest field 37), for
build_em009_01_arc.py: GU's em009_00_cmdtbl with one script changed, g0 s1, which gets 4U's stage-2 case back
(2026-12-01, after test 5) and its stage-3 case (2026-12-01). C unless marked.

g0 s1 is the think with no hunter to fight: g0 s0 (GU's and 4U em009_cmd's, equal but GU's area-move ops) goes there
when he is not in battle (op 0x0a, the battle state rec+0x2c0, not 1) or in battle when op 0x11 finds no target in
slot 0 (rec+0x234 = 255, GU 0x86808) after `01 00 00 00 00`. 4U's g0 s1 (em009_cmd, the table em010.arc ships, the
same for em 9 and 10) switches on the stage and the area; its stage-2 case (the Sunken Hollow):
  area 7 (his sleep area) / 8 (his eating area): 4U's route op 0x06 to the spot, then 1/21 / 1/19, else g1 s68;
  areas 1 / 5 / 6: g1 s68 = 4U's patrol (`4e 00 4e 02 36 00 00 4e ff 4d 00`: ops 0x36 / 0x4d, 4U 0x9399c8 / 0x93d0d0);
  area 3: g1 s70 = an aim (`01 00 05 k d`), g1 s40 (g1 s45, g1 s10 = the turn 2/9 or 2/3, then 2/28), g1 s41 (1/4,
      1/9 or 1/11): he turns and stands, no walk;
  any other area (2, 4): g1 s41.
Its stage-3 case (the Primal Forest, GU's 13, his 10451): area 9 (sleep) / 5 (eating) as areas 7 / 8 above (routes 1
/ 0 and 0), areas 2 / 6 / 7 / 8 g1 s68, any other area g1 s41 (his 4U areas there: 2 3 5 6 7 8 9, so area 3, which he
only crosses: stays 2 5 6 7 8 9, tools/routes4u.py em010 3). Stage 1 (GU 11) and 13 (GU 250): no quest of his.
GU's g0 s1 is `14 45, 4e 00 4e 02 96 00 00 4e ff 97 00` on every stage and area: 4U's g1 s68 with GU's patrol ops
0x96 / 0x97 (0x8a7fc / 0x8b2b8; GU runs 4U's 0x06 / 0x36 / 0x4d as no-ops, handler 0x8470c). Its walk runs his
area_act_tbl move script (GU index 8: wait g1 s82, move g1 s83; 0x8b2b8 -> 0xb4e58(this, 1)), and g1 s83 in battle
state is 2/7, then 2/29 (a hop whose step 1 asks the ledge check d58838 = 4U 0x7013f0): in area 3, the cave, that hop
meets the tall walls and starts 3/39, the climb, then 3/47 and 1/26 (test 5's log). 4U's em-10 table plays 2/29 only in
g2 s1 and g18 s0 / s2..s4 (2/33 in g18 s1): group 2 is the walk script of 4U's route op 0x06 (0x9411a8 -> 0x93d584
group 2, group 18 on 4U stage 13, the script byte of the route step), never area 3's g0 s1.
This table: g0 s1 = g1 s45, then a STAGE switch (op 0x2a) whose case 254 (GU's number for 4U stage 2 in this table,
which the core's stage_ai_case gives him on his own map's alias, module/stage_alias.c) is 4U's stage-2 area switch,
with GU's patrol body (GU's form of g1 s68 and of the sleep / eating arms, which GU's engine runs through its
area_act_tbl kinds: sleep g1 s84 `6b, 2/7, 1/21`, meat g1 s85 `2/7, 1/19`) in areas 1 / 5 / 6 / 7 / 8, 4U's g1 s70 in
area 3 and 4U's g1 s41 in the others; its case 13 (GU's Primal Forest, where no alias runs: 10451) 4U's stage-3 area
switch the same way (GU's patrol body in areas 2 / 5 / 6 / 7 / 8 / 9, 4U's g1 s41 in the others); its else (every
other GU stage) GU's body. Every other script = GU's, byte for byte. Asserted: GU's g0 s1 body = 4U's g1 s68 with
0x36 / 0x4d -> 0x96 / 0x97; 4U's stage cases 1 / 2 / 3 / 13 / else; its stage-2 and stage-3 arms as listed, the sleep
/ eating arms only with the ops named; GU's g1 s70 / s40 / s41 / s45 / s10 for variant 1 =
4U's for em 10 (so the bodies called are 4U's; GU calls none of them itself, C); the rebuilt table differs from GU's
in g0 s1 only.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em009_01_cmdtbl'
PATH_4U = 'enemy\\em009\\data\\em009_cmd'      # em010.arc's AI table = em009.arc's (C, shared_4u)
S1 = 1                                         # g0 s1
OP_STAGE, OP_AREA, OP_CALL = 0x2a, 0x07, 0x14
STAGE_4U2, STAGE_GU_4U2 = 2, 254
STAGE_4U3, STAGE_GU_13 = 3, 13                 # 4U's Primal Forest = GU's (10451, no alias: op 0x2a reads 13)
S45, S68, S70, S41 = 45, 68, 70, 41            # g1 scripts of 4U's cases
KINDS = {                                      # 4U's arms by area: stage 2 (sleep 7 / eat 8), stage 3 (sleep 9 / eat 5)
    STAGE_4U2: {7: 'sleep / eat', 8: 'sleep / eat', 1: 'patrol', 3: 's70', 5: 'patrol', 6: 'patrol', 'else': 's41'},
    STAGE_4U3: {9: 'sleep / eat', 5: 'sleep / eat', 2: 'patrol', 6: 'patrol', 7: 'patrol', 8: 'patrol',
                'else': 's41'},
}
CALLED = (70, 40, 41, 45, 10)                  # what the area-3 / else arms reach (s70: s40 / s41, s40: s45 / s10)
EM_4U, VAR_GU = 10, 1                          # 4U em010's bodies (op 0x46), GU variant 1's (op 0x92)
PATROL_4U, PATROL_GU = (0x36, 0x4d), (0x96, 0x97)
SLEEP_EAT_OPS = {0x35, 0x63, 0x06, 0x6b, 0x00, 0x41, OP_CALL}   # 4U's area-7 / 8 arms (route op 0x06, 1/21, 1/19)
SLEEP_EAT_ACTS = {(1, 21), (1, 19)}
# PR 89 Nachtrag 4 (2026-12-15, "bau alles wie in MH4U"), C unless marked: his arrival is 4U's g20 s0 (flying: in area
# 3 3/59, 3/4 3/8, then 3/5; 4U's own-point targets dropped: GU's flight already ends at the entry point, the Desert
# Seltas' rule, S) as his area kind 8 (GU's s88 `3/10 3/1`, the landing of leap types 0 / 1), appended to group 1.
DONOR_INDEX = 8                                # GU Gypceros' area_act_tbl record (allocations.toml donor_index)
KIND8_GU = 88
ARRIVAL = {}
LEAVE = ('4U\'s area leave (g0 s0 `54 .. 14 2a` / g0 s5 -> g1 s42 -> g1 s59: own exit points per area, 3/60 3/54 '
         '3/4 3/8 3/28 in area 3): GU\'s root runs its engine area move there (`61 .. 9e`) with his area kinds: GU\'s '
         'language for the same flight, kept')
GAP_4U = {(3, 54): LEAVE}


def is_block(t, lens):
    return t[0] < len(lens) and lens[t[0]] >= 0x80


def switch(toks, lens, op):
    """tokens of one `op` switch block (opening token first) -> ([(case token or else token, [body tokens])], end
    index in toks)"""
    assert toks[0][:2] == bytes([op, 0]), ('not a switch of op %#x' % op)
    depth, arms = 0, []
    for k, t in enumerate(toks):
        if is_block(t, lens) and t[1] == 0x00:
            depth += 1
            if depth == 1: continue
        if is_block(t, lens) and t[1] == 0xff:
            depth -= 1
            if depth == 0: return arms, k
        if depth == 1 and t[0] == op and t[1] in (0x01, 0x02):
            arms.append((t, [])); continue
        arms[-1][1].append(t)
    raise AssertionError('switch of op %#x not closed' % op)


def key(t):
    return t[2] if t[1] == 0x01 else 'else'


def cmdtbl(gu, tbl_4u, lens, notes):
    """GU em009_00_cmdtbl bytes + 4U em010.arc's em009_cmd bytes -> his table (bytes)"""
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em009_00_cmdtbl does not rebuild byte for byte'
    _, g4 = emc.parse(tbl_4u)
    one4 = lambda s: emc.em_only(s, EM_4U, lens, 0x46)
    oneg = lambda s: emc.em_only(s, VAR_GU, lens, 0x92)
    for k in CALLED:
        assert oneg(g[1][k]) == one4(g4[1][k]), ('GU g1 s%d differs from 4U\'s' % k)
    gs1, s4 = g[0][S1], one4(g4[0][S1])
    assert oneg(gs1) == gs1 and s4 == g4[0][S1], 'g0 s1 has an em / variant switch now'
    tg, t4 = emc.tokens(gs1, lens), emc.tokens(s4, lens)
    head = bytes([OP_CALL, S45])
    assert tg[0] == head and tg[-1] == b'\xff' and t4[0] == head and t4[-1] == b'\xff', 'g0 s1 head / end changed'
    body = tg[1:-1]                                  # GU's patrol: 4U's g1 s68 with GU's ops
    s68 = emc.tokens(one4(g4[1][S68]), lens)
    assert s68[-1] == b'\xff' and [bytes([PATROL_GU[PATROL_4U.index(t[0])]]) + t[1:] if t[0] in PATROL_4U else t
                                   for t in s68[:-1]] == body, 'GU g0 s1 is no longer 4U g1 s68 with GU\'s patrol ops'
    stages, end = switch(t4[1:], lens, OP_STAGE)
    assert end == len(t4) - 3, '4U g0 s1: more after its stage switch'
    assert [key(t) for t, _ in stages] == [1, STAGE_4U2, STAGE_4U3, 13, 'else'], [key(t) for t, _ in stages]

    def gu_case(st):
        """4U's stage-st area switch -> its tokens in GU's form (sleep / eat and patrol arms -> GU's body)"""
        arm = [b for t, b in stages if key(t) == st]
        assert len(arm) == 1, ('4U g0 s1: no single stage-%d case' % st)
        areas, aend = switch(arm[0], lens, OP_AREA)
        assert aend == len(arm[0]) - 1, ('4U g0 s1 stage %d: more than its area switch' % st)
        kinds = {}
        for t, b in areas:
            a = key(t)
            if b == [bytes([OP_CALL, S68])]: kinds[a] = 'patrol'
            elif b == [bytes([OP_CALL, S70])]: kinds[a] = 's70'
            elif b == [bytes([OP_CALL, S41])]: kinds[a] = 's41'
            else:
                acts = {(x[1], x[2]) for x in b if x[0] == 0x00}
                assert {x[0] for x in b} <= SLEEP_EAT_OPS and acts <= SLEEP_EAT_ACTS and acts, \
                    ('4U g0 s1 stage %d area %s: unexpected arm' % (st, a), [x.hex() for x in b])
                assert [x for x in b if x[0] == OP_CALL] == [bytes([OP_CALL, S68])], ('area %s arm calls' % a)
                kinds[a] = 'sleep / eat'
        assert kinds == KINDS[st], (st, kinds)
        case = [bytes([OP_AREA, 0])]
        for t, b in areas:
            case.append(t)
            case += b if kinds[key(t)] in ('s70', 's41') else body
        case.append(bytes([OP_AREA, 0xff]))
        return case

    toks = [head, bytes([OP_STAGE, 0]), bytes([OP_STAGE, 1, STAGE_GU_4U2])] + gu_case(STAGE_4U2) + \
           [bytes([OP_STAGE, 1, STAGE_GU_13])] + gu_case(STAGE_4U3) + \
           [bytes([OP_STAGE, 2])] + body + [bytes([OP_STAGE, 0xff]), b'\xff']
    s1 = b''.join(toks)
    assert emc.tokens(s1, lens) == toks
    old, g[0][S1] = g[0][S1], s1
    out = emc.build(g, ver)
    _, back = emc.parse(out)
    _, g0 = emc.parse(gu)
    diff = [(gi, si) for gi in range(len(g0)) for si in range(len(g0[gi])) if back[gi][si] != g0[gi][si]]
    assert diff == [(0, S1)] and [len(x) for x in back] == [len(x) for x in g0], diff
    notes.append('AI table em009_01_cmdtbl: GU em009_00_cmdtbl with g0 s1 = 4U em009_cmd g0 s1\'s stage-2 area switch '
                 'as stage 254 (area 3: g1 s70, areas 2 / 4: g1 s41, areas 1 / 5 / 6 / 7 / 8: GU\'s patrol body) and '
                 'its stage-3 area switch as 13 (areas 1 / 3 / 4 / 10: g1 s41, areas 2 / 5 / 6 / 7 / 8 / 9: GU\'s '
                 'patrol body) + GU\'s body for every other stage; %d -> %d bytes, every other script GU\'s '
                 '(tools/ai_em009_01.py)' % (len(old), len(s1)))
    # PR 89 Nachtrag 4: 4U's arrival g20 s0 as his landing kind 8 (section AATO, module/area_kinds.c), appended to
    # group 1; then every 4U action of his maps reached but GAP_4U (Oroshi Kirin's rule, tools/ai4u.py)
    import ai4u
    assert ai4u.hexes(back[1][KIND8_GU], lens) == ['00030a', '000301', 'ff'], 'GU Gypceros kind 8 changed'
    u10 = [[one4(s) for s in grp] for grp in emc.parse(emc.to_gu(tbl_4u))[1]]
    # Nachtrag 6 (2026-12-16): with 4U's own-point targets (`01 00 05 08 n` -> n | 0x80, module/area4u.c
    # area4u_point, section OP4U), no longer dropped: tools/ai4u.py arrival_g20 (no head, `88` out)
    stages = {STAGE_4U2: STAGE_GU_4U2, STAGE_4U3: STAGE_GU_13}
    back[1].append(ai4u.arrival_g20(u10, lens, stages, notes, 'kind 8 (landing)', ours=back, evt=b'', head=b''))
    ARRIVAL.update(kind8=len(back[1]) - 1)
    ai4u.check_own_points(back[1][-1], lens, 'em010', sorted(stages.items()), 'Purple Gypceros arrival', notes,
                          entry='purple_gypceros')
    ai4u.check_reach(u10, back, lens, [(STAGE_4U2, STAGE_GU_4U2), (STAGE_4U3, STAGE_GU_13)],
                     ai4u.aat_kinds(DONOR_INDEX) + [ARRIVAL['kind8']], GAP_4U, notes, label='Purple Gypceros')
    return emc.build(back, ver)

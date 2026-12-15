"""ai_em011_01.py : Oroshi Kirin's own AI table enemy\\cmd_tbl\\em011_01_cmdtbl (manifest field 37), for
build_em011_01_arc.py: GU's em011_00_cmdtbl reduced to variant 1 with 4U Oroshi's own cases back. C unless marked
(2026-12-15, side-session study study-kirin-areamove.md section 3; Molten Tigrex's pattern, tools/ai_em032_02.py).

4U (C): em035.arc ships em034_cmd (Kirin's, op 0x46 switches on the em number; Oroshi = em 35). GU (C): em011_00_cmdtbl
keeps the em-35 cases as variant-1 cases (op 0x92), and Oroshi (GU variant 1) ran that shared table until 0.6.9.
Reduced to variant 1, GU's table differs from 4U em034_cmd reduced to em 35 in Oroshi's own selectors (C, compared
token for token below):
  - g0 s22, the case `0b 01 01` of its `4b 02` block: GU `14 0d` (13 % g1 s13 = 2/9, then 40 % 7/17 / 60 % 7/18,
    GU Kirin's blue-lightning charge on motion 0x204) where 4U has `14 30` (9 % g1 s48 = 7/31 then 7/29, Oroshi's ice
    combo); GU also changed that case's weights (4U 5 / 5 / 11 / 10 / 11 / 11 -> GU 4 / 4 / 11 / 10 / 10 / 10);
  - g0 s14 and g0 s18: GU `14 0f` (g1 s15: 2/9 2/32 2/33 2/32 2/35 7/19, Kirin's hop series) where 4U has `14 35`
    (g1 s53: 2/9 2/4 2/3 2/4 2/6 7/19, Oroshi's);
  - 4U's own Oroshi never reaches g1 s13 / s15 (4U 0x7e8ea4 also skips every lightning request for em 35), so the
    charge is a GU-only move for him (S that it is the "blue lightning" the user saw: the motion, not a log line).
These three scripts are taken as 4U's (asserted: they differ from GU's in exactly those tokens). Everything else stays
GU's: its framework edits (g0 s0 / s1 / s16 engine patrol and area moves, the variant switches reduced to case 1).
Asserted: no script reached from the root g0 s0, the groups 2.. and the area_act_tbl kinds starts 7/17, 7/18, 2/32,
2/33 or 2/35. GU Kirin's own table (em011_00_cmdtbl in GU's arc) is not touched.
0.7.1 (2026-12-15), two more scripts taken as 4U's (C unless marked):
  - g1 s45: 4U's arm `6a CASE 6 { 80 % 7/62, 20 % 7/29 }` back in front of `6a CASE 4` (GU dropped it). GU's class
    has every part of 7/62: its cat-7 dispatcher 0xd75bb0 sends 7/62 to the ice handler 0xd748d4 with r1 = 1, r2 = 5
    (= 4U 0x7ea3a8 -> 0x7e9404), which at frame 170 starts 7/63 when r2 == 5 (0xd74a14), and its action start
    0xd7049c (4U slot 47 0x7edc80) resets the strike request for 7/62 as for 7/41..44. Op 0x6a is the quest rank
    (4U 0x69ae70 = quest byte 0x8b, GU 0x3a8d68 = 0 / 1 / 3 / 5); a case holds when its value <= the rank (GU
    evaluator type 26, 0x8e970). So the arm needs rank 6: 4U's Oroshi quests are m01010 (rank 2) and the event quest
    m60135 (rank 3), and GU never answers 6: the arm is 4U's table, it fires in no quest of either game.
  - g1 s73: GU's arm `6e CASE 0x51 -> 14 19` out, 4U's `60 03, 14 51` alone. Op 0x6e (GU 0x84f70) reads this+0x73b2,
    the g1 script called before the last `14` call (0x856e8: +0x73b2 = old +0x73b0, +0x73b0 = the new number): GU's
    own repeat guard (s81 right after s81 -> s25), no action of its own; 4U has none.
0.7.2 (2026-12-15, the user's decision "JA BAU ES SO"; side-session study-kirin-bush.md section 2), g0 s1 gets 4U's
calm walk on the Everwood (C unless marked):
  - 4U em035's g0 s1 (the think with no target) is `2a 00, 2a 01 07 {area 1 ...}, 2a 02 {14 47}, 2a ff`: on every
    stage but 7 g1 s71 = a target of kind 5 sub 2 / 3 / 1 / 0 (weights 15 / 45 / 20 / 20, params 10 / 15 / 10 / 10),
    2/9 (turn), 2/0 (walk), then 1/0 / 1/3 / 1/4 / 1/5 (25 % each). GU's g0 s1 is its engine patrol for both variants
    (`4e 00 4e 02 96 00 00 4e ff 97 00`, Capcom's edit); on the Everwood, whose area_patrol is emptied, that patrol
    gallops (2/41) from one GU move point (kind 5 sub 19) to the next (12-15 test log).
  - This table's g0 s1: a stage switch (op 0x2a) whose case 250 (GU's number for 4U stage 13 in this table: g1 s67's
    case `2a 01 fa` = 4U's `2a 01 0d`; the core gives him 250 on maps/4u/everwood_kirin, [stage] ai_stage, allocations.toml
    ai_stage_maps) is: weakened (op 0x35 = GU 0x84a70, the class's weakened HP test) -> GU's patrol body, else an area
    switch (op 0x07): area 2 (his sleep area on m01010: the quest's sleep area, `03 02 fd` in 4U's g0 s16) -> GU's patrol
    body, any other area -> `14 47` = 4U's g1 s71; every other stage: GU's body. GU's body stays where it runs his sleep
    (GU walks to its sleep spot through that patrol: Pink Rathian's note in her plan.md, S for Kirin) and on GU's maps.
  - Checked before (C): GU's g1 s71 = 4U's byte for byte (variant 1 / em 35); GU's target step 0xc4ba8 kind 5 sends subs
    0..3 to one case 0xc5450 as 4U's 0x93aab4 sends them to 0x93afdc: a point param x 100.0 from his position, at his
    yaw + 0x4000 (sub 0) / - 0x4000 (1) / + 0 (2) / + 0x8000 (3) (the other yaw word in posture 5), both games' 100.0
    read; GU's class runs 2/0 (cat-2 dispatcher 0xd734a0, entry 0 = 0xd7359c, not its default 0xd7367c).
Asserted: every action a 4U em035 script reachable from 4U's roots starts is started by a reachable script of this
table (since 0.7.2 with no exception: 2/0 is reached through g0 s1 -> g1 s71).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

PATH = 'enemy\\cmd_tbl\\em011_01_cmdtbl'
EM_OROSHI, VAR1, OP_VAR = 35, 1, 0x92          # 4U em number; GU variant switch
OWN = {(0, 22): [('020104', '020105'), ('020104', '020105'), ('02010a', '02010b'), ('02010a', '02010b'),
                 ('02010d', '020109'), ('140d', '1430')],         # (GU's token, 4U's) in script order
       (0, 14): [('140f', '1435'), ('140f', '1435')],
       (0, 18): [('140f', '1435')]}
NOT_REACHED = {(7, 17), (7, 18), (2, 32), (2, 33), (2, 35)}   # GU Kirin's lightning charge and hop series
G1_COMBO, G1_HOPS = 0x30, 0x35                 # 4U's g1 s48 (7/31 7/29) and g1 s53 (2/9 2/4 2/3 2/4 2/6 7/19)
KIRIN_AAT = 'em011_00'
# 0.7.1: 4U's g1 s45 arm (inserted before GU's `6a 01 04`) and GU's g1 s73 wrapper (around 4U's body), token hex
ARM_62 = ['6a0106', '0200', '020150', '00073e', '020114', '00071d', '02ff']
S73_GU = (['6e00', '6e0151', '1419', '6e02'], ['6eff'])
GAP_4U = set()                                 # 0.7.2: 4U's idle walk 2/0 reached (g0 s1 -> g1 s71 on the Everwood)
# 0.7.2: g0 s1 on the Everwood (stage case 250) = 4U's g1 s71 unless weakened or in his sleep area
OP_STAGE, OP_AREA, OP_WEAK, OP_CALL = 0x2a, 0x07, 0x35, 0x14
STAGE_GU_4U13 = 0xfa                           # GU's number for 4U stage 13 (g1 s67 `2a 01 fa` = 4U `2a 01 0d`)
SLEEP_AREA = 2                                 # his sleep area on m01010 (4U g0 s16 `03 02 fd`: the quest's)
S67, S71 = 67, 71
S1_4U = ['2a00', '2a0107', '0700', '070101', '6300', '630100', '1446', '6302', '1448', '63ff', '0702', '1447', '07ff',
         '2a02', '1447', '2aff', 'ff']        # 4U em035 g0 s1: g1 s71 on every stage but 7
S1_GU = ['4e00', '4e02', '960000', '4eff', '9700', 'ff']   # GU's engine patrol (both variants)


def calm_walk(out, g4, lens):
    """g0 s1 tokens: 4U's g1 s71 on GU stage 250 when not weakened and not in his sleep area, GU's patrol else"""
    assert hexes(out[0][1], lens) == S1_GU, 'GU g0 s1 is no longer its engine patrol'
    assert hexes(g4[0][1], lens) == S1_4U, '4U em035 g0 s1 changed'
    assert out[1][S71] == g4[1][S71], 'GU g1 s71 is no longer 4U em035\'s'
    assert [tuple(t[1:]) for t in emc.tokens(out[1][S71], lens) if t[0] == 0 and len(t) == 3] == \
        [(2, 9), (2, 0), (1, 0), (1, 3), (1, 4), (1, 5)], 'g1 s71 is no longer 2/9 2/0 1/0 / 1/3 / 1/4 / 1/5'
    s67 = hexes(out[1][S67], lens)
    assert s67[:2] == ['2a00', '2a01%02x' % STAGE_GU_4U13] and hexes(g4[1][S67], lens)[1] == '2a010d', \
        'g1 s67 no longer says that GU numbers 4U stage 13 as 250'
    body = [bytes.fromhex(x) for x in S1_GU[:-1]]
    b = lambda *x: bytes(x)
    toks = [b(OP_STAGE, 0), b(OP_STAGE, 1, STAGE_GU_4U13), b(OP_WEAK, 0)] + body + [b(OP_WEAK, 2), b(OP_AREA, 0),
            b(OP_AREA, 1, SLEEP_AREA)] + body + [b(OP_AREA, 2), b(OP_CALL, S71), b(OP_AREA, 0xff), b(OP_WEAK, 0xff),
            b(OP_STAGE, 2)] + body + [b(OP_STAGE, 0xff), b'\xff']
    s1 = b''.join(toks)
    assert emc.tokens(s1, lens) == toks
    return s1


def hexes(s, lens):
    return [t.hex() for t in emc.tokens(s, lens)]


# 0.7.4 (Nachtrag 6, 2026-12-16), his arrival, C unless marked: 4U em035's g20 s0 is `14 43` alone: g1 s67 = (stage 13)
# own point 8 (`01 00 05 08 08`; on the Everwood 0x689f7c reads stage 13's fixed point table by piece) + 2/42. GU's
# g20 s0 is `88 a0 00 00 a1 00` (Capcom's: no script of GU's table calls s67, its stage case 250 = 4U's 13 kept). So
# his g20 s0 = GU's `88 a0 00 00 a1 00` (88 clears GU's arrival event bit 16, 0x851fc -> 0xc267c; 4U's g20 has no 88,
# 4U clears the bit elsewhere (0x954714 in its interpreter, the path not traced, S), and without it GU's root would
# start g20 again, 0x836d0) + 4U's s67 written out with the point as 8 | 0x80 (module/area4u.c area4u_point: the
# Everwood's 4U point 8 of the area's piece, section OP4U, tools/leave4u.py own_point_records13).
MAP_FOLDER = 36                                # maps/4u/everwood_kirin (tools/leave4u.py PORTS)


def arrival(out, u35, lens, notes):
    import ai4u
    assert hexes(out[20][0], lens) == ['88', 'a00000', 'a100', 'ff'], 'GU g20 s0 changed'
    assert hexes(u35[20][0], lens) == ['1443', 'ff'], '4U em035 g20 s0 changed'
    v = ai4u.stage_view(u35, 13, lens)
    assert hexes(v[1][S67], lens) == ['0100050808', '00022a', 'ff'], '4U g1 s67 (stage 13) changed'
    s = ai4u.arrival_g20(u35, lens, {13: STAGE_GU_4U13}, notes, 'g20 s0 (arrival)', ours=out,
                         head=ai4u.GU_ARRIVAL)
    assert ai4u.own_points(ai4u.emc.em_only(s, STAGE_GU_4U13, lens, OP_STAGE), lens) == [8], hexes(s, lens)
    ai4u.check_own_points(s, lens, 'em035', [(13, STAGE_GU_4U13)], 'Oroshi Kirin arrival', notes,
                          entry='oroshi_kirin', where13=MAP_FOLDER)
    return s


def area_kind_scripts():
    """the group-1 scripts GU code picks for him by number: Kirin's area_act_tbl record (tools/routes_hm.py's reader)"""
    import routes_hm
    routes_hm.gu_move(KIRIN_AAT)
    pairs, aat = routes_hm._MOVE
    rec = aat[12 + 44 * pairs[0x0b]:][:44]
    return sorted(set(rec[:26]) - {0})


def reached(groups, lens):
    """{(group, script)} reached from g0 s0, every script of groups 2.. and the area kinds"""
    todo = [(0, 0)] + [(g, s) for g in range(2, len(groups)) for s in range(len(groups[g]))]
    todo += [(1, s) for s in area_kind_scripts()]
    seen = set()
    while todo:
        x = todo.pop()
        if x in seen or x[0] >= len(groups) or x[1] >= len(groups[x[0]]): continue
        seen.add(x)
        for t in emc.tokens(groups[x[0]][x[1]], lens):
            if len(t) == 2 and t[0] in (0x14, 0x20): todo.append((1 if t[0] == 0x14 else 0, t[1]))
    return seen


def acts(groups, live, lens):
    return {(t[1], t[2]) for g, s in live for t in emc.tokens(groups[g][s], lens) if t[0] == 0 and len(t) == 3}


def cmdtbl(gu, tbl_4u, lens, notes):
    """the table's bytes: gu = GU em011_00_cmdtbl, tbl_4u = 4U em034_cmd (em035.arc's)"""
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em011_00_cmdtbl does not rebuild byte for byte'
    u = emc.parse(emc.to_gu(tbl_4u))[1]
    out = [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g]
    for (gi, si), diff in OWN.items():
        a, b = hexes(out[gi][si], lens), hexes(emc.em_only(u[gi][si], EM_OROSHI, lens), lens)
        assert len(a) == len(b) and [(x, y) for x, y in zip(a, b) if x != y] == diff, \
            ('g%d s%d: GU\'s and 4U Oroshi\'s differ otherwise now' % (gi, si), [(x, y) for x, y in zip(a, b) if x != y])
        out[gi][si] = bytes.fromhex(''.join(b))
    a, b = hexes(out[1][45], lens), hexes(emc.em_only(u[1][45], EM_OROSHI, lens), lens)   # 0.7.1: 4U's 7/62 arm
    i = a.index('6a0104')
    assert a[i - 1] == '6a00' and a[:i] + ARM_62 + a[i:] == b, 'g1 s45: GU\'s and 4U\'s differ otherwise now'
    out[1][45] = bytes.fromhex(''.join(b))
    a, b = hexes(out[1][73], lens), hexes(emc.em_only(u[1][73], EM_OROSHI, lens), lens)   # 0.7.1: GU's repeat guard
    assert a == S73_GU[0] + b[:-1] + S73_GU[1] + b[-1:], 'g1 s73: GU\'s and 4U\'s differ otherwise now'
    out[1][73] = bytes.fromhex(''.join(b))
    out[0][1] = calm_walk(out, [[emc.em_only(s, EM_OROSHI, lens) for s in grp] for grp in u], lens)   # 0.7.2
    out[20][0] = arrival(out, [[emc.em_only(s, EM_OROSHI, lens) for s in grp] for grp in u], lens, notes)  # 0.7.4
    for si in (G1_COMBO, G1_HOPS):
        assert hexes(out[1][si], lens) == hexes(emc.em_only(u[1][si], EM_OROSHI, lens), lens), \
            'g1 s%d is no longer 4U Oroshi\'s' % si
    assert [tuple(t[1:]) for t in emc.tokens(out[1][G1_COMBO], lens) if t[0] == 0 and len(t) == 3 and t[1] == 7] == \
        [(7, 31), (7, 29)], 'g1 s48 is no longer the ice combo (2/9 7/31 2/9 7/29)'
    assert not any(t[0] == OP_VAR for grp in out for s in grp for t in emc.tokens(s, lens) if len(t) > 1 and
                   t[1] in (0, 1)), 'a variant switch is left'
    live = reached(out, lens)
    bad = sorted(a for a in acts(out, live, lens) if a in NOT_REACHED)
    assert not bad, ('GU Kirin\'s lightning / hop actions still reached', bad,
                     sorted(x for x in live if any((t[1], t[2]) in NOT_REACHED for t in emc.tokens(out[x[0]][x[1]], lens)
                                                if t[0] == 0 and len(t) == 3)))
    gu_live = reached([[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g], lens)
    gone = sorted(acts([[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g], gu_live, lens) -
                  acts(out, live, lens))
    assert (7, 62) in acts(out, live, lens), '7/62 is not reached'
    u35 = [[emc.em_only(s, EM_OROSHI, lens) for s in grp] for grp in u]
    missing = acts(u35, reached(u35, lens), lens) - acts(out, live, lens)
    assert missing == GAP_4U, ('4U em035 actions not reached in his table', sorted(missing), 'known', sorted(GAP_4U))
    notes.append('AI table: GU em011_00_cmdtbl reduced to variant 1, 4U Oroshi\'s g0 s22 (`0b 01 01`: 4U weights, `14 30` '
                 'ice combo 7/31 7/29), g0 s14 / s18 (`14 35` hop series), g1 s45 (`6a CASE 6`: 7/62 80 %% / 7/29 20 %%, '
                 'quest rank 6), g1 s73 (GU\'s `6e CASE 0x51 -> 14 19` out) and on the Everwood (stage case 250) g0 s1 '
                 '= 4U\'s g1 s71 calm walk (2/9, 2/0, 1/0 / 1/3 / 1/4 / 1/5; GU\'s patrol when weakened or in area 2) '
                 'back; actions no longer reached: %s (asserted: none of %s); 4U actions not reached: %s'
                 % (gone, sorted(NOT_REACHED), sorted(GAP_4U) or 'none'))
    return emc.build(out, ver)

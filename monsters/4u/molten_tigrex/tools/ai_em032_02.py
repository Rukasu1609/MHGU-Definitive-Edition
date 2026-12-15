"""ai_em032_02.py : Molten Tigrex's own AI table enemy\\cmd_tbl\\em032_02_cmdtbl (manifest field 37), for
build_em032_02_arc.py: 4U em080_cmd in GU's Tigrex table language. C unless marked (2026-12-14, scratch molten/ai*.py).

4U (C): em080.arc ships its OWN em080_cmd. Against em011_cmd (Tigrex's, which Brute shares) it has groups 10 (3
scripts, frenzy), 18 (5, frenzy) and 21 (1, Apex) empty and a Molten-only group 17 (one script); every other group is
em011_cmd's byte for byte (asserted). Its em-80 cases sit inside the shared scripts (op 0x46 switches).
GU (C): em032_00_cmdtbl keeps those em-80 cases as variant-2 cases (op 0x92). Reduced to variant 2, GU's table equals
4U em080_cmd reduced to em 80 in 127 scripts; the others differ only by GU's edits that GU made for every variant
(4U em011 reduced to em 11 differs from GU reduced to variant 0 in exactly the same scripts): 4U stage numbers -> GU
stage numbers, GU's engine patrol / area move for 4U's routing scripts (g0 s1, g0 s21, g20 s0), 4U's Apex blocks (op
0x91) cut, GU's hyper blocks (op 0x9b) added, the 4U-only arms of g8 s0 (1/0) and g16 s0 (cond 6f 5 -> 1/50) cut, g1
s17's call of s51 replaced by 7/4, two condition-0x41 blocks of g0 s2 / s12 cut. Those stay GU's: they are GU's
language for the same 4U behaviour (Tigerstripe's / Rusted's rule).
Where GU lost Molten's own path (C):
  - g0 s0: 4U sends em 80 to his own idle g0 s22 (`20 16`: no area routing, a stage-7 case: area 1 -> script 0x23,
    else 0x31) in two arms where Tigrex goes to g0 s1 (idle and area routing); GU's variant-2 case kept only the
    third arm (`20 17`, g0 s23) and sends variant 2 to `20 01` (GU's engine patrol, which also moves areas) in those
    two. Restored: `20 16` (asserted: exactly two `20 01` after `14 18` / `0a 02`, as 4U's em-80 body). GU's own g0
    s22 is 4U's with the stage case 7 -> 0x11 (GU's number for 4U stage 7, C), a real GU stage (17); ours takes
    Tower Summit's alias number 249 there instead (maps/4u/tower_summit/package.toml ai_stage, allocations.toml
    ai_stage_maps: the alias reports it to his table), so on Tower Summit he idles in area 1 as 4U's case 7 says.
  - groups 10 / 18: empty in em080_cmd (no frenzy, 4U gate 0x684970: Molten is not frenzy / Apex eligible); GU's g10
    reaches GU-only actions (0/255, 1/10, 2/11, 2/47..49, 7/33). Emptied, as 4U's.
  - group 17: em080_cmd's g17 s0 (0c switch -> 7/32 or 3/11, 3/9, 3/2; script 2; Apex block -> 7/6 (Molten is never
    Apex: its else body); 7/13). GU's table has an empty group 17. Taken over with the Apex block reduced to its else.
    What makes 4U run group 17 (a class action kind 17, S) is not found: OPEN.
GU's own scripts beyond 4U's numbers (0.1.4, 2026-12-14; 4U em080_cmd: g0 50 scripts, g1 88; GU: 53 / 170), C:
  - who starts them: GU code picks group-1 scripts by number only through the area_act_tbl record (0xb4e58 ->
    0x69c1c8 obj[+0x14 + kind]; all 88 writers of the mini script `14 n ff` at enemy+0xba35 take 0xb4e58's result).
    Tigrex's record (registry index 27, the one his em record uses) names only g1 s150..s164 (and 0): GU's engine area
    moves, GU's language for 4U's routing (kept, unchanged; asserted: they call no script).
  - g0 s50 is reached only from g0 s6's variant switch case 4 (Grimclaw; cut by the variant-2 reduction), g0 s51 only
    from g0 s6's op 0x9b block (the interpreter's 0x8541c -> 0x8cc84: body only while enemy+0xb720 != 0, set to 1 by
    0xca720 alone = GU's hyper state; 4U has no hyper), g0 s52 from nothing. g1 s88..s149 and s165..s169 are reached
    only through those (asserted below by a reference walk from every other script).
  - so: op 0x9b blocks (g0 s6, g1 s19, g1 s20) reduced to their else body (4U's), g0 s50..s52, g1 s88..s149 and
    s165..s169 emptied to `ff` (GU's own empty scripts, e.g. g1 s111, are that), the script counts kept so every index
    GU code can pick stays in range. No action of a reachable script changes (asserted).
  - 4U's 1/17 (g0 s1) and 3/22 (g20 s0) are not missing by mistake: 4U em80's root never jumps to g0 s1 (`20 01`; its
    two such arms go to s22, asserted in root()) and no other em-80 script does; 3/22 is g20 s0's case for 4U stage 13
    only, not one of his stages. GU's g0 s1 (engine patrol) and g20 s0 (engine arrival) stay GU's.
Every reached native action of the result is in GU's variant-2 table or in 4U em080_cmd (asserted).
0.1.5 (PR 89 Nachtrag 3, 2026-12-15; side-session audit-missing-moves.md, C):
  - g8 s0 = 4U's: `0a CASE 0 -> 1/0, ELSE` GU's body (op 0x0a reads the unit's alert byte rec+0x2c0, GU handler
    0x8472c; 0 = no hunter noticed). GU cut that arm for every Tigrex variant, its class still plays 1/0
    (uEm032_00's cat-1 dispatcher 0xe26f48 handles 1/0..1/33, case 0 at 0xe26ffc). tools/ai4u.py unalerted_first;
  - asserted (Oroshi's rule): on his map (4U stage 7 = Tower Summit, ai stage 249) every action 4U em080's table can
    start is started by a reachable script here, but GAP_4U below.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ai4u, emc

PATH = 'enemy\\cmd_tbl\\em032_02_cmdtbl'
EM_TIGREX, EM_MOLTEN = 11, 80                  # 4U
VAR2, OP_VAR, OP_APEX = 2, 0x92, 0x91          # GU variant switch, 4U Apex test (notes/frenzy-apex.md)
EMPTY_GROUPS = (10, 18)                        # frenzy groups: empty in 4U em080_cmd
G17 = 17
IDLE = 0x16                                    # g0 s22, his idle (root arms `20 16`)
CASE_7_4U, GU_CASE_7, TOWER_CASE = '2a0107', '2a0111', '2a01f9'   # 4U stage 7, GU's 17, Tower Summit's ai_stage 249
OP_HYPER = 0x9b                                # GU: body while enemy+0xb720 != 0 (hyper, 0xca720), else body otherwise
N4U_G0, N4U_G1 = 50, 88                        # 4U em080_cmd's script counts
AREA_KINDS = range(150, 165)                   # Tigrex's area_act_tbl record (index 27): GU's engine area moves
TIGREX_AAT = 'em032_00'
STAGE_4U, TOWER_STAGE = 7, 0xf9                # his map: 4U stage 7, Tower Summit's ai stage 249
KIND8_GU = 155                                 # GU Tigrex's area kind 8 (landing): record 27 byte 8 (C, routes_hm)
ARRIVAL = {}                                   # cmdtbl() fills it: {'kind8': his own landing script} (section AATO)
GAP_4U = {   # 4U em080 actions on his map not started by a reachable script here, C unless marked
    (1, 50): 'g16 s0 (`6f 05` arm): no GU way, uEm032_00\'s cat-1 dispatcher 0xe26f48 handles 1/0..1/33 only (its '
             'default ends the action, 0xe27598)',
    (3, 12): 'g1 s8, 4U\'s area leave (g0 s0 `61 .. 14 08`): GU\'s root has its engine area move there (`61 .. 9e 00 '
             '00`), which runs his area kinds g1 s154..s156 (3/1 3/0 3/4, 3/2, 3/11 3/10): GU\'s language for the leap',
    (3, 14): 'the same (g1 s8)'}


def area_kind_scripts():
    """the group-1 scripts GU code can pick for him: Tigrex's area_act_tbl kinds (tools/routes_hm.py's reader)"""
    import routes_hm
    routes_hm.gu_move(TIGREX_AAT)
    pairs, aat = routes_hm._MOVE
    rec = aat[12 + 44 * pairs[0x20]:][:44]
    return sorted(set(rec[:26]) - {0})


def reached(groups, lens):
    """{(group, script)} reached through `14 n` / `20 n` from every group-0 script below 4U's count, every script of
    groups 2.. and the area kinds"""
    todo = [(0, s) for s in range(min(N4U_G0, len(groups[0])))] + [(g, s) for g in range(2, len(groups))
                                                                     for s in range(len(groups[g]))]
    todo += [(1, s) for s in area_kind_scripts()]
    seen = set()
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x)
        for t in emc.tokens(groups[x[0]][x[1]], lens):
            if len(t) == 2 and t[0] in (0x14, 0x20): todo.append((1 if t[0] == 0x14 else 0, t[1]))
    return seen


def hexes(s, lens):
    return [t.hex() for t in emc.tokens(s, lens)]


def reduce_gu(s, lens):
    for op in (0x91, OP_VAR):
        s = emc.em_only(s, VAR2, lens, op)
    return s


def root(g0s0, u0s0, lens):
    """GU's g0 s0 reduced to variant 2 with 4U's two `20 16` arms back"""
    gu = hexes(reduce_gu(g0s0, lens), lens)
    u = hexes(emc.em_only(u0s0, EM_MOLTEN, lens), lens)
    assert [x for x in u if x.startswith('20')] == ['2015', '2017', '2016', '2016'], u
    hits = [i for i in range(1, len(gu)) if gu[i] == '2001' and gu[i - 1] in ('1418', '0a02')]
    assert len(hits) == 2 and [x for x in gu if x.startswith('20')] == ['2015', '2017', '2001', '2001'], gu
    for i in hits: gu[i] = '2016'
    return bytes.fromhex(''.join(gu))


def acts(groups, lens):
    return {(t[1], t[2]) for grp in groups for s in grp for t in emc.tokens(s, lens) if t[0] == 0 and len(t) == 3}


def cmdtbl(gu, tbl_4u, tbl_4u_tigrex, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em032_00_cmdtbl does not rebuild byte for byte'
    u = emc.parse(emc.to_gu(tbl_4u))[1]
    k = emc.parse(tbl_4u_tigrex)[1]
    for gi in range(len(u)):
        if gi in EMPTY_GROUPS + (G17,): continue
        assert u[gi] == k[gi], '4U em080_cmd group %d is no longer em011_cmd\'s' % gi
    assert all(not u[gi] for gi in EMPTY_GROUPS) and len(u[G17]) == 1 and not k[G17], '4U em080 group layout changed'
    assert len(g) == len(u) and not g[G17], 'GU em032_00_cmdtbl group layout changed'
    out = [[reduce_gu(s, lens) for s in grp] for grp in g]
    out[0][0] = root(g[0][0], u[0][0], lens)
    s22 = hexes(out[0][IDLE], lens)
    assert s22.count(GU_CASE_7) == 1 and hexes(emc.em_only(u[0][IDLE], EM_MOLTEN, lens), lens) == [
        CASE_7_4U if x == GU_CASE_7 else x for x in s22], 'g0 s22 is no longer 4U\'s with GU\'s stage number'
    out[0][IDLE] = bytes.fromhex(''.join(TOWER_CASE if x == GU_CASE_7 else x for x in s22))
    for gi in EMPTY_GROUPS: out[gi] = []
    # 0.1.5 (PR 89 Nachtrag 3): g8 s0 = 4U's, its unalerted arm 1/0 first
    out[8][0] = ai4u.unalerted_first(out[8][0], emc.em_only(u[8][0], EM_MOLTEN, lens), lens, notes, 'g8 s0')
    out[G17] = [emc.em_only(u[G17][0], -1, lens, OP_APEX)]      # Molten is never Apex: the block's else body
    assert hexes(out[G17][0], lens)[-3:] == ['000706', '00070d', 'ff'], hexes(out[G17][0], lens)
    # GU's scripts beyond 4U's numbers (see the module text): hyper blocks -> else, the unreachable ones emptied
    hyper = [(gi, si) for gi, grp in enumerate(out) for si, s in enumerate(grp)
             if any(t[0] == OP_HYPER for t in emc.tokens(s, lens))]
    assert hyper == [(0, 6), (1, 19), (1, 20)], ('GU\'s hyper blocks moved', hyper)
    for gi, si in hyper: out[gi][si] = emc.em_only(out[gi][si], -1, lens, OP_HYPER)
    kinds = area_kind_scripts()
    assert kinds and set(kinds) <= set(AREA_KINDS), ('Tigrex\'s area_act_tbl kinds changed', kinds)
    assert not any(t[0] in (0x14, 0x20) for s in AREA_KINDS for t in emc.tokens(out[1][s], lens)), \
        'an area kind script calls a script'
    dead = [(0, s) for s in range(N4U_G0, len(out[0]))] + \
           [(1, s) for s in range(N4U_G1, len(out[1])) if s not in AREA_KINDS]
    live = reached(out, lens)
    assert not set(dead) & live, ('a GU-only script is reached', sorted(set(dead) & live))
    assert all((1, s) in live for s in kinds)
    keep = {x: out[x[0]][x[1]] for x in live}
    for gi, si in dead: out[gi][si] = b'\xff'
    assert reached(out, lens) == live and all(out[g_][s_] == b for (g_, s_), b in keep.items()), \
        'emptying changed a reached script'
    notes.append('AI table: GU-only scripts beyond 4U\'s counts emptied (unreachable without GU\'s hyper state or '
                 'Grimclaw\'s variant case: g0 s%d..s%d, g1 s%d..s%d except the area kinds %s); hyper blocks %s -> '
                 'their else bodies' % (N4U_G0, len(out[0]) - 1, N4U_G1, len(out[1]) - 1, kinds, hyper))
    assert not any(t[0] in (OP_VAR, 0x46, OP_APEX) for grp in out for s in grp for t in emc.tokens(s, lens)
                   if len(t) > 1 and t[1] in (0, 1)), 'a species switch is left'
    u_acts = acts([[emc.em_only(emc.em_only(s, EM_MOLTEN, lens), -1, lens, OP_APEX) for s in grp] for grp in u], lens)
    gu_acts = acts([[reduce_gu(s, lens) for s in grp] for grp in g], lens)
    mine = acts(out, lens)
    assert mine <= u_acts | gu_acts, sorted(mine - u_acts - gu_acts)
    gu_only = sorted(mine - u_acts)
    area = acts([[out[1][s] for s in kinds]], lens)
    notes.append('AI table: GU em032_00_cmdtbl reduced to variant 2 (GU\'s language for 4U\'s scripts) with 4U em080\'s '
                 'root arms g0 s0 -> g0 s22 back, groups 10 / 18 emptied (4U: none), 4U\'s g17 s0 (Apex block -> else); '
                 '%d actions; GU-only actions left: %s (in GU\'s area kind scripts g1 s150..s164: %s; elsewhere: %s); '
                 '4U actions GU\'s variant-2 table never starts and this one does: %s' % (
                     len(mine), gu_only, sorted(set(gu_only) & area), sorted(set(gu_only) - area),
                     sorted(mine - gu_acts)))
    u80 = [[emc.em_only(emc.em_only(s, EM_MOLTEN, lens), -1, lens, OP_APEX) for s in grp] for grp in u]
    # 4U's arrival (PR 89 Nachtrag 4): g20 s0 as his landing kind 8 (GU's s155 `3/2` = the first action of 4U's g1 s48)
    assert ai4u.hexes(out[1][KIND8_GU], lens) == ['000302', 'ff'], 'GU Tigrex kind 8 is no longer `3/2`'
    assert ai4u.hexes(out[1][0x30], lens)[0] == '000302' and ai4u.hexes(out[1][0], lens)[:2] == ['7e0000', '000d00'], \
        'g1 s48 / s0 are no longer 4U\'s landing / tired rest'
    out[1].append(ai4u.arrival_4u(u80[20][0], lens, {STAGE_4U: TOWER_STAGE}, notes, 'kind 8 (landing)'))
    ARRIVAL.update(kind8=len(out[1]) - 1)
    ai4u.check_reach(u80, out, lens, [(STAGE_4U, TOWER_STAGE)], kinds + [ARRIVAL['kind8']], GAP_4U, notes,
                     label='Molten')
    return emc.build(out, ver)

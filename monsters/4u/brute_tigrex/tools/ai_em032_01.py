"""ai_em032_01.py : Brute Tigrex's own AI table enemy\\cmd_tbl\\em032_01_cmdtbl (manifest field 37), for
build_em032_01_arc.py (0.1.x, PR 89 Nachtrag 3, 2026-12-15; side-session audit-missing-moves.md). C unless marked.

Until then he ran GU em032_00_cmdtbl unchanged (manifest field 37 = Tigrex's file): GU keeps 4U's Brute branches as
its variant-1 cases (op 0x92), 4U runs him on Tigrex's em011_cmd (em012.arc ships it byte for byte, asserted in
build_em032_01_arc.py shared_4u) with his em-12 cases (op 0x46). Ours = GU's table reduced to variant 1 (GU's language
for 4U's scripts, Molten Tigrex's rule: GU's engine patrol / area move, its stage numbers, its hyper blocks that never
run for him) with what GU lost of 4U's em-12 path back:
  - g8 s0: 4U's `0a CASE 0 -> 1/0, ELSE` around GU's body (op 0x0a reads the unit's alert byte rec+0x2c0, GU handler
    0x8472c). GU cut the arm for every Tigrex variant, its class still plays 1/0 (uEm032_00's cat-1 dispatcher
    0xe26f48, 1/0..1/33, case 0 at 0xe26ffc). tools/ai4u.py unalerted_first;
  - g0 s1 (patrol): 4U's body in GU's language on his maps (tools/ai4u.py patrol_4u; PATROL_STAGES): 4U's route walks
    (op 06, no GU form) -> GU's engine patrol, which also runs his sleep / eat spots (maps' [behaviour]);
  - asserted (Oroshi Kirin's rule): on each of his maps every action 4U's em-12 table can start is started by a script
    reachable here (roots g0 s0, groups 2.., Tigrex's area kinds g1 s150..s164), but GAP_4U.
GU-only actions (the user's rule 2026-12-15: drop one only if 4U can never reach it): with real roots (g0 s0, groups
2.., his area kinds) the only GU-only actions this table reaches are his area kinds' (GU's engine area move: 3/0 3/33
7/60 7/61 and the like): GU's language for 4U's area routing, kept. The audit's "about 30 GU-only actions in g1
s88..s139" are GU scripts no root reaches (GU's hyper state / Grimclaw's case): nothing to drop.
PR 89 Nachtrag 4 (2026-12-15, the user's "bau alles wie in MH4U"), C unless marked: his arrival is 4U's. 4U runs g20 s0
at the arrival (`2a CASE 13 -> 3/22, ELSE -> 14 30` = g1 s48: 3/2 landing + the stage-4 own-point walk; then `41 00 14
-> 14 00` = when tired g1 s0: `7e 00 00 -> 13/0`). GU's leap types 0 / 1 (record 27) end the move with kind 8 = s155
`3/2` alone (handlers 0x96684 / 0x96fa0, Rusted Kushala's note); GU's g20 s0 `88 a0 a1` walks in walkers only. His own
record (section AATO, module/area_kinds.c) puts 4U's g20 s0 body (tools/ai4u.py arrival_4u) as kind 8, appended to
group 1: the landing and 4U's tired 13/0 after it. GU's 0x7e = 4U's (GU's own g1 s0 keeps it, ai4u.ARRIVAL_OK).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ai4u, emc

PATH = 'enemy\\cmd_tbl\\em032_01_cmdtbl'
EM_BRUTE = 12                                  # 4U
VAR1, OP_VAR, OP_APEX = 1, 0x92, 0x91          # GU variant switch, 4U Apex test (Brute is never Apex: else arm)
DONOR_INDEX = 27                               # GU Tigrex's registry index (allocations.toml donor_index)
# 4U stage -> the stage his table reads there: Volcanic Hollow 12, Dunes 5, Primal Forest 13, Heaven's Mount alias 24
# (he has no ai_stage_maps for it: GU's host number), night Dunes 248 (ai_stage_maps)
PATROL_STAGES = {15: 12, 17: 5, 3: 13, 5: 24, 18: 248}
LEAVE = ('4U\'s area leave (g0 s0 `54 .. 14 07` / `61 .. 14 08` -> g1 s7 / s8 / s54: turn to the exit, walk, leap): '
         'GU\'s root runs its engine area move there (`61 .. 9e 00 00`, `54` arm empty) with Tigrex\'s area kinds '
         'g1 s150..s164: GU\'s language for the same move, kept')
KIND8_GU = 155                                 # GU Tigrex's area kind 8 (landing): record 27 byte 8 (C, routes_hm)
ARRIVAL = {}                                   # cmdtbl() fills it: {'kind8': his own landing script} (section AATO)
GAP_4U = {   # 4U em-12 actions on his maps not started by a reachable script here, C
    (1, 50): 'g16 s0 frenzy start: played by the core (module/frenzy.c START_ROW(0x120, em011)); GU\'s class has no '
             '1/50 (cat-1 dispatcher 0xe26f48: 1/0..1/33)',
    (2, 43): LEAVE, (2, 44): LEAVE, (3, 12): LEAVE, (3, 14): LEAVE}


PATROL_S = 35                                  # 4U's patrol script (g0 s1's `14 23`)
PATROL4U_OPS = {'36': '96', '4d': '97'}        # 4U op 0x36 / 0x4d -> GU op 0x96 / 0x97 (tools/patrol4u.py)


def patrol_s35(gu_s, u_s, lens, notes):
    """g1 s35 (PR 89 Nachtrag 8, C): 4U's em-12 body `4e 00 4e 02 2a {17, 18: 36 01 00, else 36 00 00} 4e ff 4d 00`
    (4U's word-7 route 1 on the Dunes, route 0 elsewhere). GU's table kept it in 4U's ops with GU's stage numbers (5,
    248); in GU's language 0x36 / 0x4d are no-ops (GU's op table 0x837ac: both -> its default 0x8470c), so every `14 23`
    of his g0 s1 walked nothing. Ours: the same body with op 0x96 / 0x97 (module/patrol4u.c gives 0x96 4U's route)"""
    g, u = ai4u.hexes(gu_s, lens), ai4u.hexes(u_s, lens)
    conv = lambda h: (h[:2] + '01%02x' % PATROL_STAGES[int(h[4:], 16)] if h[:4] == '2a01' else
                      PATROL4U_OPS.get(h[:2], h[:2]) + h[2:])
    assert [x if x[:4] != '2a01' else x[:4] + '%02x' % PATROL_STAGES[int(x[4:], 16)] for x in u] == g, \
        'GU g1 s35 is no longer 4U\'s em-12 patrol body with GU\'s stage numbers'
    out = [conv(x) for x in u]
    assert sum(x[:2] == '96' for x in out) == 3 and '9700' in out and not any(x[:2] in PATROL4U_OPS for x in out)
    notes.append('g1 s35: 4U\'s patrol (route 1 on stages 17 / 18) in GU\'s ops 0x96 / 0x97 (GU kept 4U\'s 0x36 / '
                 '0x4d: no-ops in GU)')
    return bytes.fromhex(''.join(out))


def cmdtbl(gu, tbl_4u, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em032_00_cmdtbl does not rebuild byte for byte'
    k = emc.parse(tbl_4u)[1]
    assert len(k) == 23 and not k[22] and len(g) == 21, 'group layout changed'
    u = [[emc.em_only(emc.em_only(s, EM_BRUTE, lens), -1, lens, OP_APEX) for s in grp] for grp in k[:21]]
    out = [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g]
    out[8][0] = ai4u.unalerted_first(out[8][0], u[8][0], lens, notes, 'g8 s0')
    assert ai4u.hexes(out[0][1], lens)[-6:] == ai4u.PATROL_GU + ['ff'], 'GU g0 s1 no longer ends in its engine patrol'
    out[0][1] = ai4u.patrol_4u(u[0][1], lens, PATROL_STAGES, notes, g1=out[1])
    out[1][PATROL_S] = patrol_s35(out[1][PATROL_S], u[1][PATROL_S], lens, notes)
    assert not any(t[0] == OP_VAR for grp in out for s in grp for t in emc.tokens(s, lens)), 'a variant switch is left'
    # 4U's arrival (PR 89 Nachtrag 4): g20 s0 as his landing kind 8 (GU's s155 `3/2` = the first action of 4U's g1 s48)
    assert ai4u.hexes(out[1][KIND8_GU], lens) == ['000302', 'ff'], 'GU Tigrex kind 8 is no longer `3/2`'
    out[1].append(ai4u.arrival_4u(u[20][0], lens, PATROL_STAGES, notes, 'kind 8 (landing)'))
    ARRIVAL.update(kind8=len(out[1]) - 1)
    ai4u.check_reach(u, out, lens, sorted(PATROL_STAGES.items()), ai4u.aat_kinds(DONOR_INDEX) + [ARRIVAL['kind8']],
                     GAP_4U, notes, label='Brute')
    return emc.build(out, ver)

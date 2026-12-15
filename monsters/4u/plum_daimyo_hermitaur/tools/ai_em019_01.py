"""ai_em019_01.py : Plum Daimyo Hermitaur's own AI table enemy\\cmd_tbl\\em019_01_cmdtbl (manifest field 37), for
build_em019_01_arc.py: GU's em019_00_cmdtbl reduced to variant 1, with 4U's em-108 body of g0 s3. C unless marked
(2026-12-10; notes/study-4u.md item 2).

4U em108.arc ships em107.arc's em107_cmd byte for byte (as em108_cmd): Daimyo Hermitaur and Plum share one table whose
only species switch (op 0x46, cases 107 / 108) is g0 s3. GU kept it as an op-0x92 variant switch (g0 s3, the only one)
and changed it in three ways (asserted below):
  1. the lead block `29 00 29 01 64 6f 00 07 6f 01 01 14 6d 6f 02 6f ff 29 02 29 ff` (in 4U for BOTH species, before the
     switch: under class condition 7, call g1 s109) is gone for every variant;
  2. Plum's arm `29 01 64 -> 20 13, else 6a 01 06 -> 20 14 (g0 s20), else 20 06` lost its rank case: GU's variant 1 has
     `29 01 64 -> 20 13, else 20 06`;
  3. GU added `4b 00 00 13 00 { 0c .. 00 07 08 .. 02 .. 14 9a .. } 4b ff` after two arms, for both variants (its own
     weights per variant).
This table takes 4U's em-108 body of g0 s3 (Ash Kecha Wacha's / Emerald Congalala's rule: the subspecies' own 4U
script where GU changed or added to it) WITHOUT 4U's lead block 1 (a DEVIATION, S: GU dropped it for Daimyo Hermitaur
too, and the block tests class condition 7, which GU's slot 133 0xdb9434 answers with its own code, not read; 4U's
condition 7 meaning is not read either: notes/plan.md Open). So: 4U's rank case 2 is back (op 0x6a = GU 0x3a8d68: 5 at
G rank; its `06` case never matched in 4U's quests either, both are quest rank 5, study item 2), GU's addition 3 is
left out (4U's Plum has no such block). Every other script: GU's variant-1 body (GU's table has no other switch; its
other changes, the engine area moves and the 62 scripts past 4U's 138 in group 1, are GU's for both variants).
PR 89 Nachtrag 3 (2026-12-15; side-session audit-missing-moves.md), C: the lead block is BACK (the DEVIATION above is
closed). GU's slot 133 0xdb9434 answers condition 7 with 4U's own test (case 7 at 0xdb94b4): the stage his table reads
(vtable +0x9c, S: the stage number his op 0x2a reads) is 248 (GU's number for 4U stage 18, the night Dunes), he stands in area 3 (unit +0x1054), his HP ratio
(rec +0x370 / +0x374) is below a constant, and a point of kind 2 / 3 is found (0x49450); else 0. So on his own map
(the Dunes, GU 5) it is never true, as in 4U on stage 17: the block costs nothing there and is 4U's where it holds.
g1 s109 (2/0 or 2/2, 1/50) is GU's = 4U's. Also checked (audit item 5): his frenzy start rows (1/23 / 1/24 / 1/25
first, 1/29 later) are played by the core (module/frenzy.c START_ROW(0x113, em107), C), and the slam's attack record
50 by module/em019_01.c (hook 0xdb88b8, C): nothing missing there.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ai4u, emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em019_01_cmdtbl'
PATH_4U = 'enemy\\em108\\data\\em108_cmd'      # = em107.arc's em107_cmd (C, asserted by the arc builder)
EM_DAIMYO, EM_PLUM, OP_EM = 107, 108, 0x46     # 4U
VAR0, VAR1, OP_VAR = 0, 1, 0x92                # GU
SWITCH = {(0, 3)}
H = lambda s: bytes.fromhex(s.replace(' ', ''))
LEAD = H('2900 290164 6f0007 6f0101 146d 6f02 6fff 2902 29ff')                    # 4U, both species
RANK_4U = H('2902 6a00 6a0106 2014 6a02 2006 6aff 29ff')                           # 4U em 108
RANK_GU = H('2902 2006 29ff')                                                      # GU variant 1
DONOR_INDEX = 17                               # GU Daimyo's registry index (allocations.toml donor_index)
PATROL_STAGES = {17: 5}                        # his map: 4U stage 17 = GU's Dunes 5
GAP_4U = {   # 4U em-108 actions on the Dunes not started by a reachable script here
    (1, 29): 'g16 s0 frenzy start (later): played by the core (module/frenzy.c s_em107_later, START_ROW(0x113), C)'}
# PR 89 Nachtrag 4 (2026-12-15, "bau alles wie in MH4U"), C unless marked: his arrival is 4U's g20 s0 (burrowed 7/9,
# else weakened 2/33 / 2/1; 4U's own-point targets per area dropped: GU's walk-in target 0xb50f0 stands, the Desert
# Seltas' rule; S). GU's op 0xa1 (0x8d0e4) asks kind 1 at 0x8d228, which is also his leave walk (area type 2 has only
# kind 1), so the core's hook arrival_walkin @0x8d22c answers his own script (section AARV) for the walk-in alone.
KIND1_GU = 181                                 # GU Daimyo's area kind 1: record 17 byte 1 (C, routes_hm)
ARRIVAL = {}
GU_ADD1 = H('4b00001300 0c00 0c0104 000708 0c02 0cff 0200 02010f 149a 020119 140f 02013c 39 02ff 4b02 4bff')


def cmdtbl(gu, tbl_4u, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em019_00_cmdtbl does not rebuild byte for byte'
    _, u = emc.parse(tbl_4u)
    has = lambda s, op: any(t[0] == op for t in emc.tokens(s, lens))
    sw_gu = {(gi, k) for gi, grp in enumerate(g) for k, s in enumerate(grp) if has(s, OP_VAR)}
    sw_4u = {(gi, k) for gi, grp in enumerate(u) for k, s in enumerate(grp) if has(s, OP_EM)}
    assert sw_gu == SWITCH and sw_4u == SWITCH, ('switch scripts changed', sw_gu, sw_4u)
    plum = emc.em_only(u[0][3], EM_PLUM, lens)
    daimyo = emc.em_only(u[0][3], EM_DAIMYO, lens)
    gu1 = emc.em_only(g[0][3], VAR1, lens, OP_VAR)
    gu0 = emc.em_only(g[0][3], VAR0, lens, OP_VAR)
    # 1: the lead block in 4U (both species), in no GU variant
    assert plum.startswith(LEAD) and daimyo.startswith(LEAD) and LEAD not in gu0 and LEAD not in gu1, 'lead block'
    body = plum[len(LEAD):]
    # 2 + 3: GU's variant-1 body = 4U's em-108 body without the lead block, the rank case and with GU's addition
    assert gu1.count(GU_ADD1) == 2 and body.count(RANK_4U) == 3, 'GU g0 s3 / 4U em-108 body changed'
    assert gu1.replace(GU_ADD1, b'') == body.replace(RANK_4U, RANK_GU), 'GU g0 s3 differs from 4U em 108 otherwise'
    out = [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g]
    out[0][3] = plum                       # 0.1.x (PR 89 Nachtrag 3): with 4U's lead block (module text)
    ops = {t[0] for grp in g for s in grp for t in emc.tokens(s, lens)}
    assert {t[0] for t in emc.tokens(plum, lens)} <= ops
    # g0 s1 (patrol): 4U's em-108 body in GU's language (tools/ai4u.py)
    assert ai4u.hexes(out[0][1], lens)[-6:] == ai4u.PATROL_GU + ['ff'], 'GU g0 s1 no longer ends in its engine patrol'
    out[0][1] = ai4u.patrol_4u(emc.em_only(u[0][1], EM_PLUM, lens, OP_EM), lens, PATROL_STAGES, notes, g1=out[1])
    u108 = [[emc.em_only(s, EM_PLUM, lens, OP_EM) for s in grp] for grp in emc.parse(emc.to_gu(tbl_4u))[1]]
    # PR 89 Nachtrag 4: 4U's arrival g20 s0 as his own walk-in (section AARV, module/area_kinds.c arrival_walkin),
    # appended to group 1; GU's kind 1 (s181) stays his leave walk
    assert ai4u.hexes(out[1][KIND1_GU], lens)[:5] == ['0c00', '0c0104', '000708', '0c02', '0cff'], 'kind 1 changed'
    # Nachtrag 6 (2026-12-16): with 4U's own-point targets (`01 00 05 08 n` -> n | 0x80, module/area4u.c
    # area4u_point, section OP4U), no longer dropped: tools/ai4u.py arrival_g20 (no head, `88` out: the walk-in runs at
    # the arrival already)
    out[1].append(ai4u.arrival_g20(u108, lens, PATROL_STAGES, notes, 'walk-in (AARV)', ours=out, evt=b'', head=b''))
    ARRIVAL.update(walkin=len(out[1]) - 1)
    # stage 17 (GU 5): burrowed `0c 04` -> 7/9, else area 2 -> own point 9, area 7 -> 2, else 0, weakened 2/33 else
    # 2/1 (C, the 4U body)
    v = ai4u.hexes(ai4u.emc.em_only(out[1][-1], PATROL_STAGES[17], lens, 0x2a), lens)
    assert v == ['0c00', '0c0104', '000709', '0c02', '0700', '070102', '0100050889', '070107', '0100050882', '0702',
                 '0100050880', '07ff', '3500', '000221', '3502', '000201', '35ff', '0cff', 'ff'], v
    ai4u.check_own_points(out[1][-1], lens, 'em108', sorted(PATROL_STAGES.items()), 'Plum arrival', notes,
                          entry='plum_daimyo_hermitaur')
    ai4u.check_reach(u108, out, lens, sorted(PATROL_STAGES.items()), ai4u.aat_kinds(DONOR_INDEX) + [ARRIVAL['walkin']],
                     GAP_4U, notes, label='Plum')
    notes.append('AI table: GU em019_00_cmdtbl reduced to variant 1; g0 s3 = 4U em108_cmd\'s em-108 body (its rank case '
                 '`6a 01 06 -> 20 14` back x3, GU\'s addition `4b 00 00 13 00 ...` left out x2) with 4U\'s lead block '
                 '(condition 7 -> g1 s109, both species; GU dropped it for every variant; GU\'s slot 133 0xdb9434 '
                 'still answers condition 7: stage 248 = 4U stage 18, area 3, low HP, a point)')
    return emc.build(out, ver)

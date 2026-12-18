"""build_em032_01_quest.py : Brute Tigrex's 4U quests for MHGU (four caravan quests for the village, four guild quests
for the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Azure Rathalos' (monsters/4u/azure_rathalos/tools/build_em002_01_quest.py: two targets, the
second in round 1, capture, the delivery subquests, the frenzy rows of module/frenzy.c, Heaven's Mount, guests, the
board icons), whose code this repeats; new here: a delivery objective (m01008) and a template board other than 10
(village 6 High Rank). C = read in code / data, S = strong, G = guess.

  build_em032_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/brute_tigrex/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quests' gate).

Quests (C, every 4U quest of quest00 / 01.arc with em 12 as a boss, study-brute-tigrex.md 7; 4U rank byte +0x8a:
2 High, 3 G; caravan -> village, guild -> hub, no Arena or event quests; m10606 / m10927 (Black Gravios 10782 /
11451), m10608 (Stygian 10777, Arena) and m10921 (Black Diablos 11378) stay their owners', with him as a guest there
since 2026-12-14: GUEST_SWAP / GUEST_INTRUDER):
  651    m00611 caravan 6 (High) "Advanced: Tigrex Challenge", Volcanic Hollow: hunt him (area 4, +0xF 2); intruder
         Tetsucabra 100; no subquest
  1077   m00905 caravan 9 (High), Heaven's Mount: hunt him (area 5); intruder Seregios 100; subquest wound his head
  1078   m01008 caravan 10 (High) "Egg-straction: The Reckoning", Dunes: deliver 2 Wyvern Eggs; a Tigrex (area 4)
         and him (area 7, round 1) as bosses, no target
  1079   m01026 caravan 10 (G) "Advanced: Hell Hunter Hoax", Dunes: hunt a Tigrex (area 7) and him (area 4, round 1),
         both +0xF 1; subquest deliver 1 Large Wyvern Tear
  10680  m10604 guild 6 (High) "Ear Ache", Volcanic Hollow: hunt him (area 4); intruders Iodrome 70, Deviljho 25,
         Savage Deviljho 5; subquest wound his head
  10681  m10610 guild 6 (High) "Advanced: Forest Gone Wild", Primal Forest: hunt a Tigrex (area 5) and him (area 8,
         round 1), both +0xF 2; subquest sever the Tigrex's tail
  10682  m10614 guild 6 (High) "Advanced: Wake-up Call", Primal Forest: capture him (area 5, +0xF 2); intruders
         Gendrome 55, Deviljho 40, Savage Deviljho 5; subquest wound his claws
  11152  m10922 guild G2 (G) "Brute Force", Dunes: hunt him (area 7); intruders Plum D.Hermitaur 40, Tigerstripe
         Zamtrios 40 (+0xF 1), Apex Diablos 20 (4U em 119, Apex state 20); subquest wound his head
  651's Tetsucabra intruder has +0xF 1 (frenzied, row by slot).
Placement (S, porting guide: where the monster's 4U rank falls among GU's quests of the species): caravan 6 High ->
village 6 High Rank (GU's lowest High Rank village Tigrex quest q626 is village 6); caravan 9 / 10 -> village 10 (Azure
Rathalos' caravan 9 -> village 10; tier 3 for High, 5 for G); guild 6 -> hub 7 (Azure's guild 6 -> hub 7; IDs 1068N:
no 107NN free); G2 -> the hub G4 board (questData star 14, GU's only G Tigrex hub quests are G4, C) under 11152.

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board family, star and kind, not urgent, no Hyper
               record; re-staged where GU has none on the stage (tpl_stage):
                 651    q901 (village 9 High Rank one-target hunt without subquest, as 4U's (every village 9 one with
                        intruder slots has one); the maintainer, 2026-12-18: village 6 reads as Low Rank, so 9; was
                        q624 on village 6), re-staged 14 -> 12
                 1077   q1003 (village 10 High one-target hunt on stage 12, fee 900 = m00905's), re-staged 12 -> 24
                 1078   q1054 (village 10 High delivery quest, type 3, objective type 5 {item, n}; fee 600, 4U 800),
                        re-staged 22 -> 5
                 1079   q1044 (village 10 G two-target hunt; fee 3500, 4U 2900), re-staged 24 -> 5
                 10680  q10705 (hub 7 one-target hunt with intruder slots, fee 1300 = m10604's)
                 10681  q10703 (hub 7 two-target hunt on stage 13, the second in round 1; fee 1400, 4U 2000)
                 10682  q10705 (fee 1300, 4U 1600), re-staged 12 -> 13; capture = GU objective type 2, quest type 2
                        (Azure's 10799)
                 11152  q11405 (G4 one-target Tigrex hunt with intruder slots; fee 2300, 4U 1700), re-staged 13 -> 5
  Money        the template's money words where its fee is not 4U's (fee_tpl: Stygian's rule)
  Boss records the role's record in a GU quest, GU Tigrex's size table / stamina bytes 9 / 10 (species_bytes) and 4U's
               size %:
                 651    him q914 slot 0 (GU's village 9 High Rank Tigrex record); Tetsucabra q914 slot 2 (its village
                        9 High Rank intruder record)
                 1077   him q1003 slot 0 (37 / 66 / 19), Seregios q1033 slot 2 (29 / 66 / 19)
                 1078   Tigrex and him q1032's two (GU's village 10 High two-boss hunt, 27 / 67 / 19)
                 1079   both q1044's (GU's village 10 G two-boss hunt, 40 / 98 / 83)
                 10680 / 10682  him q10705 slot 0 (43 / 64 / 57), Iodrome / Gendrome q10705 slot 2 (34 / 64 / 53),
                        Deviljho q10705 slot 4 (40 / 72 / 56), Savage Deviljho q10710 slot 4 (41 / 74 / 56)
                 10681  both q10708 slot 1 (GU's hub 7 Tigrex in a two-target hunt, 30 / 65 / 53)
                 11152  him q11405 slot 0 (GU's G4 Tigrex hunt, 84 / 97 / 87); Plum D.Hermitaur / Tigerstripe q11405
                        slots 2 / 3 (61 / 97 / 87, 62 / 97 / 87); Diablos q11403 slot 3 (GU's G4 Diablos intruder, 62 /
                        97 / 87)
  Names        Brute Tigrex = the stand-in Tigrex (allocations.toml standin_id 0x20), swapped to 0x120 at spawn; in
               1078 / 1079 / 10681 Grimclaw Tigrex 0x420 (standin_alt; in none of them), as a real Tigrex is there.
               Plum D.Hermitaur (4U em 108) and Tigerstripe Zamtrios (4U em 92) are ported: guests (their guest_in)
               named by their stand-ins Daimyo Hermitaur 0x13 / Zamtrios 0x43 (GU's own when they are absent). 4U em
               43 = Savage Deviljho (tour4u.NAME_4U). Every other partner is GU's own monster by English name.
  Heaven's Mount  his own area files (build_em032_01_arc.py); the Seregios intruder there loads the frenzy package's
               em077_15 arc for its 4U stage-5 area data (module/frenzy.c FRENZY_ARC_ONLY row, Azure's 10796 rule)
  Frenzy       4U spawn byte +0xF = the frenzy engine's state (module/frenzy.c s_quests: 1 at spawn, 2 later, C):
               his own (651 / 10681 / 10682 state 2, 1079 state 1: his arc's frenzy layer and PEL u aura,
               build_em032_01_arc.py; module/frenzy.c rows 0x120), GU's Tigrex next to him (1079 state 1, 10681 2)
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them.
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: GU's Tigrex codes by GU's texts (q608 / q11462 code 1
               the head, q11405 code 2 the claws, q914 / q10602 code 7 the tail); 4U's texts name part 3 the head
               (m00905 / m10604 / m10922), part 2 the claws (m10614), Tigrex's part 7 the tail (m10610). 4U 2 {item, n}
               -> GU type 5 {GU item, n} (Large Wyvern Tear by English name). Sub money (+0x3D, +0x49, +0x51): the
               template's where its subquest is of the same kind, else sub_money: hub 7 wound q10750; 1079: GU's
               village 10 G quests have no subquest at all (C), so the village 10 High delivery q1007's (DEVIATION,
               sub_money_tier, logged).
  Objective    1078: 4U {2, item 814 Wyvern Egg, 2} -> GU type 5 {Wyvern Egg 2107, 2} (q1054's form; GU's egg quests
               q319 / q729 / q828 / q933 the same item, C); its Tigrex and Brute are no target (4U +0xA0 4). Board
               icon: the egg's, not the Tigrexes' (GU's deliveries show the item: quest4u.deliver_icon).
  Supply box   village and hub: the 4U quest's as 4U gives it (2026-12-14, user rule "supply box as in 4U";
               quest4u.box_4u): its start box, its deliveries by 4U's trigger records (questData +0x58..+0x63); no
               start item moved, no Map added, no GU box. Before: village one Map at the start, hub a GU hub box
               (q10705 / q10703 / q11445).
  Rewards      his own materials (items_em032_01.py), the guests' (quest4u.port_items) and the other 4U items as its
               OTHER_4U_GU, else by English name; a 4U item GU lacks is left out, logged. Opt-in rem_4u (a 4U quest):
               its reward and subquest rows instead, for a 4U Low Rank quest moved to High Rank (Great Jaggi's, his
               4U High Rank quest's rows: the maintainer, 2026-12-18).
  Gate         village quests: their GU monsters met once (tools/quest_gates.py); Savage Deviljho never (Purple
               Gypceros' rule). Hub quests none.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw, +0x14 x / y / z) = its 4U spawn record's; rounds: GU's
               mRoundNo = the rank of 4U's (list, +0xC).
  setEmMain    b_mSSemNNN_VV with VV = 10 + 5 k + slot (Azure's 50.., Emerald's 75..), one content per name over this
               builder's quests, every other package's built quest arcs and GU's own quest arcs (asserted).
"""
import argparse, collections, glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/brute_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import items_em032_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'brute_tigrex'
# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster(NAME))
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x120; Tigrex 0x20, swapped at spawn
ALT_ID, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]
EM_4U, TIGREX = 12, 0x20
STAGE_GU = {15: 12, 5: ALLOC['stage_alias'][0], 3: 13, 17: 5}   # Volcanic Hollow, Heaven's Mount (alias 24), Primal
                                                                # Forest, Dunes -> GU stage
ICON = alloc.board_byte(ALLOC['ui_icon'])
ICON_GU = {0x20: 10602}             # GU quests whose first boss is that monster: its board icon (C, Azure's)
INTRUDER_FLAG = 0x8
URGENT = 0x1
NAME_4U = dict(tour4u.NAME_4U)      # 43 Savage Deviljho
GUEST = {108: 'plum_daimyo_hermitaur', 92: 'tigerstripe_zamtrios',   # 4U ems of another port, named by its standin_id
         119: 'apex_diablos'}                                        # (4U em 119 = Apex Diablos, allocations.toml)
GUEST_ITEMS = (('plum_daimyo_hermitaur', 'items_em019_01'),)   # Tigerstripe's items tool has no ITEMS_4U list: its
                                                                # materials resolve by English name (gu_item)
# 4U quests of other packages with him (allocations.toml guest_in, 2026-12-14; nothing is built here, the owners'
# builders write him under his stand-in Tigrex): a boss slot (GUEST_SWAP: 4U quest, owner) or an intruder slot
# (GUEST_INTRUDER). Checked by guest_checks (tools/quest4u.py guest_swap_check / guest_intruder_check).
GUEST_SWAP = [(10777, 'stygian_zinogre', 10608), (10782, 'black_gravios', 10606), (11451, 'black_gravios', 10927)]
GUEST_INTRUDER = [(11378, 'black_diablos', 10921)]
GATE_SKIP = {0x52b}                 # Savage Deviljho: never a gate condition
HUNT_ALL = bytes([3, 0, 0, 0, 0]) + bytes(5)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
LWT, WYVERN_EGG = 826, 814          # 4U Large Wyvern Tear (1079's subquest), Wyvern Egg (1078's objective)
SUBQ_DELIVER, OBJ_DELIVER = 5, 5    # GU subquest / objective type {item, n} (C: q1007 sub, q1054 objective)
FRENZY_C = os.path.join(ROOT, 'module', 'frenzy.c')
SET_BASE = 10                       # 30 met the Black Diablos / other ports' Deviljho names on the Primal Forest
# k = index in allocations.toml quests; num = 4U quest; tpl / tpl_stage / type / board as Azure's; star / tier = GU star /
# rank tier; roles = per boss in spawn order (GU quest, slot, GU em of that record); intruders = per 4U intruder em; sub
# = ('break', 4U em, 4U part, GU code) | ('deliver', 4U item) | None; objective 'hunt' / 'capture' / 'deliver'; fee_tpl =
# the template's money (its fee is not 4U's); frenzy = {4U em: state}; arc_only = GU IDs with a FRENZY_ARC_ONLY row;
# sub_money_tier = the sub money quest's rank tier when GU has none at the quest's. Opt-in keys none of his quests use
# (Great Jaggi's intruder quests, monsters/4u/great_jaggi/tools/build_em093_quest.py): intruder_only (the monster is only
# in the 4U intruder list), objective 'slay' + obj_small (4U small em), obj_item (a delivery objective's 4U item),
# obj_icon (the GU quest whose first board icon is the objective's), stats_4u (his record's rows = his 4U rows), set_vv,
# rem_4u (the 4U quest whose reward rows it takes)
QUESTS = [
    dict(k=0, num=611, tpl=901, tpl_stage=14, board=10, star=9, tier=3, roles=[(914, 0, 0x20)],
         intruders={21: (914, 2, 0x11)}, sub=None, fee_tpl=True, frenzy={12: 2, 21: 1}, gate=True),
    dict(k=1, num=905, tpl=1003, tpl_stage=12, star=10, tier=3, roles=[(1003, 0, 0x3f)],
         intruders={88: (1033, 2, 0x41)}, sub=('break', EM_4U, 3, 1), arc_only={0x4d}, gate=True),
    dict(k=2, num=1008, tpl=1054, tpl_stage=22, type=3, star=10, tier=3, roles=[(1032, 0, 0x1), (1032, 1, 0x2)],
         objective='deliver', sub=None, fee_tpl=True, gate=True),
    dict(k=3, num=1026, tpl=1044, tpl_stage=24, star=10, tier=5, roles=[(1044, 0, 0x202), (1044, 1, 0x201)],
         sub=('deliver', LWT), sub_money=1007, sub_money_tier=3, fee_tpl=True, frenzy={11: 1, 12: 1}, gate=True),
    dict(k=4, num=10604, tpl=10705, star=7, tier=3, roles=[(10705, 0, 0x3f)],
         intruders={14: (10705, 2, 0x2), 42: (10705, 4, 0x2b), 43: (10710, 4, 0x52b)},
         sub=('break', EM_4U, 3, 1), sub_money=10750, gate=False),
    dict(k=5, num=10610, tpl=10703, star=7, tier=3, roles=[(10708, 1, 0x20), (10708, 1, 0x20)],
         sub=('break', 11, 7, 7), sub_money=10750, fee_tpl=True, frenzy={11: 2, 12: 2},
         gate=False),
    dict(k=6, num=10614, tpl=10705, tpl_stage=12, star=7, tier=3, roles=[(10705, 0, 0x3f)], objective='capture',
         intruders={13: (10705, 2, 0x2), 42: (10705, 4, 0x2b), 43: (10710, 4, 0x52b)},
         sub=('break', EM_4U, 2, 2), sub_money=10750, fee_tpl=True, frenzy={12: 2}, gate=False),
    dict(k=7, num=10922, tpl=11405, tpl_stage=13, star=14, tier=5, roles=[(11405, 0, 0x20)],
         intruders={108: (11405, 2, 0x5), 92: (11405, 3, 0x46), 119: (11403, 3, 0x7)},
         frenzy={92: 1, 119: 20},
         sub=('break', EM_4U, 3, 1), fee_tpl=True, gate=False),
]
_SETS = {}


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid: Pink Rathian's rule"""
    here, every = collections.Counter(), collections.Counter()
    for qid in list(range(101, 1100)) + list(range(10001, 11500)):
        p = '/nativeNX/loc/arc/quest/q%07d.arc' % qid
        if p not in R.files: continue
        d = DS.quest_data(R, qid)
        for r in DS.boss_records(d):
            if r[0] == gid and r[1] == 0:
                every[(r[9], r[10])] += 1
                if (qid >= 10000) == hub and d[0x13] == tier: here[(r[9], r[10])] += 1
    assert every, hex(gid)
    c = here or every
    return max(c, key=lambda v: (c[v], every[v]))


def gu_of(em, qid, ems):
    """(the GU ID a boss record names, its GU ID at spawn) of a 4U em in quest qid"""
    if em == EM_4U:
        return (ALT_ID if qid in ALT_QUESTS else BOSS_ID), EM_ID
    if em in GUEST:
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['em_id']   # swapped in by the core while that package is installed
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    assert gid != (ALT_ID if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with his stand-in ID')
    return gid, gid


def owner_arc(owner, qid):
    return os.path.join(paths.monster(owner), 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q%07d.arc' % qid)


def guest_checks():
    """his places in other packages' quests (GUEST_SWAP, GUEST_INTRUDER): asserted, nothing written"""
    for qid, owner, num in GUEST_SWAP:
        # every owner's yaw is 4U's u16 angle at +0x20 (Black Gravios' builder since package 1.0.10, 2026-12-14)
        quest4u.guest_swap_check(NAME, owner_arc(owner, qid), qid, EM_4U, quest4u.spawn_4u_of(DS.quest_4u(num), EM_4U))
    for qid, owner, num in GUEST_INTRUDER:
        quest4u.guest_intruder_check(NAME, owner_arc(owner, qid), qid, DS.quest_4u(num), EM_4U)
    assert sorted(q for q, *_ in GUEST_SWAP + GUEST_INTRUDER) == sorted(ALLOC.get('guest_in', [])), (
        'allocations.toml guest_in', ALLOC.get('guest_in'))


def set_name(stage, gid, k, slot, vv=None):
    """b_mSSemNNN_VV, VV = SET_BASE + 5 k + slot; vv = a quest's own VV base instead (opt-in spec 'set_vv': Great
    Jaggi's intruder quests, whose k would pass 99)"""
    assert k < 10 and slot < 5, (k, slot)
    if vv is not None:
        assert vv + slot < 100, (vv, slot)
        return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, vv + slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, SET_BASE + 5 * k + slot)


def stat_rows_4u(R, q4, block):
    """(HP, attack, other) GU em_nando_tbl rows equal (else nearest) to the 4U quest's own rows of stat block `block`
    (Dah'ren Mohran's stat_rows, monsters/4u/dahren_mohran/tools/build_em092_quest.py: per column the GU row whose value
    equals the 4U row's, HP column 0, attack column 1, the other row by the 6 other columns), and a trace. Opt-in spec
    'stats_4u' (Great Jaggi's intruder quests: his own 4U rows, as his own class has no GU species to take them from)"""
    from items4u import EXE, EXE_BASE
    import arcpack
    res = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}
    gu = res['enemy\\resident\\em_nando_tbl']
    rows = [struct.unpack_from('<8f', gu, 16 + 32 * k) for k in range((len(gu) - 16) // 32)]
    exe = open(EXE, 'rb').read()
    r4 = lambda row: struct.unpack_from('<8f', exe, quest4u.NANDO_4U - EXE_BASE + 32 * row)
    out, trace = [], []
    for col, row in zip((0, 1, None), DS.stats_block(q4, block)[1:]):
        v = r4(row)
        cost = (lambda k: abs(rows[k][col] - v[col])) if col is not None else \
            (lambda k: sum(abs(rows[k][c] - v[c]) for c in range(2, 8)))
        best = min(range(len(rows)), key=lambda k: (cost(k), abs(k - row)))
        out.append(best)
        trace.append('4U row %d -> GU %d%s' % (row, best, '' if cost(best) < 1e-3 else ' (nearest, off %.3f)' % cost(best)))
    return tuple(out), trace


def other_sets(R):
    """{setEmMain path: {data, ...}} of every other package's built quest arcs and GU's own quest arcs"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps') + glob.glob(pat % 'shared')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    for f in R.files:
        if f.startswith('/nativeNX/loc/arc/quest/q') and f.endswith('.arc'):
            for name, (t, d) in arc_files(R.read(f)).items():
                if t == T_SET: out[name].add(d)
    return out


ESL_LINKS = set(range(12)) | {255}   # GU's emSetList link values (C, survey of every GU quest arc 2026-12-14)


def esl_4u(q4, zmap, m4):
    """the Desert Seltas' esl_4u, but a 4U record whose link / b byte lies outside GU's value sets is left out and logged
    (m01008: a Bnahabra with link 50 in area 5, a Rhenoplos group with link 20, b 3 records; their 4U meaning is not
    traced, G) instead of asserting"""
    tbl = struct.unpack_from('<I', q4, struct.unpack_from('<I', q4, 0x2C)[0])[0]
    names4 = msg4u('eng')['emName']
    blocks, out, i = {}, [], 0
    while tbl and struct.unpack_from('<I', q4, tbl + 4 * i)[0]:
        rec = struct.unpack_from('<I', q4, tbl + 4 * i)[0]
        while struct.unpack_from('<I', q4, rec)[0] != 0xFFFFFFFF:
            em, n = struct.unpack_from('<II', q4, rec)
            link, area, a, b = q4[rec + 8:rec + 12]
            pos = struct.unpack_from('<3f', q4, rec + 0x10)
            ang = struct.unpack_from('<H', q4, rec + 0x20)[0]
            if em not in zmap:
                out.append(names4[em])
            elif link not in ESL_LINKS or b > 2:
                print('%s: small monster %s (area %d) left out: link %d / b %d outside GU\'s values' % (
                    m4, names4[em], area, link, b))
            else:
                assert 1 <= area <= 14 and a in (1, 3, 5) and (n == 255 or n <= 16), (em, area, a, n)
                blocks.setdefault(area, []).append((zmap[em], 99 if n == 255 else n, link, a, b, pos, ang))
            rec += 0x28
        i += 1
    head, body = bytearray(b'esl\0' + struct.pack('<I', 2) + bytes(56)), bytearray()
    for area in sorted(blocks):
        struct.pack_into('<I', head, 8 + 4 * (area - 1), 64 + len(body))
        body += b'ESD\0' + struct.pack('<IH', 0x20151214, len(blocks[area]))
        for em, n, link, a, b, pos, ang in blocks[area]:
            body += struct.pack('<HBBBBBBBBBB3fIHHI', em, n, 0xcd, link, area, a, b, 0, 0, 0xcd, 0xcd, *pos, 0, ang, 0, 0)
    return bytes(head + body), sum(len(v) for v in blocks.values()), sorted(set(out))


def frenzy_rows():
    """{(quest, GU ID): (state, slot)} of module/frenzy.c s_quests (ARC_ONLY = 0xff)"""
    src = open(FRENZY_C, encoding='utf-8').read()
    out = {}
    for q, gid, st, slot in re.findall(r'\{ *(\d+), *(0x[0-9a-f]+), *(\w+), *(\d+) *\}', src):
        out[(int(q), int(gid, 16))] = (0xff if st == 'FRENZY_ARC_ONLY' else int(st), int(slot))
    return out


def boss_icon(R, em, qid, ems):
    if em == EM_4U: return ICON
    if em in GUEST: return alloc.board_byte(alloc.monster(GUEST[em])['ui_icon'])
    gid = gu_of(em, qid, ems)[1]
    d = DS.quest_data(R, ICON_GU[gid])
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', ICON_GU[gid])
    return d[0xD6]


def build(R, ems, gu_item, names, zmap, others, fz, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']), (qid, 'village: gate')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    angs = tour4u.boss_angles_4u(q4)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    # opt-in 'intruder_only' (Great Jaggi's 4U quests where he only intrudes): he is in the intruder list, not a boss,
    # and the quest may have no boss at all (a delivery / small-monster quest)
    only_intr = spec.get('intruder_only', False)
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 for b in bosses) and \
        (EM_4U in [b['em'] for b in bosses]) != only_intr and len({s[4] for s in sp}) == (1 if sp else 0), (m4, sp)
    intr = []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    states = []
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        e = o
        while struct.unpack_from('<I', q4, e)[0] != 0xffff:
            w, em = struct.unpack_from('<II', q4, e)
            if w: states.append(q4[e + 4 + 0xF])
            e += 0x2C
        for i, (w, em, area, pos, ang) in enumerate(tour4u.intruders_4u(q4)):
            if w: intr.append((w, em, area, pos, ang, 2 + i))
        assert len(states) == len(intr), m4
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    assert not only_intr or EM_4U in [e for _, e, *_ in intr], (m4, 'intruder_only: he is not in the intruder list')
    if intr:
        assert sum(w for w, *_ in intr) == 100 and len(intr) <= len(quest4u.INTRUDER_SLOTS) and \
            len(bosses) <= quest4u.INTRUDER_SLOTS[0], (m4, intr)
        for (w, em, area, pos, ang, block), slot, st in zip(intr, quest4u.INTRUDER_SLOTS, states):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=st, block=block, slot=slot,
                               role=spec['intruders'][em], weight=w))
    # frenzy: 4U's state per spawn, kept for every monster (rows in module/frenzy.c)
    kept = {}
    for b in bosses:
        if not b['frenzy']: continue
        assert spec.get('frenzy', {}).get(b['em']) == b['frenzy'], (m4, 'frenzy of', b['em'], b['frenzy'])
        kept[b['em']] = b
    assert set(kept) == set(spec.get('frenzy', {})), (m4, set(kept), spec.get('frenzy'))
    rows = []
    for em, b in kept.items():
        gid = gu_of(em, qid, ems)[1]
        slot = b['slot'] + 1 if 'weight' in b else 0
        assert fz.get((qid, gid)) == (b['frenzy'], slot), (m4, 'module/frenzy.c row missing', qid, hex(gid),
                                                            b['frenzy'], slot)
        rows.append('{%d, %#x, %d, %d}' % (qid, gid, b['frenzy'], slot))
    for gid in spec.get('arc_only', ()):
        assert fz.get((qid, gid)) == (0xff, 0), (m4, 'module/frenzy.c ARC_ONLY row missing', hex(gid))
        assert gid in [gu_of(b['em'], qid, ems)[0] for b in bosses], (m4, 'ARC_ONLY of a GU ID not in it', hex(gid))
        rows.append('{%d, %#x, ARC_ONLY}' % (qid, gid))
    want_rows = {gu_of(em, qid, ems)[1] for em in kept} | set(spec.get('arc_only', ()))
    assert {g for q, g in fz if q == qid} == want_rows, (m4, 'module/frenzy.c rows of this quest differ')
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (spec.get('board', 10), spec['star'], spec['tier'],
                                                        spec.get('type', 0)) and (tpl_id < 10000) == village, (
        tpl_id, 'board / star / rank tier / type / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not qd[0xB2], (tpl_id, 'a spawn type outside a type-5 quest')
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    fee4, fee_t = struct.unpack_from('<I', q4, 0xA4)[0], struct.unpack_from('<I', qd, 0x31)[0]
    assert (fee4 == fee_t) != bool(spec.get('fee_tpl')), (tpl_id, 'fee', fee4, fee_t)
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)
    # objectives
    kind = spec.get('objective', 'hunt')
    targets = sorted(b['em'] for b in bosses if 'weight' not in b) if kind not in ('deliver', 'slay') else []
    if kind == 'deliver':                  # docstring: Objective (1078); obj_item: opt-in other 4U item (Great Jaggi)
        item4 = spec.get('obj_item', WYVERN_EGG)
        assert q4[0xA0] == 4 and len(objs) == 1 and objs[0][:2] == (2, item4) and \
            (objs[0][2] == 2 if item4 == WYVERN_EGG else 1 <= objs[0][2] <= 99), (m4, q4[0xA0], objs)
        assert qd[0x1F] == OBJ_DELIVER and qd[0x1D] == 0 and not any(qd[0x24:0x29]), (tpl_id, 'not a delivery template')
        item = gu_item(item4)
        assert item is not None, (m4, '4U item %d has no GU item' % item4)
        qd[0x1F:0x29] = bytes(10)
        struct.pack_into('<BHH', qd, 0x1F, OBJ_DELIVER, item, objs[0][2])
    elif kind == 'slay':                   # opt-in (Great Jaggi's m00304 / m00815): 4U 0x101 {small em, n} -> GU type 1
        assert q4[0xA0] == 1 and len(objs) == 1 and objs[0][:2] == (0x101, spec['obj_small']) and \
            1 <= objs[0][2] <= 99, (m4, q4[0xA0], objs)
        assert qd[0x10] == 1 and qd[0x1F] == 1 and struct.unpack_from('<H', qd, 0x20)[0] >= 0x1000 and qd[0x1D] == 0 \
            and not any(qd[0x24:0x29]), (tpl_id, 'not a small-monster slay template')
        qd[0x1F:0x29] = bytes(10)
        struct.pack_into('<BHH', qd, 0x1F, 1, zmap[spec['obj_small']], objs[0][2])   # GU's form (q207 / q307 / q520)
    else:
        want = {'hunt': 1, 'capture': 0x81}[kind]
        assert q4[0xA0] in (2, 3), (m4, q4[0xA0])
        assert all(t == want for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
        assert sorted(e for _, e, n in objs for _ in range(n)) == targets, (m4, objs, targets)
        qd[0x1D] = len(objs) - 1
        qd[0x1F:0x29] = bytes(10)
        for i, (t, e, n) in enumerate(objs):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, 2 if t == 0x81 else 1, gu_of(e, qid, ems)[1], n)
        if kind == 'capture':
            qd[0x10] = 2                   # GU's capture quests are type 2 (docstring: Template)
    # subquest
    sub = spec['sub']
    if sub is None:                        # no 4U subquest: the template's none (asserted)
        assert sub4 == (0, 0, 0) and not any(qd[0x29:0x2E]), (m4, sub4, qd[0x29:0x2E].hex())
    elif sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    elif sub[0] == 'slay':                 # opt-in (Great Jaggi's m00208 / m10415): 4U 0x101 {small em, n} -> GU type 1
        assert sub4[:2] == (0x101, sub[1]) and 1 <= sub4[2] <= 99, (m4, 'not this slay subquest', sub4)
        struct.pack_into('<BHH', qd, 0x29, 1, zmap[sub[1]], sub4[2])   # {small GU ID, n}: GU's form (q212 / q10423, C)
    else:
        assert sub[0] == 'deliver' and sub4[:2] == (2, sub[1]) and 1 <= sub4[2] <= 99, (m4, 'not this delivery', sub4)
        item = gu_item(sub[1])
        assert item is not None, (m4, '4U item %d has no GU item' % sub[1])
        struct.pack_into('<BHH', qd, 0x29, SUBQ_DELIVER, item, sub4[2])
    sub_money = 'none'
    if sub is not None:
        money_kind = qd[0x29]
        tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
        if tsub == money_kind:
            assert 'sub_money' not in spec, (tpl_id, 'the template has this kind of subquest: its own sub money')
            sub_money = 'the template\'s'
        else:
            mq = DS.quest_data(R, spec['sub_money'])
            assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], spec.get('sub_money_tier', qd[0x13]), money_kind) and \
                (spec['sub_money'] < 10000) == village, ('sub money quest of another star / rank / kind',
                                                         spec['sub_money'])
            assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
            for o in (0x3D, 0x49, 0x51):
                qd[o:o + 4] = mq[o:o + 4]
            sub_money = 'GU q%d\'s%s' % (spec['sub_money'], ' (rank tier %d: DEVIATION, GU has none at tier %d)' % (
                mq[0x13], qd[0x13]) if mq[0x13] != qd[0x13] else '')
    # supply box as in 4U, village and hub (2026-12-14, docstring: Supply box)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], names)
    supp = DS.map_only_start(supp, names['Map'][0], m4)     # since 2026-12-14 a check only: the box stays 4U's
    box = 'the 4U box'

    # --- boss records
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, TIGREX if b['em'] == EM_4U else named if b['em'] in GUEST else spawn,
                                not village, spec['tier'])
        hp, atk, other, rows4 = role[4], role[5], role[6], ''
        if spec.get('stats_4u') and b['em'] == EM_4U:   # opt-in: his own 4U stat rows (stat_rows_4u)
            (hp, atk, other), tr = stat_rows_4u(R, q4, b['block'])
            rows4 = ' (4U rows: %s)' % ', '.join(tr)
        if hp_table is not None and b['em'] == EM_4U: hp = hp_table
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, atk, other, role[7], size,
                                      f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d%s) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, atk, other, rq, rs, rows4, size, f9, f10, b['round'],
            ' weight %d' % b['weight'] if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        chance, minute, start = tour4u.intrude_4u(q4)
        ws = [b['weight'] for b in bosses if 'weight' in b]
        qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
        flags |= INTRUDER_FLAG
    else:
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    tic = [boss_icon(R, b['em'], qid, ems) for b in bosses if 'weight' not in b]   # the bosses' icons in spawn order
    if kind == 'deliver' and 'obj_icon' not in spec:   # GU shows the delivered item, never a boss (1078's Tigrexes)
        tic = [quest4u.deliver_icon(R, struct.unpack_from('<H', qd, 0x20)[0])]
    if 'obj_icon' in spec:                 # opt-in (a quest without a boss): the icon of a GU quest whose first
        iq = DS.quest_data(R, spec['obj_icon'])   # objective is this one's (type, target), GU's form (q207 / q520 / q327)
        assert iq[0x1F:0x22] == qd[0x1F:0x22] and iq[0xD6] and not tic, (m4, 'obj_icon quest', spec['obj_icon'])
        tic = [iq[0xD6]]
    if kept:
        quest4u.board_icons(qd, tic, q4)
    else:                                  # no frenzy: no OUTBREAK icon (board_icons without it)
        has = intr and any(recs[s] != bytes(13) for s in quest4u.INTRUDER_SLOTS)
        qd[0xD6:0xDB] = bytes((tic + [quest4u.INTRUDER_ICON] * bool(has) + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, tpl_id)
    base_name = next(n for n in tnames[:5] if n != 'b_m00em000_00')   # a delivery template's boss sits in slot 2
    base_set = tpl['quest\\boss\\setEmMain\\' + base_name][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'], spec.get('set_vv'))
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    empty = 'quest\\boss\\setEmMain\\b_m00em000_00'
    res.append((empty, T_SET, tpl[empty][1]))
    esl_data, nzak, zak_out = esl_4u(q4, zmap, m4)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    q_rem = DS.quest_4u(spec['rem_4u']) if 'rem_4u' in spec else q4
    ptr = lambda o: struct.unpack_from('<I', q_rem, o)[0]
    rrows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rrows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q_rem, row, gu_item) for name, row in rrows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    rems['rem_000000'] = REM_EMPTY
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, 'rem_000000', 'rem_000000', sub_name]
    for r in sorted(set(rem)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in setrefs) + b''.join(ref(T_ESL, n) for n in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    gate_ems = [gu_of(b['em'], qid, ems)[0] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    hp4 = [DS.stats_block(q4, b['block'])[1] for b in bosses if 'weight' not in b]
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d stage %d, %d min, objective %s rule %d, money %s '
          '(4U fee %d%s), sub %s (money %s); box %s; bosses %s; icons %s; small monsters %d%s%s; frenzy rows %s%s; '
          'gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], stage, qd[0x16], qd[0x1F:0x29].hex(' '),
              qd[0x1D], list(struct.unpack_from('<9I', qd, 0x31)), fee4,
              ', the template\'s money' if spec.get('fee_tpl') else '', qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak, ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '', rows or 'none',
              '; 4U HP rows %s by slot, GU one row for both (deviation)' % hp4 if len(set(hp4)) > 1 else '',
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)'))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em032_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em032_01.ITEMS_4U)}
    ours.update(items_em032_01.OTHER_4U_GU)
    for pkg, mod in GUEST_ITEMS:          # 11152's guests' materials (they ship with the core)
        ours.update(quest4u.port_items(pkg, mod))

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em032_01.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    others = other_sets(R)
    fz = frenzy_rows()
    gates = {}
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c = build(R, ems, gu_item, names, zmap, others, fz, a.out, spec, a.hp_table)
            if c: gates[q] = c
    if a.only is None:
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))
        guest_checks()


if __name__ == '__main__':
    main()

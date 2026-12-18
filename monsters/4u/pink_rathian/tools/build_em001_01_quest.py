"""build_em001_01_quest.py : Pink Rathian's 4U quests for MHGU (one caravan quest for the village, four guild quests for
the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Red Khezu's (monsters/4u/red_khezu/tools/build_em003_01_quest.py: the Desert Seltas' readers,
monsters/4u/desert_seltas/tools/build_seltas_quest.py; two-target hunts, the money quest, guests, a village quest with the
4U box and the gate, tools/quest_gates.py section QGAT), the intruders as GU's own (tools/tour4u.py: 4U's weights,
chance and timing in questData +0xCC..), the Sunken Hollow / Heaven's Mount on their stage aliases (allocations.toml
stage_alias + quest_maps), the small-monster subquest as Purple Gypceros' (4U 0x101 -> GU type 1).

  build_em001_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/pink_rathian/romfs), per quest: the quest arc, loose questData / questLink and the 7 GMDs
(tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quests (C, every 4U quest of quest00 / 01.arc with em 3 among its spawns, intruders or objectives: the phase-1 study):
caravan -> village, guild -> hub (the project's rule, 2026-11-08), no Arena or event quests:
  843    m00812 caravan 8 (High Rank) "In the Pink", Dunes at night (4U 18): hunt a Pink Rathian (area 2); intruders
         Cephadrome 50, Daimyo Hermitaur 50, 30 % from minute 5, the first check 10 %; subquest wound her head
  10552  m10501 guild 5 "Rathian's Wrath", Sunken Hollow: hunt a Pink Rathian (area 9); intruders Deviljho 30, Purple
         Gypceros 70, 30 % from minute 10, the first check 30 %; subquest wound her wing
  10553  m10512 guild 5 "Trader in Trouble", Sunken Hollow: hunt a Red Khezu (area 8) and a Pink Rathian (area 9), both
         at the start; subquest sever her tail; no intruders
  11260  m10833 guild 8 = G1 "Pink Problems", Dunes (4U 17): hunt two Pink Rathians (the second in round 1, area 10);
         subquest slay 4 Apceros; no intruders
  11395  m10915 guild G2 "Advanced: Bolt of Pink", Heaven's Mount: hunt a Zinogre (area 6) and a Pink Rathian (area 8),
         both at the start; subquest sever the Zinogre's tail; no intruders
  10678  m10723 guild 7 "Advanced: Queen Slayer", Tower Summit (4U 7, maps/4u/tower_summit): 4U objective kind +0xA0 8
         (the 20 4U quests with it all have two spawn lists; its text "Hunt all large monsters", C): a Rathian (list
         0, area 1), then her (list 0, +0xC 1), then a Gold Rathian (list 1); no subquest, no intruders (2026-12-13)
  Not built here: m10609 (Heaven's Mount, with Azure Rathalos: his package's 10797, she its guest) and m10821
  (Tigerstripe Zamtrios' 11493: her intruder entry added by the core while installed, GUEST_ADD, checked only, its
  file stays as shipped). Left out: m21005 (Arena). She intrudes 4U quests of GU
  monsters (m00815, m00820, m10834, the tour m10908): GU's own quests cover those species.
Placement (porting guide: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species; GU's
Rathian quests by star, C): 4U Rathian's High Rank caravan quests are caravan 8 like m00812, and
GU's High Rank village Rathian hunts (q807, q801, q828, q836) village 8 -> 843 on village 8. 4U Rathian's lowest High
Rank guild quests (m10510 / m10517) are guild 5 like m10501 / m10512, and GU's lowest High Rank hub Rathian quests
(q10507 / q10508 / q10528 / q10534) hub 5 -> 10552 / 10553 on hub 5. 4U Rathian's lowest G quest is G1 like m10833,
and GU's lowest G Rathian quests (q11202 / q11203 / q11226 ..) hub 12 = G2 -> 11260 on hub G2 (Red Khezu's G1 -> G2
rule). m10915 is 4U G2, one level up -> hub G3 (GU's Rathian G3 quests q11306 / q11308 / q11357; S: the next level).
m10723 is 4U guild 7, the last High Rank level -> hub 7, GU's last High Rank level (S; GU's hub 7 holds its Rath
wave quests, e.g. q10741 / q10752), under the 106NN ID 10678 (allocations.toml pools: no 107NN ID is free).

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board family, star and kind, board 10, not urgent, no
               Hyper record (stars / rank bytes, entry level +0x1A, start area, flags, money, small-monster rows,
               questPlus, GMD unk word); re-staged where GU has none on the stage (tpl_stage):
                 843    q812 (village 8 one-target hunt with two intruder slots and a wound subquest; fee 600 =
                        m00812's; GU has no such village 8 hunt on the Dunes), re-staged 24 -> 5
                 10552  q10511 (hub 5 hunt on stage 13 with three intruder slots, wound subquest; fee 900 = m10501's,
                        Red Khezu's 10549 the same)
                 10553  q10541 (hub 5, board 10, type 5 "hunt all large monsters", its bosses all at the start; fee
                        1700, 4U 1300 above m10501's 900: the order kept), re-staged 15 -> 13, its boss spawn type +0xB2
                        4U's (quest4u.spawn_type of 4U's waves: both bosses at the start). Objective: DEVIATION, GU's
                        hunt-all for 4U's two hunts (the same two monsters, no intruders): the quest's Red Khezu is a
                        guest of another package (allocations.toml red_khezu guest_in), GU's Khezu when that is not
                        installed, and an objective naming one ID would never clear with the other (a hunt objective
                        compares the killed unit's ID, module/main.c stats_add_c); the hunt-all tally counts a
                        stand-in's swapped ID (module/main.c hunt_all_slot_c). The text is 4U's (its GMDs)
                 11260  q11229 (GU's G2 two-boss hunt on board 10, fee 1000; 4U 1700), re-staged 1 -> 5; its two
                        objectives become one of count 2 (4U's), the second boss in round 1 (4U's spawn +0xC 1)
                 11395  q11359 (G3 hunt of two different targets, both at the start, rule 1; fee 2300, 4U 2400),
                        re-staged 8 -> 24 (the Heaven's Mount alias)
                 10678  q10719 (hub 7, board 10, type 5 "hunt all large monsters", spawn type 5 = 4U's waves [2, 1]
                        (quest4u.spawn_type), no subquest; fee 3700, 4U 3100: the template's), re-staged 9 -> 18
                        (the Tower Summit alias). Objective: GU's hunt-all = 4U's text; 4U's record names only the
                        last wave's Gold Rathian (asserted), its kind 8 = the wave quests' (docstring: Quests)
  Money        the nine money words (+0x31 ..) of the template (all five keep 4U's pay order: 843 < 10552 < 10553 <
               11260 < 11395, C)
  Boss records the role's record in a GU quest (restore, HP / attack / other rows, byte 7), the species' size table /
               stamina bytes 9 / 10 (species_bytes; Pink Rathian takes Rathian's, a guest its stand-in's) and 4U's
               size %. 4U's rows (stat blocks): m00812 32 / 49 / 106, m10501 37 / 58 / 55, m10512 24 / 57 and 24 / 58,
               m10833 42 / 100 / 56 both, m10915 42 / 102 / 56 both: each 4U standard row of its kind (Red Khezu's
               rows4u), so each takes GU's standard record of that kind at its star:
                 843    Pink = q807's Rathian (GU's own village 8 Rathian hunt: 29 / 45 / 15, byte 7 1); intruders: GU
                        has no village 8 Cephadrome intruder; Cephadrome and Daimyo share one group row (Purple
                        Gypceros' notes: GU splits intruder rows by species group, village 8 23 / 45 / 15) = q812 slot
                        2 (Daimyo Hermitaur)
                 10552  Pink = q10508's Rathian (GU's own hub 5 Rathian hunt: 34 / 46 / 55, byte 7 2); Deviljho q10515
                        slot 4 (40 / 72 / 56 = m10501's block 2); Purple Gypceros (stand-in Gypceros) q10510 slot 2
                        (GU's hub 5 Gypceros intruder, 27 / 46 / 51)
                 10553  both q10516's second record (27 / 47 / 51, byte 7 0: GU's hub 5 two-boss record, Red Khezu's
                        10550)
                 11260  both q11229's first (59 / 89 / 85, byte 7 0: Red Khezu's 11256)
                 11395  both q11359's first (58 / 94 / 86, byte 7 0: GU's G3 two-target record)
                 10678  all three q10719's first (28 / 65 / 52, byte 7 0: GU's hub 7 hunt-all record); 4U's rows
                        43 / 91 / 59, 33 / 91 / 57, 40 / 103 / 59 differ by slot: GU one row for all (logged deviation)
  Names        Pink Rathian = the stand-in Rathian (allocations.toml standin_id 0x1), swapped to 0x101 at spawn
               (module/main.c); in 10678 (a real Rathian next to her) the alternative stand-in Dreadqueen Rathian
               0x401 (allocations.toml standin_alt, module/port.c port_standin; Azure Rathalos' 10798 rule), its
               Rathian and Gold Rathian GU's own. Red Khezu (4U em 37) and Purple Gypceros (4U em
               10), ported: guests (allocations.toml guest_in of red_khezu / purple_gypceros) named by their stand-ins
               Khezu 0x3 / Gypceros 0x9, swapped while their package is installed, else GU's Khezu / Gypceros come,
               whose area files the Sunken Hollow rebuilds (maps/4u/sunken_hollow [routes] em003_00 / em009_00): the
               project's rule 2026-11-29 (ported monsters as intruders, GU stand-in as the fallback). Every other
               partner is GU's own monster by English name (tour4u.gu_ems). Zinogre on Heaven's Mount loads the frenzy
               package's em057_15.arc for its 4U stage-5 area data (module/frenzy.c row FRENZY_ARC_ONLY, as Stygian
               Zinogre's partners; package.toml requires frenzy).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them; +0xCF..+0xD1 0 (Red Khezu's notes).
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: the Rath class's codes by GU's own texts (C):
               1 head (Gold Rathian q10751), 2 wings (Rathalos q917, Rathian q10646 "wing & tail" =
               27), 3 back (q11248), 7 tail (q405 "Sever Rathian's tail"); 4U's texts: m00812 part 2 "head", m10501
               part 3 "wing", m10512 part 7 "Sever ... tail". Zinogre's tail = code 7 (q10609 "Sever Zinogre's tail"),
               4U m10915 part 7 "Sever the Zinogre's tail". 4U 0x101 {em 118 Apceros, 4} -> GU type 1 {Apceros
               0x1002, 4} (GU's Apceros by English name, C; GU's type-1 subquests name the small monster's ID, e.g.
               q11231's 0x100c; no GU quest slays Apceros, S that the type takes it like any other small monster; its
               Apceros are in the quest's own 4U set, asserted). Sub money (+0x3D, +0x49, +0x51): the template's where
               its subquest is of the same kind (843, 10552), else (sub_money) GU's quest of the star with that kind:
               10553 q10508 (hub 5 "Sever Rathian's tail"), 11260 q11231 (G2 slay), 11395 q11357 (G3 sever tail).
  Supply box   village and hub: the 4U quest's as 4U gives it (2026-12-14, user rule "supply box as in 4U";
               quest4u.box_4u): 4U's start box, the deliveries from 4U's trigger records, questData +0x58..+0x63
               always written. Until 2026-12-14: village one Map at the start, hub a GU hub box (supp_tpl).
  Rewards      her own materials (items_em001_01.py, appended IDs), 10553's partner Red Khezu's (quest4u.port_items:
               his items ship with the core, installed or not) and the other 4U items as its OTHER_4U_GU, else by
               English name; a 4U item GU lacks is left out, logged. Reward slots 3 / 4 = GU's empty row rem_000000.
  Gate         843 (village): its GU monsters met once (tools/quest_gates.py). Hub quests none (the project's rule,
               2026-11-10).
  Frenzy       m10915's Pink Rathian has spawn byte +0xF 1 (frenzied, C): kept (phase 3, 2026-12-01). Her arc carries
               4U em003's frenzy layer (build_em001_01_arc.py frenzy_model, her PEL u with the aura) and
               module/frenzy.c her rows (0x101: the quest state, start, aura, look; asserted here: FRENZY); the board
               shows 4U's OUTBREAK icon (quest4u.board_icons).
  Night Dunes  m00812 (4U 18) -> GU's Dunes (5): GU has no night Dunes, a DEVIATION with the stage (Black Diablos'
               11378, Desert Seltas' m10924).
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw in degrees, +0x14 x / y / z) = its 4U spawn record's (Red
               Khezu's rule). m00812's and m10833's first Pink spawn at (0, 0, 0) in area 2 with yaw 0, as 4U's records
               hold (C); GU's own sets hold such records too (46 of 2578, e.g. q516's Rathalos in area 10 of stage 8),
               where both games put such a spawn is not traced (S). Rounds: GU's mRoundNo = the rank of 4U's (list,
               +0xC): m10833's second Pink round 1.
  setEmMain    b_mSSemNNN_VV with VV = 60 + 8 k + slot (k = 5, 10678: 52 + slot, as 60 + 8 k would pass two
               digits), one content per name over this builder's quests AND every other package's built quest arcs
               (other_sets: asserted).
"""
import argparse, collections, glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/pink_rathian
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import items_em001_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402  the Desert Seltas' readers (4U quests, GU records, small monsters)
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'pink_rathian'
# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster(NAME))
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x101; Rathian 0x1, swapped at spawn
ALT_ID, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]   # Dreadqueen 0x401 in 10678 (docstring: Names)
EM_4U, RATHIAN = 3, 0x1
# 4U Dunes (day, night) -> GU's Dunes; Sunken Hollow -> its alias (13); Heaven's Mount -> its alias (24, quest_maps);
# Tower Summit -> its alias (18, quest_maps)
STAGE_GU = {17: 5, 18: 5, 2: ALLOC['stage_alias'][0], 5: 24, 7: 18}
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: her cell (module/icons.c; 4U +0xE8 = 2)
ICON_GU = {0x39: 11308, 0x1: 10508, 0x201: 10751}   # GU quests whose first boss is that monster: its board icon (C;
                                    # Rathian 1, Gold Rathian 2: GU's most common icons of the two)
INTRUDER_ICON = 106                 # GU's board icon of intruders (C: q10511 [main, 106])
INTRUDER_SLOTS = tour4u.INTRUDER_SLOTS
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
NAME_4U = {}                        # 4U ems whose emName is not the GU name
GUEST = {37: 'red_khezu', 10: 'purple_gypceros'}   # 4U ems of another port, named by its standin_id (guest_in)
APCEROS = (118, 0x1002, 11231)      # 4U em, GU ID, a GU G2 quest with a type-1 slay subquest (docstring: Subquest)
HUNT_ALL = bytes([3, 0, 0, 0, 0]) + bytes(5)       # GU's "hunt all large monsters" objective (q10541, C)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
REWARD_SUBST = {}                   # 4U reward items GU names otherwise
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template (tpl_stage: its stage when re-staged; type:
# its quest type +0x10, default 0); star / tier = GU star / rank tier (+0x12 / +0x13); roles = per boss in spawn order
# (GU quest, slot, the GU em that record holds); intruders = the same per 4U intruder em; sub = ('break', 4U em, 4U
# part, GU code) | ('slay', 4U small em); objective = 'hunt' (4U's, by spawn ID) | 'all' (docstring: 10553);
# sub_money = the GU quest whose sub money it takes where the template's subquest is of another kind; empty_tpl = the GU
# quest whose empty boss slot b_m00em000_00 is taken where the template has none (q10719; until 2026-12-14 its
# supp_tpl, the GU hub box, gone: the 4U box, quest4u.box_4u); gate = the village rule (QGAT); frenzy = {4U em:
# state} kept (a row in module/frenzy.c s_quests, asserted); frenzy_dropped = 4U ems whose frenzy is left
QUESTS = [
    dict(k=0, num=812, tpl=812, tpl_stage=24, star=8, tier=3, roles=[(807, 0, 0x1)],
         intruders={105: (812, 2, 0x13), 107: (812, 2, 0x13)},
         sub=('break', 3, 2, 1), gate=True),
    dict(k=1, num=10501, tpl=10511, star=5, tier=3, roles=[(10508, 0, 0x1)],
         intruders={42: (10515, 4, 0x2b), 10: (10510, 2, 0x9)},
         sub=('break', 3, 3, 2), gate=False),
    dict(k=2, num=10512, tpl=10541, tpl_stage=15, type=5, star=5, tier=3, roles=[(10516, 1, 0x3d), (10516, 1, 0x3d)],
         objective='all', sub=('break', 3, 7, 7), sub_money=10508, gate=False),
    dict(k=3, num=10833, tpl=11229, tpl_stage=1, star=12, tier=5, roles=[(11229, 0, 0x3e), (11229, 0, 0x3e)],
         sub=('slay', 118), sub_money=11231, gate=False),
    dict(k=4, num=10915, tpl=11359, tpl_stage=8, star=13, tier=5, roles=[(11359, 0, 0x24), (11359, 0, 0x24)],
         sub=('break', 48, 7, 7), sub_money=11357, gate=False, frenzy={3: 1}),
    # lists = 4U spawn lists (waves); sub None = no subquest (4U's none, the template's none)
    dict(k=5, num=10723, tpl=10719, tpl_stage=9, type=5, star=7, tier=3, roles=[(10719, 0, 0x12)] * 3,
         objective='all', lists=2, sub=None, empty_tpl=10764, gate=False),
]
# 4U quests of other packages with her (allocations.toml guest_in; nothing is built here, the owners' files stay as
# shipped): 10797 = Azure Rathalos' m10609 (his builder names her by her stand-in Rathian 0x1); 11493 = Tigerstripe
# Zamtrios' m10821, whose builder left her intruder entry out (the core adds it while she is installed: allocations.toml
# guest_add, module/quest.c port_guest_add; rows from GU's G3 Rathian intruder q11308 slot 2, as Tigerstripe's m10830
# Rathian). Checked by guest_checks (tools/quest4u.py guest_add_check).
GUEST_ADD = [(11493, 'tigerstripe_zamtrios', 10821, (11308, 2))]
GUEST_OTHER = [10797, 845]           # checked by their owners' builders (Azure Rathalos' build_em002_01_quest.py gu_of;
                                     # 845 = Great Jaggi's m00815, his build_em093_quest.py through Brute's gu_of)
_SETS = {}           # setEmMain name -> data over every quest built: one content per name, as GU's


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid (size table, stamina): the most common over GU's quests of
    the same board family (hub / village) and rank tier (+0x13), a tie broken by the count over all its records, and
    all its records where GU has none there (Black Diablos' rule)"""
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
    if em in GUEST:                        # another port's monster: its stand-in (the core swaps it while installed)
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['standin_id']
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    assert gid != (ALT_ID if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with her stand-in ID')
    return gid, gid                        # (the core would swap such a boss to her too)


def set_name(stage, gid, k, slot):
    """setEmMain names: b_mSSemNNN_VV with VV = 60 + 8 k + slot, k 5: 52 + slot (docstring: setEmMain)"""
    assert k < 6 and slot < (3 if k == 5 else 5), (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 52 + slot if k == 5 else 60 + 8 * k + slot)


def other_sets():
    """{setEmMain path: {data, ...}} of every other package's built quest arcs (monsters/*/*/romfs, maps/*/*/romfs,
    shared/*/*/romfs)"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps') + glob.glob(pat % 'shared')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    return out


def guest_checks(R):
    """her places in other packages' quests (GUEST_ADD): asserted, nothing written"""
    for qid, owner, num, ref_ in GUEST_ADD:
        arc = os.path.join(paths.monster(owner), 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q%07d.arc' % qid)
        quest4u.guest_add_check(R, NAME, arc, qid, DS.quest_4u(num), EM_4U, ref_)
    assert sorted([q for q, *_ in GUEST_ADD] + GUEST_OTHER) == sorted(ALLOC.get('guest_in', [])), (
        'allocations.toml guest_in', ALLOC.get('guest_in'))


def boss_icon(R, em, qid, ems):
    """the board icon of a target: hers, a guest port's own cell, or GU's icon of the species (ICON_GU)"""
    if em == EM_4U: return ICON
    if em in GUEST: return alloc.board_byte(alloc.monster(GUEST[em])['ui_icon'])
    gid = gu_of(em, qid, ems)[1]
    d = DS.quest_data(R, ICON_GU[gid])
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', ICON_GU[gid])
    return d[0xD6]


def frenzy_rows():
    """{(quest, GU ID): (state, slot)} of module/frenzy.c s_quests (ARC_ONLY = 0xff; Azure Rathalos' reader)"""
    src = open(os.path.join(ROOT, 'module', 'frenzy.c'), encoding='utf-8').read()
    out = {}
    for q, gid, st, slot in re.findall(r'\{ *(\d+), *(0x[0-9a-f]+), *(\w+), *(\d+) *\}', src):
        out[(int(q), int(gid, 16))] = (0xff if st == 'FRENZY_ARC_ONLY' else int(st), int(slot))
    return out


def frenzy_4u(q4, bosses):
    """names of the 4U spawns and intruders (weight > 0) whose spawn byte +0xF is set (frenzy)"""
    names4 = msg4u('eng')['emName']
    out = ['%s %d' % (names4[b['em']], b['frenzy']) for b in bosses if b['frenzy']]
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    while o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        w, em = struct.unpack_from('<II', q4, o)
        if w and q4[o + 4 + 0xF]:
            out.append('%s %d (intruder)' % (names4[em], q4[o + 4 + 0xF]))
        o += 0x2C
    return out


def build(R, ems, gu_item, names, zmap, others, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']), (qid, 'the village quest has the gate')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    angs = tour4u.boss_angles_4u(q4)       # the yaw at +0x20 (spawns_4u's fourth float is 0)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 for b in bosses) and \
        EM_4U in [b['em'] for b in bosses] and len({s[4] for s in sp}) == spec.get('lists', 1), (m4, sp)   # lists (C)
    kept = {b['em']: b['frenzy'] for b in bosses if b['frenzy'] and b['em'] in spec.get('frenzy', {})}
    assert kept == spec.get('frenzy', {}), (m4, 'frenzy', kept, spec.get('frenzy'))
    fz = frenzy_rows()
    for em, st in kept.items():
        assert em == EM_4U and fz.get((qid, ALLOC['em_id'])) == (st, 0), (m4, 'module/frenzy.c row', em, st)
    frenzy = frenzy_4u(q4, [b for b in bosses if b['em'] not in kept])     # the dropped ones (logged)
    assert all(b['em'] in spec.get('frenzy_dropped', ()) or b['em'] in kept for b in bosses if b['frenzy']), (
        m4, frenzy)
    # intruders (tools/tour4u.py readers): weights, 4U's chance / minute / first check; entry i of 4U's list has stat
    # block 2 + i (Red Khezu's builder)
    intr = []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        for i, (w, em, area, pos, ang) in enumerate(tour4u.intruders_4u(q4)):
            if w: intr.append((w, em, area, pos, ang, 2 + i))
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    if intr:
        assert sum(w for w, *_ in intr) == 100 and len(intr) <= len(INTRUDER_SLOTS) and \
            len(bosses) <= INTRUDER_SLOTS[0], (m4, intr)
        for (w, em, area, pos, ang, block), slot in zip(intr, INTRUDER_SLOTS):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=0, block=block, slot=slot,
                               role=spec['intruders'][em], weight=w, weight4=w))
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], spec.get('type', 0)) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / type / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    spawn_t = qd[0xB2]                     # the boss spawn type, read in type-5 quests only (quest4u.spawn_type)
    qd[0xB2] = 0
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    if qd[0x10] == 5:                      # 4U's waves (bosses per 4U spawn list) -> GU's spawn type (Desert Seltas')
        waves = [sum(1 for s in sp if s[4] == li) for li in sorted({s[4] for s in sp})]
        qd[0xB2] = quest4u.spawn_type(waves)
        spawn_t = 'type 5 spawn type %d (template %d) for 4U waves %s' % (qd[0xB2], spawn_t, waves)
    else:
        assert not spawn_t, (tpl_id, 'a spawn type outside a type-5 quest')
        spawn_t = 'no spawn type'
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    if village or intr:                    # the one-target hunts: the template's fee is 4U's (docstring: Template)
        assert struct.unpack_from('<I', qd, 0x31)[0] == struct.unpack_from('<I', q4, 0xA4)[0], (tpl_id, 'fee')
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (the Desert Seltas' rule)
    # objectives: 4U +0xA0 = 3 on each, hunts (type 1) of its targets by their spawn IDs and counts
    targets = sorted(b['em'] for b in bosses if 'weight' not in b)
    if q4[0xA0] == 8:                      # a 4U wave quest (docstring: 10678): its record names the last list's bosses
        last = max(s[4] for s in sp)
        targets = sorted(s[0] for s in sp if s[4] == last)
        assert spec.get('objective') == 'all' and spec.get('lists', 1) > 1, (m4, 'a 4U wave quest: hunt-all')
    else:
        assert q4[0xA0] == 3, (m4, q4[0xA0])
    assert all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
    assert sorted(e for _, e, n in objs for _ in range(n)) == targets, (m4, objs, targets)
    if spec.get('objective', 'hunt') == 'all':             # GU's hunt-all (docstring: 10553)
        assert bytes(qd[0x1F:0x29]) == HUNT_ALL and qd[0x1D] == 0 and not intr, (tpl_id, 'not a hunt-all template')
    else:
        qd[0x1D] = len(objs) - 1
        qd[0x1F:0x29] = bytes(10)
        for i, (t, e, n) in enumerate(objs):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, 1, gu_of(e, qid, ems)[1], n)
    # subquest
    sub = spec['sub']
    if sub is None:                        # no 4U subquest: the template's none (asserted)
        assert sub4 == (0, 0, 0) and not any(qd[0x29:0x2E]), (m4, sub4, qd[0x29:0x2E].hex())
    elif sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    else:                                  # slay n small monsters of one kind: GU type 1
        assert sub[0] == 'slay' and sub4[:2] == (0x101, sub[1]) and 1 <= sub4[2] <= 99, (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, 1, zmap[sub[1]], sub4[2])
    tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
    if tsub == qd[0x29]:
        assert 'sub_money' not in spec, (tpl_id, 'the template has this kind of subquest: its own sub money')
        sub_money = 'the template\'s'
    else:                                  # the sub money of a GU quest of this star with this kind of subquest
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], qd[0x13], qd[0x29]) and \
            (spec['sub_money'] < 10000) == village, ('sub money quest of another star / rank / kind', spec['sub_money'])
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
    # the 4U box as 4U gives it, village and hub (2026-12-14, user rule "supply box as in 4U"): its start box, its
    # delivery groups from 4U's trigger records, questData +0x58..+0x63 always written (quest4u.box_4u)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], names)
    supp = DS.map_only_start(supp, names['Map'][0], m4)     # a no-op since 2026-12-14 (logs the start box)
    box = 'the 4U box'

    # --- boss records: the role's record (restore, rows, byte 7), the species' bytes 9 / 10, 4U's size %
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, RATHIAN if b['em'] == EM_4U else spawn, not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size,
                                      f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d' % b['weight'] if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        chance, minute, start = tour4u.intrude_4u(q4)
        ws = [b['weight'] for b in bosses if 'weight' in b]
        assert sum(ws) == 100, ws
        qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
        flags |= INTRUDER_FLAG
    else:
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    icons = []
    for b in bosses:                       # the bosses' icons in spawn order, one intruder icon (4U +0xE8 likewise)
        if 'weight' in b:
            if INTRUDER_ICON not in icons: icons.append(INTRUDER_ICON)
        else:
            icons.append(boss_icon(R, b['em'], qid, ems))
    qd[0xD6:0xDB] = bytes((icons + [0] * 5)[:5])
    if kept:                               # a kept frenzy: 4U's OUTBREAK icon after the boss icons (as Azure Rathalos')
        quest4u.board_icons(qd, [i for i in icons if i != INTRUDER_ICON], q4)
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp,
    # questPlus
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain, 4U's area, position, yaw, the round
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another package\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    empty = 'quest\\boss\\setEmMain\\b_m00em000_00'   # GU's empty boss slot; a template with 5 bosses (q10719) has
    src = tpl if empty in tpl else arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % spec['empty_tpl']))  # none
    res.append((empty, T_SET, src[empty][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    if sub and sub[0] == 'slay':           # the subquest's small monsters must be in the quest's own set
        assert struct.pack('<H', zmap[sub[1]]) in esl_data, (m4, 'no subquest small monster in the 4U set')
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rows.items()}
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

    # --- text (4U, 5 languages; Chinese from lang/zh_*.toml) + arc layout + files (tools/quest4u.py)
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    # --- the gate (village only): its GU monsters' first meetings (tools/quest_gates.py)
    gate_ems = [gu_of(b['em'], qid, ems)[1] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates(gate_ems) if spec['gate'] else []
    hp4 = [DS.stats_block(q4, b['block'])[1] for b in bosses if 'weight' not in b]   # 4U HP rows of the targets
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d (%s) stage %d, %d min, objective %s rule %d, money %s, '
          'sub %s (money %s); box %s; bosses %s; icons %s; small monsters %d%s%s%s%s; gate %s; "%s"' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], spawn_t, stage, qd[0x16], qd[0x1F:0x29].hex(' '), qd[0x1D],
              list(struct.unpack_from('<9I', qd, 0x31)), qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak, ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '',
              '; 4U frenzy of %s DROPPED (deviation)' % ', '.join(frenzy) if frenzy else '',
              '; 4U HP rows %s by slot, GU one row for both (deviation)' % hp4 if len(set(hp4)) > 1 else '',
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)', t4['eng'][0]))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='her vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em001_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em001_01.ITEMS_4U)}
    ours.update(items_em001_01.OTHER_4U_GU)
    ours.update(quest4u.port_items('red_khezu', 'items_em003_01'))   # 10553's partner
    ours.update(REWARD_SUBST)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em001_01.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    em4, gid, gq = APCEROS                 # 4U Apceros = GU's by English name; a type-1 slay subquest (docstring)
    assert zmap.get(em4) == gid and DS.quest_data(R, gq)[0x29] == 1, APCEROS
    others = other_sets()
    gates = {}
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c = build(R, ems, gu_item, names, zmap, others, a.out, spec, a.hp_table)
            if c: gates[q] = c
    if a.only is None:                     # QGAT records only for gated (village) quests
        guest_checks(R)
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()

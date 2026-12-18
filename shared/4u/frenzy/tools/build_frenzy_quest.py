"""build_frenzy_quest.py : 4U's frenzy quests of GU-native monsters for MHGU, in the frenzy package (shared/4u/frenzy,
allocations.toml [[shared]], its package.toml [[quest]]: GU ID, 4U quest, map). Appended to GU's quest list by the core
after the monsters' quests (module/quest.c, port_tours rows with tour 0), anchored on their boards (tools/board_order.py).

  build_frenzy_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = shared/4u/frenzy/romfs), per quest: the quest arc, loose questData / questLink and the 7 GMDs
(tools/quest4u.py assemble / write). Built as the Desert Seltas builder (monsters/4u/desert_seltas/tools/
build_seltas_quest.py), with the intruders of tools/tour4u.py. Every boss is a GU monster under its own ID; its frenzy
state (4U spawn byte +0xF) has no field in GU's boss record: module/frenzy.c s_quests holds it (the rows this tool
prints, `frenzy row`). Marks: C = read in data / code, S = strong, G = guess.

Placement (the maintainer's rule, notes/frenzy-apex.md "Frenzy quests"; placement v2 since 2026-12-18, the 4U quest
batch's: shared/4u/quests/notes/placement.md): 4U's star number kept where GU has the map, every boss and a record of
one at that star, else the nearest star where it has; Low / High Rank stay Low / High but on a map GU opens in High Rank
only, G stays G. 4U's caravan quests (numbers below 10000) go to GU's village as single-player quests (the ports' rule,
allocations.toml pools.quests; the maintainer, 2026-11-29), placed among GU's VILLAGE quests of the species; its guild
quests to the hub. GU's loader filter 0x3b8090 passes loose village questData at ★1..10 (C, notes/porting-guide.md).
Village ★6 holds rank classes 0 (Low, 601..621) and 3 (High, 622..641), ★10 classes 3 and 5: a village quest names its
class (QUESTS rank), and every search on the village (template, base, intruder rows, supply box, sub money) keeps to it
(GU.rank).
  star      the GU board (questData +0x12, from the template): placement v2 (above); the CSV's before 2026-12-18.
  tpl       GU template: its stars, rank class, money, flags, start area, questPlus and board (an explicit one, or
            pick_template: a regular quest of that board (village: that rank class, one on every village board
            +0x11 = 10 first) of that star with that objective type, on the quest's stage first, then the lowest ID;
            re-staged when its stage differs). Village quests go on every village board (+0x11 = 10): GU's village
            ★6 High Rank hunts are each on one village's board (5..8; 10 only on its Arena wave quests 636..638).
Rows (HP / attack / other) per boss (rows()):
  base      GU's own record of the species at that star, on the quest's board (village records: GU's single-player
            values) and rank class (base_record; key quests included): a main boss (slot 0 / 1,
            every slot of a type-5 quest; no aura) of a GU quest of the same kind (single, or two or more main bosses =
            multi: "multi-boss vs multi-boss"), else of the other kind, else an intruder record; the highest HP of
            that tier. Its restore count, difficulty byte, size
            table and stamina go with it. A species with no GU record at that star (Tetsucabra at village ★6 High
            Rank) takes the record bytes of its nearest star and its rows from its partner (below).
  ref       (4U quest): the 4U ratio, this quest's HP / attack row over the species' plain 4U quest's (the CSV's
            reference), applied to the base's HP / attack: the nearest em_nando row, never below the base (the
            maintainer: never below GU's own quest of that species at that rank). Other (defense / status) = base's.
  partner   (boss index): rows by the 4U ratio of this boss to that boss in the same quest, on that boss's GU rows
            (floored at its own base when it has one).
  rows_from (QUESTS, boss index: GU quest): the base's rows (HP / attack / other) from that quest's first boss, of
            another species, when GU has no record of the species of the quest's kind at that star (single vs single,
            multi vs multi; asserted), or none at all; the record bytes stay the species' own (its nearest record).
  as        (boss index): that boss's rows (2628).
  wave      (boss index): that boss's rows with this boss's 4U HP / attack ratio to it (the nearest em_nando row, no
            floor) and its other row: a 4U quest that gives every wave boss one row set (11037: HP / other rows equal,
            attack rows by wave) keeps it in GU, the species' own GU records left out (the maintainer, 2026-11-29).
  none      the base's rows (1.0).
  Size % = 4U's (0 -> 100). A 4U spawn count above 1 (Seltas Queen's Seltas: 99 / 5) = GU's restore count (its
  base's, 5 as GU's Queen quests 10605 / 10727 / 11305 when the base has none).
Bosses and waves: 4U's spawn lists (+0x28, every list until a 0 pointer, C: the DLC files hold more data after it).
  Two bosses: rounds by (list, +0xC) (setEmMain +8, Desert Seltas'); more than two: GU's boss spawn type (+0xB2,
  quest4u.spawn_type) with quest type 5 and every round 0 (issue #53).
Intruders: as tools/tour4u.py (tools/quest4u.py intruders_4u): 4U's entries of weight > 0 in boss slots 2..4 with their
  weights, 4U's chance and timing (+0xCC..+0xD4), +0x16F bit 3; their rows = GU's intruder record of the species at
  that star, else GU's most common intruder rows at that star (intruder_rows); size % from 4U's stat block 2 + i.
Objectives: hunt (1), slay (0x101 -> GU 1, as every GU quest of an elder dragon and the ports' builders: C),
  capture (0x81 -> GU 2), deliver (2 -> GU 5 {GU item, count}; its board icon is the item's, as on GU's deliveries:
  quest4u.deliver_icon), 4U's hunt all (+0xA0 8): hunt
  targets on every boss but a companion, up to two (rule +0x1D = 1 for two), more: GU's "hunt all" type 3 of the
  template (2628). 62201's wound objective (0x204, the maintainer: kept) -> GU type 8 {ID, break code} as a main
  objective, which no GU quest has (C): G whether GU's clear check reads it.
Subquests: 0x204 wound / break {em, 4U part} -> GU type 8 {ID, break code} (PART_CODE: GU's subquest texts of the
  species, C where the texts match, S from GU's combined codes); 2 deliver -> GU 5; 1 hunt / 0x101 slay -> GU 1; 0x2004 topple while
  mounted -> GU 9 (GU's state word for type 9 is 4U's 0x2004, C; 4U's count 0 = once in both, 0x3a8b34 / 4U's
  condition code); 0x4004 suppress the frenzy N times -> our type 14 {ID, 4U's count} (quest4u.SUBQ_FRENZY, counted by
  module/frenzy.c). Texts: 4U's. Sub money: the template's when it has a subquest of that GU type (ours: a wound's, 8),
  else a GU quest's of that board, star (and rank class) with one, else 0 (no subquest: 0, as GU's quests without one).
Rewards: 4U's rows A / B (and the subquest row when it differs from A) through quest4u.rem_4u, items by English name
  (a 4U item GU lacks is left out, its chance to the row's most likely item); slots 3 / 4 the template's. No 4U quest
  reward row holds a frenzy crystal (C). rem_from (QUESTS, boss index: GU quest), for a 4U Low Rank quest moved to
  High Rank, whose 4U rows hold Low Rank materials: rows A / B = the row A of that boss's GU quest (GU's one High Rank
  row per species), as GU's two-boss quests (10704: A the first boss's, B the second's), and a one-boss quest that
  GU quest's rows A and B, as GU's own (914); slots 3 / 4 none, as GU's quests of those rows (710 / 804); rem_sub (GU
  quest): its subquest row (the maintainer, 2026-12-04).
Supply box: the template's when it is on the quest's stage, else a GU quest's of that board, star (village: rank class)
  and stage (+0x58 delivery groups with it), else the template's (logged). Village boxes come from village quests: 0
  (Sanctuary) or 1 Map at the start, the hub's 4 (asserted; porting guide).
Small monsters: 4U's first set by species name (tour4u's rule), the ones GU lacks left out (logged).
Texts: 4U's 5 languages (quest4u.quest_gmds; Chinese from lang/zh_*.toml [quests], else English).
Names: setEmMain b_m<stage>em<GU em>_<slot><kk> (kk = the quest's index in the package; 3 digits, which no GU file and
  no other package uses: asserted), emSetList z_m<stage>d_<GU ID>, rewards rem_m<4U number><a / b / s>.
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                         # shared/4u/frenzy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, gear4u, quest4u, tour4u   # noqa: E402
from items4u import EXE, EXE_BASE, msg4u, text_4u   # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U,  # noqa: E402
                     STATS_4U, NANDO_4U)
from romfs import RomFS             # noqa: E402
from build_em057_01_quest import quest_4u, zako_4u, esl_gu, objectives_4u   # noqa: E402 (via tour4u's path)

NAME = 'frenzy'
STAGE_GU = {1: 11, 2: 13, 3: 13, 4: 14, 5: 24, 6: 26, 7: 18, 8: 18, 9: 19, 10: 25, 11: 9, 12: 10, 15: 12, 16: 16, 17: 5,
            18: 5, 19: 26, 20: 20}
# 4U stages: Ancestral Steppe, Sunken Hollow (GU 13 = the sunken_hollow alias of the Primal Forest, its [[quest]] map),
# Primal Forest, Frozen Seaway, Heaven's Mount (GU 24 = the heavens_mount alias, its [[quest]] map), Arena, Volcanic
# Hollow, Sanctuary (GU 16, where GU's own Shagaru Magala quests 10334 / 10701 / 11408 are, C; the CSV's 18 is not
# Shagaru's). 6 / 7 / 8 / 18 / 19 (Great Desert, Tower Summit, Speartip Crag, night Dunes, Battlequarters): the GU stage
# of their map package's alias (its package.toml gu_stage), for the 4U quest batch (shared/4u/quests)
MAP_4U = {2: 'sunken_hollow', 5: 'heavens_mount', 6: 'great_desert', 7: 'tower_summit', 8: 'speartip_crag',
          18: 'dunes_night', 19: 'battlequarters'}  # 4U stage -> the map package of its GU stage alias ([[quest]] map)
NAME_4U = {43: 'Savage Deviljho', 45: 'Furious Rajang', 97: 'Chaotic Gore Magala', 79: 'White Fatalis'}   # 4U
# emName names these variants like their base (tour4u); 97: S, its quests break its right and left wingarm apart;
# 79: the maintainer (2026-12-18; its own archive and battle theme bgm_em079, em 78 no theme of its own)
INTRUDER_FLAG = quest4u.INTRUDER_FLAG   # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
QD_INTRUDE = quest4u.QD_INTRUDE
COMPANION_RESTORE = 5               # GU's Queen quests' Seltas (10605 / 10727 / 11305, C)
PAW_PASS_4U = 786                   # 4U's Paw Pass Ticket: delivering it is GU's hunt-a-thon objective, type 7 (S: GU
THON_RESTORE = 10                   # 411's objective line names the ticket), its boss back 10 times (407 / 411 / 11349)
# GU break codes (subquest type 8: decimal digits, one per break group) of 4U's 0x204 parts, per 4U em: C where a GU
# subquest's English text is 4U's; S from GU's combined codes (e.g. Zinogre 13 = head + front legs -> front legs 3)
PART_CODE = {
    (11, 2): 1,     # Tigrex head (C: q608 / q11462 "Wound the Tigrex's head")
    (11, 3): 2,     # Tigrex claw (S: GU 2 "Break Tigrex's claws")
    (11, 7): 7,     # Tigrex tail (C: q10602 "Sever a Tigrex's tail")
    (44, 3): 2,     # Brachydios front leg (S: GU 2 "arms", 12 = head + front legs)
    (14, 2): 1,     # Iodrome head (C: q10227)
    (48, 2): 1,     # Zinogre head (C: q905 / q11355)
    (48, 3): 3,     # Zinogre front leg (S: GU 13 = head + front legs)
    (48, 4): 2,     # Zinogre back (C: q603)
    (22, 2): 1,     # Zamtrios head (C: q804 / q11207)
    (22, 5): 4,     # Zamtrios tail (S: GU 14 = head and tail)
    (2, 2): 1,      # Rathalos head (S: GU 12 = head + wings, wings 2)
    (30, 5): 4,     # Yian Garuga back (S: GU 14 = head + back)
    (13, 2): 1,     # Gendrome head (C: q10111's subquest text names the head)
    (21, 4): 3,     # Tetsucabra back (C: q10224's subquest text names the back)
    (17, 8): 3,     # Congalala tail (G: GU's Congalala break record has groups 10 / 20 / 30, its subquests name only
                    # 1 crest and 2 claws; the third taken for the tail)
    # the 4U quest batch (shared/4u/quests, 2026-12-18): traced by English subquest lines (C), the part named in GU's
    # one-part or combined codes (S; combined codes list their digits ascending, not in the text's order)
    (1, 2): 1,    # Rathian head (S: GU's combined codes)
    (1, 4): 3,    # Rathian back (S: GU's one-part subquest of that part)
    (1, 7): 7,    # Rathian tail (S: GU's one-part subquest of that part)
    (2, 3): 2,    # Rathalos wing (S: GU's one-part subquest of that part)
    (2, 7): 7,    # Rathalos tail (S: GU's one-part subquest of that part)
    (5, 1): 1,    # Gold Rathian head (S: GU's one-part subquest of that part)
    (5, 2): 2,    # Gold Rathian wing (S: GU's combined codes)
    (5, 3): 3,    # Gold Rathian back (S: GU's combined codes)
    (5, 7): 7,    # Gold Rathian tail (S: GU's combined codes)
    (6, 3): 3,    # Silver Rathalos back (S: GU's combined codes)
    (7, 2): 1,    # Yian Kut-Ku head (S: GU's one-part subquest of that part)
    (9, 2): 1,    # Gypceros crest (S: GU's one-part subquest of that part)
    (19, 3): 2,    # Rajang tail (S: GU's one-part subquest of that part)
    (20, 2): 1,    # Kecha Wacha ear (S: GU's one-part subquest of that part)
    (21, 2): 1,    # Tetsucabra jaw (S: GU's one-part subquest of that part)
    (21, 3): 2,    # Tetsucabra hind leg (S: GU's combined codes)
    (23, 2): 1,    # Najarala head (S: GU's one-part subquest of that part)
    (23, 4): 3,    # Najarala back (S: GU's one-part subquest of that part)
    (23, 5): 4,    # Najarala tail (S: GU's one-part subquest of that part)
    (25, 2): 1,    # Seltas horn (C: GU's subquest line is 4U's)
    (26, 2): 1,    # Seltas Queen head (S: GU's combined codes)
    (26, 5): 4,    # Seltas Queen tail (S: GU's one-part subquest of that part)
    (28, 2): 1,    # Gore Magala feeler (C: GU's subquest line is 4U's)
    (28, 4): 3,    # Gore Magala wingarm (S: GU's combined codes)
    (28, 5): 4,    # Gore Magala wing (S: GU's combined codes)
    (29, 0): 1,    # Shagaru Magala horn (C: GU's subquest line is 4U's)
    (31, 0): 1,    # Kushala Daora head (S: GU's combined codes)
    (31, 7): 7,    # Kushala Daora tail (S: GU's one-part subquest of that part)
    (32, 0): 1,    # Teostra head (S: GU's one-part subquest of that part)
    (32, 1): 2,    # Teostra wingtalon (S: GU's combined codes)
    (33, 0): 1,    # Akantor head (S: GU's combined codes)
    (33, 1): 2,    # Akantor back (S: GU's one-part subquest of that part)
    (36, 2): 1,    # Khezu head (S: GU's combined codes)
    (36, 3): 2,    # Khezu body (S: GU's one-part subquest of that part)
    (40, 2): 1,    # Gravios head (S: GU's one-part subquest of that part)
    (40, 5): 4,    # Gravios wing (S: GU's combined codes)
    (42, 2): 1,    # Deviljho head (S: GU's one-part subquest of that part)
    (42, 7): 7,    # Deviljho tail (S: GU's one-part subquest of that part)
    (43, 1): 1,    # Deviljho head (S: GU's one-part subquest of that part)
    (44, 2): 1,    # Brachydios head (S: GU's one-part subquest of that part)
    (44, 7): 7,    # Brachydios tail (S: GU's one-part subquest of that part)
    (45, 1): 1,    # Rajang horn (S: GU's one-part subquest of that part)
    (47, 2): 1,    # Lagombi head (S: GU's one-part subquest of that part)
    (48, 7): 7,    # Zinogre tail (S: GU's one-part subquest of that part)
    (88, 2): 1,    # Seregios horn (S: GU's one-part subquest of that part)
    (88, 3): 2,    # Seregios wing (S: GU's combined codes)
    (97, 4): 3,    # Gore Magala wingarm (S: GU's one-part subquest of that part)
    (97, 5): 4,    # Gore Magala wingarm (S: GU's one-part subquest of that part)
    (98, 1): 1,    # Raging Brachydios head (S: GU's one-part subquest of that part)
    (99, 2): 1,    # Diablos horn (S: GU's one-part subquest of that part)
    (99, 3): 2,    # Diablos back (S: GU's one-part subquest of that part)
    (103, 0): 1,    # Chameleos horn (S: GU's one-part subquest of that part)
    (103, 1): 2,    # Chameleos wing (S: GU's combined codes)
    (103, 7): 7,    # Chameleos tail (S: GU's one-part subquest of that part)
    (107, 2): 1,    # Daimyo Hermitaur shell (S: GU's one-part subquest of that part)
    (107, 3): 2,    # Daimyo Hermitaur claw (S: GU's combined codes)
    (2, 4): 3,     # Rathalos back (S by analogy: as Gold Rathian / Silver Rathalos; the maintainer, 2026-12-18)
    (6, 1): 1,     # Silver Rathalos head (S by analogy: 4U's part 1 as Gold Rathian's; the maintainer, 2026-12-18)
    (6, 7): 7,     # Silver Rathalos tail (S by analogy: 4U's part 7 as Gold Rathian's; the maintainer, 2026-12-18)
    (17, 2): 1,     # Congalala comb (S by analogy: GU's crest; the maintainer, 2026-12-18)
    (116, 0): 1,     # Ukanlos chin (S by analogy: GU's jaw; the maintainer, 2026-12-18)
    (98, 2): 2,     # Raging Brachydios front leg (S by analogy: Brachydios' (44, 3); the maintainer, 2026-12-18)
    (28, 7): 7,     # Gore Magala tail (S by analogy: every GU tail code is 7; the maintainer, 2026-12-18)
    (33, 7): 7,     # Akantor tail (S by analogy: every GU tail code is 7; the maintainer, 2026-12-18)
    (88, 7): 7,     # Seregios tail (S by analogy: every GU tail code is 7; the maintainer, 2026-12-18)
    (99, 7): 7,     # Diablos tail (S by analogy: every GU tail code is 7; the maintainer, 2026-12-18)
    # GU break code digit = GU break group = bui cond / 10 - 1 (result.arc quest\bui\bui_s<rank>, module/items.c)
    (40, 4): 3,     # Gravios chest (C: 4U group 4 = GU cond 40, Black Gravios' items_em005_01.py)
    (22, 4): 3,     # Zamtrios front leg (C: 4U group 4 = GU cond 40, Tigerstripe's items_em067_01.py)
    (27, 2): 1,     # Nerscylla claw (C: 4U group 2 = GU cond 20, Shrouded's items_em070_01.py)
    (105, 2): 1,    # Cephadrome top fin (S: GU cond 20 holds 4U group 2's item, bui_s2 and bui_s4)
    (33, 2): 3,     # Akantor belly (S: GU cond 40 holds most of 4U group 2's items, s2 and s4; groups 0 / 1 =
                    # conds 20 / 30 = head 1 / back 2, as GU's subquests)
    (116, 3): 4,    # Ukanlos front leg (S: GU cond 50 = its 'claws' code 4 holds 4U group 3's items, s2 and s4)
    (30, 3): 2,     # Yian Garuga ears (S: GU cond 30 holds 4U group 3's items at G; the digit GU's subquests
                    # leave free: head 1, wingtalon 3, back 4)
    # the batch's quests with a ported boss (shared/4u/quests --package): GU's code = a break group digit, cond / 10 - 1
    (3, 4): 3,      # Pink Rathian back (C: the Rath class's 3 back, q11248; her 4U group 4, cond 40)
    (12, 7): 7,     # Brute Tigrex tail (C: the Tigrex class's 7, q10602; Brute's builder, m10610)
    (35, 0): 1,     # Oroshi Kirin horn (S: his one break group, cond 20; GU has no Kirin wound subquest, C)
    (80, 7): 7,     # Molten Tigrex tail (S: the Tigrex class's 7)
    (89, 1): 3,     # Gogmazios back (C: his part 1 = break group 3, build_gog_quest.py, tested in 11491)
    (90, 2): 1,     # Ash Kecha Wacha ears (C: her builder, 4U m10804's part 2 = ears, GU's 1, q10411)
    (90, 4): 3,     # Ash Kecha Wacha tail (C: GU's Kecha Wacha 3 tail, q11244 "ears and tail" 13; her cond 40)
}

# Quests by 4U number: tpl (optional: pick_template), star (the GU board, checked against the template), rank (village
# quests only: the rank class, questData +0x13), rows per boss in spawn order (intruders take base_record): {index:
# ('ref', 4U quest) | ('partner', index) | ('as', index) | ('rows', hp, atk) | ('none',)}. Notes after each line: the re-checked placement.
QUESTS = {
    513: dict(star=8, rank=3, rows={0: ('ref', 10217), 1: ('ref', 10217)}, rem_from={0: 805, 1: 805}, rem_sub=805),
    # the Frozen Seaway, which GU opens in village High Rank only (its first village quest there is ★8 class 3, C):
    # village High Rank ★8 (placement v2, the maintainer, 2026-12-18; ★4 Low Rank before), GU's ★8 Khezu record
    # (805 / 831), 4U 0.66 / 0.75 of m10217; rewards and subquest row GU's High Rank Khezu (805), as 615
    517: dict(star=9, rank=3, rows={0: ('ref', 518)}, rem_from={0: 914}, rem_sub=914),
    # 517 / 603 / 606 / 616 (placement v2, the maintainer, 2026-12-18; village ★6 Low Rank before): Ancestral Steppe,
    # Volcanic Hollow and Primal Forest open in village High Rank only (C), so village High Rank at the star nearest
    # 4U's where GU has a record of the species: Tigrex ★9 (914 / 929 / 932; none at ★7 / ★8), Brachydios ★10 (1003;
    # none at ★8 / ★9), Iodrome ★8 (840). Rewards and subquest row: GU's village High Rank quests of the species, as 615
    603: dict(star=10, rank=3, rows={0: ('ref', 2602)}, rem_from={0: 1003}, rem_sub=1003),
    606: dict(star=9, rank=3, rows={0: ('ref', 10318), 1: ('ref', 10318)}, rem_from={0: 914, 1: 914}, rem_sub=914),
    # 4U 0.95 / 0.91 of m10318 (4U's only plain Low Rank two-boss Tigrex quest, Tigrex + Zinogre), floored
    615: dict(star=8, rank=3, rows={0: ('partner', 1), 1: ('none',)}, rem_from={0: 710, 1: 804},
                rem_sub=10704),
    # Zamtrios has no GU Low Rank quest (GU brings him in High Rank only; 4U 514 is left out for it), so this 4U Low
    # Rank quest moves to village High Rank (the maintainer, 2026-12-04), on ★8 (the maintainer, 2026-12-18: the
    # village ★6 board reads as Low Rank to players, community report; ★6 class 3 before): his rows GU's record there
    # (base_record: 804 / 831), the Tetsucabra by 4U's ratio to him here; rewards GU's High Rank rows of both (710 /
    # 804's A), the delivery subquest GU's plain High Rank subquest row (rem_220070: 10635 / 10636 / 10704)
    616: dict(star=8, rank=3, rows={0: ('ref', 502), 1: ('partner', 0)}, rem_from={0: 941, 1: 916}, rem_sub=941),
    # Iodrome: GU's village ★8 record (840); Gore Magala (no frenzy, 4U list 1 = second round) has no village ★8 High
    # Rank record: rows by 4U's ratio to the Iodrome here (the partner rule), record bytes of his nearest.
    # Rewards: GU's village High Rank quests led by each (941 Iodrome, 916 Gore Magala, both ★9)
    620: dict(star=6, rank=0, rows={0: ('ref', 511)}, rows_from={0: 605}),
    # one Rathalos (the Rathian is an intruder): single vs single (4U m00511, single). GU's only ★6 village LR Rathalos
    # is the two-boss 607 (11/19/5): GU's ★6 single rows instead, Tigrex's (605, 17/18/5, as every ★6 LR single), the
    # Rathalos's own record bytes (607)
    622: dict(star=6, rank=0, rows={0: ('ref', 624)}),
    # 620 / 622: GU's village ★6 Low Rank (class 0) records of the species (607 / 603)
    908: dict(star=10, rank=3, rows={0: ('ref', 10605)}),
    # 908 / 909 / 910 / 2628: GU's village ★10 High Rank (class 3; ★10 also holds class 5 = G) records
    909: dict(star=10, rank=3, rows={0: ('ref', 10702)}),
    910: dict(star=9, rank=3, rows={0: ('ref', 10724), 1: ('partner', 0), 2: ('partner', 1)}),
    # Rathalos: GU's village ★10 HR multi record (1032); no village HR Seltas Queen at ★10 (★9 only): her rows by 4U's
    # ratio to the Rathalos here (1.0), her record bytes from her ★9 quest
    2628: dict(star=10, rank=3, tpl=1046, rows={0: ('as', 2), 1: ('as', 2), 2: ('none',)}),
    # the maintainer: the village's hardest High Rank quest (4U's caravan 6★ finale has HR / G attack rows 69 / 70 / 80;
    # its LR HP rows are not used, as on the hub): all three on GU's top village ★10 HR main-boss rows, Shagaru's (1004,
    # 37 / 66 / 19, as GU's ★10 HR Rajang 1006). Furious Rajang has no village HR record, Zinogre only a hunt-all one
    # (1049, 24). Template: GU's village ★10 HR hunt-all 1046 (type 5, lowest ID; none on the Sanctuary)
    10319: dict(star=5, rows={0: ('partner', 1), 1: ('none',)}, rem_from={0: 10420, 1: 10514},
                  rem_sub=804),
    # as 615: GU's first hub High Rank board with Zamtrios in a multi quest, ★6 (10635; ★5 has him single only), his
    # rows GU's multi record there, the Tetsucabra's by 4U's ratio to him, floored at GU's own ★6 multi (10636);
    # rewards GU's High Rank rows of both (10420 / 10514's A), the wound-Zamtrios subquest GU's Zamtrios subquest row
    # (804's rem_220172; 10514's subquest is another species')
    10322: dict(star=6, rows={0: ('ref', 10308)}, rem_from={0: 10602}, rem_sub=10602),
    # the Frozen Seaway opens in hub High Rank only (C): hub ★6, the nearest High Rank star to 4U's ★3 with a GU Tigrex
    # record (10602; none at ★4 / ★5; placement v2, 2026-12-18, ★3 before); rewards GU's High Rank Tigrex (10602)
    10323: dict(star=3, rows={0: ('ref', 10310)}),
    10522: dict(star=6, rows={0: ('ref', 10531)}),
    10528: dict(star=6, rows={0: ('ref', 10520)}),
    10529: dict(star=6, rows={0: ('ref', 824)}),
    # base: GU's ★6 single Rathalos (10603 / 10620, 40 / 53 / 56), not the CSV's intruder record of 10601 (31)
    10530: dict(star=6, rows={0: ('ref', 10521), 1: ('partner', 0)}),
    10618: dict(star=7, tpl=10706, rows={0: ('ref', 10605)}),
    # base: GU's ★7 single Brachydios (10705 / 10712, 43), not the CSV's intruder record of 10706 (34)
    10827: dict(star=12, rows={0: ('ref', 60220), 1: ('ref', 60220)}),
    # no GU multi Zamtrios at G2: GU's single G2 Zamtrios (11207, 67 / 86 / 85) for both; 4U gives both its single row
    # too (ratio 1.0)
    60001: dict(star=3, rows={0: ('ref', 10317), 1: ('ref', 10317)}),
    60121: dict(star=5, rows={0: ('ref', 10507), 1: ('partner', 0)}),
    # the CSV's 2.08 for the Congalala is against 4U's only plain High Rank Congalala (m10419, HR 4): rejected; her rows
    # by 4U's ratio to the Lagombi here, floored at GU's ★5 Congalala (10543)
    60142: dict(star=7, rows={0: ('ref', 62103)}),
    60242: dict(star=13, rows={0: ('none',)}),
    # 4U has no plain G Yian Garuga quest (C, the CSV): GU's G3 single Garuga (11302) as is; size 125 % (4U)
    62201: dict(star=12, rows={0: ('ref', 10819)}),
    62203: dict(star=14, rows={0: ('ref', 60226)}),
    # Sunken Hollow (map sunken_hollow, 2026-11-29: once PR #60 brought the map)
    609: dict(star=6, rank=0, rows={0: ('ref', 408), 1: ('partner', 0)}),
    # Gendrome (frenzy 1) then Khezu (frenzy 2, 4U list 1 = second round), hunt all. 4U's caravan 6-star finale of both
    # species, above all their plain 4U Low Rank quests (513, two frenzied Khezu at 4U 5 stars, is GU's village 4):
    # GU's top village Low Rank multi records are Gendrome 5 (522, 11 / 14 / 4) and Khezu 4 (423), and 5 is GU's top
    # village Low Rank star with Khezu at all (q507, a type-4 quest: no regular record): village 5, multi vs multi.
    # Gendrome by 4U's ratio over m00408 (4U's caravan Congalala + Gendrome, multi); Khezu has no GU record at village 5:
    # his rows by 4U's ratio to the Gendrome here (the partner rule), record bytes of his nearest (423)
    10837: dict(star=12, rows={0: ('ref', 60219), 1: ('ref', 10813)}),
    # Nerscylla + Tetsucabra (frenzy 1 both), both targets: 4U's G1, moved up to G2 where GU has Nerscylla (G2..G4;
    # placement v2, the maintainer, 2026-12-18; G3 before); 4U ratios over m60219 / m10813 (the CSV's plain G
    # references), floored
}
_SETS = {}           # setEmMain name -> data over every quest built: one content per name, as GU's


def spawns_4u(q):
    """4U boss spawns of every list of the table at +0x28 up to a 0 pointer: [(em, count, area, (x, y, z, rot), list,
    +0xC, +0xF)]"""
    tbl, out = struct.unpack_from('<I', q, 0x28)[0], []
    for li in range(4):
        rec = struct.unpack_from('<I', q, tbl + 4 * li)[0]
        if not rec: break
        while struct.unpack_from('<I', q, rec)[0] != 0xFFFFFFFF:
            em, count = struct.unpack_from('<II', q, rec)
            out.append((em, count, q[rec + 9], struct.unpack_from('<4f', q, rec + 0x10), li, q[rec + 0xC], q[rec + 0xF]))
            rec += 0x28
    return out


def stats_block(q, i):
    o = STATS_4U + 8 * i
    return (struct.unpack_from('<H', q, o)[0],) + tuple(q[o + 3:o + 6])


class GU:
    """GU's hub quests (10101..11499) or village quests (below 10000), listed in quest_group: questData by ID, records,
    icons, texts. rank (village): questData +0x13, the rank class, which every search of that board keeps (village ★6
    holds classes 0 and 3, ★10 classes 3 and 5)"""
    def __init__(self, R, village=False):
        import modsave
        self.R, self.qd, self.rank = R, {}, None
        listed = modsave.gu_quest_indexes()
        for p in R.files:
            if '/loc/arc/quest/q' not in p or not p.endswith('.arc'): continue
            qid = int(p[-11:-4])
            if (qid < 10000 if village else 10100 < qid < 11500) and qid in listed:
                f = arc_files(R.read(p))
                k = 'loc\\quest\\questData\\questData_%07d' % qid
                if k in f: self.qd[qid] = f[k][1]
        self.files = set(R.files)

    def arc(self, qid):
        return arc_files(self.R.read('/nativeNX/loc/arc/quest/q%07d.arc' % qid))

    @staticmethod
    def recs(d):
        return [struct.unpack_from('<HBBBBBBBHBB', d, 0x64 + 13 * k) for k in range(5)]

    def regular(self, qid, urgent=True):
        """a hunt / capture / multi-monster quest (types 0, 1, 2, 5; not a tour, gathering or special one) of the rank
        class in use (village); urgent = False: no urgent (key) quest either"""
        d = self.qd[qid]
        return (d[0x10] in (0, 1, 2, 5) and (urgent or not struct.unpack_from('<H', d, 0x16F)[0] & URGENT) and
                self.rank in (None, d[0x13]))

    def slots(self, d):
        """[(slot, record, role)] of a questData's bosses, role 'single' / 'multi' (main bosses: slots 0 / 1, and every
        slot of a type-5 quest: GU's waves) or 'intruder' (slots 2..4 of another quest)"""
        rs = self.recs(d)
        multi = d[0x10] == 5 or bool(rs[0][0] and rs[1][0])
        return [(k, r, 'intruder' if k >= 2 and d[0x10] != 5 else 'multi' if multi else 'single')
                for k, r in enumerate(rs) if r[0]]

    def base_record(self, gid, star, tiers):
        """(GU quest, record) of species gid at that star, no aura: the first tier with a record, the highest HP in it"""
        for tier in tiers:
            best = None
            for qid, d in sorted(self.qd.items()):
                if d[0x12] != star or not self.regular(qid): continue
                for k, r, role in self.slots(d):
                    if r[0] == gid and not r[2] and role == tier and (not best or r[4] > best[1][4]): best = (qid, r)
            if best: return best
        return None

    def intruder_rows(self, star):
        """GU's most common intruder rows (HP, attack, other) at that star, over every species, and a quest with them"""
        from collections import Counter
        c = Counter((r[4], r[5], r[6]) for qid, d in self.qd.items() if d[0x12] == star and self.regular(qid)
                    for k, r, role in self.slots(d) if role == 'intruder' and not r[2])
        rows = c.most_common(1)[0][0]
        return rows, next(q for q, d in sorted(self.qd.items()) if d[0x12] == star and self.regular(q) and
                          any(role == 'intruder' and (r[4], r[5], r[6]) == rows for k, r, role in self.slots(d)))

    def nearest_record(self, gid, star):
        """any record of gid (no aura) at the nearest star, the same rank group first, a regular quest's first (q507's
        type-4 Khezu restores 10 times): (GU quest, record)"""
        grp = lambda s: 0 if s <= 3 else 1 if s <= 7 else 2
        other = (lambda d: d[0x13] != self.rank) if self.rank is not None else (lambda d: grp(d[0x12]) != grp(star))
        odd = lambda qid, d: d[0x10] not in (0, 1, 2, 5)
        cands = [(other(d), odd(qid, d), abs(d[0x12] - star), qid, r) for qid, d in self.qd.items()
                 for r in self.recs(d) if r[0] == gid and not r[2]]
        return min(cands)[3:]

    def icon(self, gid):
        """GU's board icon of monster gid: the icon of a GU quest whose first boss it is (no aura)"""
        for qid, d in sorted(self.qd.items()):
            r = self.recs(d)[0]
            if r[0] == gid and not r[2] and d[0xD6] and self.regular(qid): return d[0xD6]
        raise KeyError('no GU quest with %#x first' % gid)


def pick_template(G, star, obj, stage, targets):
    """a regular quest of G's board (and rank class) of that star with that objective type (1 hunt, 2 capture, 3 hunt
    all: GU's are multi-monster quests, type 5 with a wave spawn type at +0xB2; else a hunt), not urgent, no aura: on
    the stage first, then with as many targets (1 / 2), then the lowest ID. A capture where GU has none at that star
    (village ★2 / ★5 Low Rank, hub ★1): a hunt's, its objective is rewritten anyway"""
    want = obj if obj in (1, 2, 3) else 1
    c = [(G.rank is not None and d[0x11] != 10, G.qd[q][0x14] != stage, (d[0x24] != 0) != (targets == 2), q)
         for q, d in G.qd.items() if d[0x12] == star and d[0x10] in ((5,) if want == 3 else (0, 2)) and d[0x1F] == want
         and not any(r[2] for r in G.recs(d)) and G.regular(q, False) and not any(d[0xAD:0xB2] + d[0xB3:0xCC])
         and (want == 3 or not d[0xB2])]
    return min(c)[-1] if c or want != 2 else pick_template(G, star, 1, stage, targets)


def link_names(f, qid):
    tl = f['loc\\quest\\questLink\\questLink_%07d' % qid][1]
    return tl, [tl[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(15)]


def nando_gu(R):
    gu = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}['enemy\\resident\\em_nando_tbl']
    return [struct.unpack_from('<8f', gu, 16 + 32 * k) for k in range((len(gu) - 16) // 32)]


def row4u(exe, row):
    return struct.unpack_from('<8f', exe, NANDO_4U - EXE_BASE + 32 * row)


def pick(nando, col, target, floor):
    """em_nando row whose column col is nearest target and not below floor (a value)"""
    return min((abs(nando[k][col] - target), k) for k in range(len(nando)) if nando[k][col] >= floor - 1e-3)[1]


def build(G, H, exe, nando, gu_item, map_id, em_gu, out, k, spec_q, hp_table=None, spec=None):
    """G: GU's quests of the quest's board (village below 10000, with the spec's rank class), H: the hub's (icons);
    spec: QUESTS' entry of the quest, or another package's (shared/4u/quests/tools/build_quests4u.py)"""
    qid, num = spec_q['quest'], spec_q['from_4u']
    spec = spec or QUESTS[num]
    village = qid < 10000
    assert village == ('rank' in spec), (num, 'a village quest names its rank class, a hub quest none')
    G.rank = spec.get('rank')
    sid, m4 = '%07d' % qid, 'm%05d' % num
    q4 = quest_4u(num)
    sp = spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    # a ported monster (spec guests {4U em: (ID naming it, species of its rows, ID at spawn)}, a boss or an intruder):
    # named by its stand-in, standin_alt or alt_in ID, swapped / upgraded at spawn by the core (module/main.c
    # standin_swap); an objective, a subquest or a frenzy row names its ID at spawn (it dies as that ID: the quest-end
    # tally compares the killed ID, the Apex package's apex_targets); its board icon is spec icons' {4U em: byte}
    guests = spec.get('guests', {})
    gid_of = lambda em: guests[em][0] if em in guests else em_gu[NAME_4U.get(em, names4[em])]
    rid_of = lambda em: guests[em][1] if em in guests else gid_of(em)
    tid_of = lambda em: guests[em][2] if em in guests else gid_of(em)
    order = sorted({(s[4], s[5]) for s in sp})
    bosses = [dict(em=s[0], gid=gid_of(s[0]), count=s[1], area=s[2], pos=s[3], round=order.index((s[4], s[5])),
                   state=s[6], block=i, slot=i) for i, s in enumerate(sp)]
    intr = quest4u.intruders_4u(q4)                          # weight > 0
    assert not intr or len(bosses) <= 2, (m4, 'intruders after more than two bosses')
    stage = STAGE_GU[q4[0xC4]]
    assert spec_q.get('map') == MAP_4U.get(q4[0xC4]), (m4, 'package.toml map against the 4U stage')
    objs, sub4 = objectives_4u(q4)
    objs = [o for o in objs[:2] if o[0]]                    # +0xCB can count the subquest record too (m10421: 3)
    star = spec['star']
    multi = len(bosses) >= 2

    # --- template: questData (stars, rank class, start area, flags, money), then 4U's values
    n_targets = 2 if len(objs) == 2 or (q4[0xA0] == 8 and sum(b['count'] == 1 for b in bosses) == 2) else 1
    hunt_all = q4[0xA0] == 8 and sum(b['count'] == 1 for b in bosses) > 2   # GU's hunt all (objectives below)
    tpl_id = spec.get('tpl') or pick_template(G, star, 3 if hunt_all else {1: 1, 0x81: 2}.get(objs[0][0], 1), stage,
                                              n_targets)
    tpl = G.arc(tpl_id)
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x12] == star and (tpl_id < 10000) == village, (tpl_id, 'template stars')
    assert G.rank is None or qd[0x13] == G.rank, (tpl_id, 'template rank class')
    if village: qd[0x11] = 10
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT and not any(qd[0xAD:0xB2] + qd[0xB3:0xCC]) and (
        not qd[0xB2] or len(sp) > 2), (tpl_id, 'template')      # +0xB2: the boss spawn type, set below for waves
    restaged = qd[0x14] != stage
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition: 4U has none here

    # --- objectives
    companion = lambda b: b['count'] > 1
    thon = objs[0][:2] == (2, PAW_PASS_4U)                  # one endless boss (count 99), 4U's subquest kept
    if thon:                                                # (the maintainer, 2026-12-18: 4U m10421 / m60221)
        assert len(objs) == 1 and len(bosses) == 1, (m4, objs, 'hunt-a-thon')
        targets, kind = [(7, 0, 1)], 'hunt-a-thon'
        qd[0x10] = 4
    elif q4[0xA0] == 8:                                       # 4U's hunt all: every boss but a companion
        hunted = [b for b in bosses if not companion(b)]
        targets = [(1, tid_of(b['em']), 1) for b in hunted] if len(hunted) <= 2 else None
        kind = 'hunt all'
    elif objs[0][0] == 0x204:                               # 62201: a wound objective (the maintainer: kept); 62202
        assert all(t == 0x204 for t, _, _ in objs), (m4, objs)   # two (both, as two hunt targets)
        targets, kind = [(8, tid_of(e), PART_CODE[e, n]) for _, e, n in objs], 'wound'
    elif objs[0][0] == 2:
        assert len(objs) == 1 and gu_item(objs[0][1]) is not None, (m4, objs)
        targets, kind = [(5, gu_item(objs[0][1]), objs[0][2])], 'deliver'
    else:
        assert all(t in (1, 0x81, 0x101) for t, _, _ in objs) and len(objs) <= 2, (m4, objs)
        targets = [(2 if t == 0x81 else 1, tid_of(e), n) for t, e, n in objs]   # 0x101 slay: GU's hunt
        kind = 'capture' if objs[0][0] == 0x81 else 'hunt'
    if targets is None:                                     # more than two targets: GU's hunt all (the template's)
        assert tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x1F] == 3, (tpl_id, 'no hunt-all template')
        qd[0x1D] = 0
    else:
        qd[0x1D] = len(targets) - 1                         # two targets: rule 1, both (Desert Seltas')
        qd[0x1F:0x29] = bytes(10)
        for i, t in enumerate(targets):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, *t)
    if len(bosses) > 2:                                     # waves (issue #53)
        qd[0x10] = 5
        qd[0xB2] = quest4u.spawn_type([sum(1 for s in sp if s[4] == li) for li in sorted({s[4] for s in sp})])
        for b in bosses: b['round'] = 0

    # --- subquest
    t, e, n = sub4
    if t == 0:
        sub = bytes(5)
    elif t == 0x204:
        sub = struct.pack('<BHH', 8, tid_of(e), PART_CODE[e, n])
    elif t == 2:
        assert gu_item(e) is not None, (m4, 'subquest item %d' % e)
        sub = struct.pack('<BHH', 5, gu_item(e), n)
    elif t in (1, 0x101):                                   # 0x101 slay (small monsters too): GU's hunt
        sub = struct.pack('<BHH', 1, tid_of(e), n)
    elif t == 0x81:     # capture: GU's main objective type 2, never a subquest in GU (4U m10911; the maintainer, untested)
        sub = struct.pack('<BHH', 2, tid_of(e), n)
    elif t == 0x4004:                                       # suppress the frenzy N times: our type (module/frenzy.c)
        sub = struct.pack('<BHH', quest4u.SUBQ_FRENZY, tid_of(e), n)
    else:                                                   # topple while mounted: GU's own type, 4U's count (0: once)
        assert (t, e) == (0x2004, 0), (m4, sub4)
        sub = struct.pack('<BHH', quest4u.SUBQ_MOUNT, 0, n)
    qd[0x29:0x2E] = sub
    money_kind = 8 if sub[0] == quest4u.SUBQ_FRENZY else sub[0]   # no GU quest has ours: a wound's, as GU's monster
                                                                   # subquests
    if not sub[0]:
        for o in (0x3D, 0x49, 0x51): struct.pack_into('<I', qd, o, 0)
    elif tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29] != money_kind:   # sub money of that kind
        mq = [q for q, d in sorted(G.qd.items()) if d[0x12] == star and d[0x29] == money_kind and G.regular(q)]
        src = G.qd[mq[0]] if mq else bytes(0x60)
        for o in (0x3D, 0x49, 0x51): qd[o:o + 4] = src[o:o + 4]

    # --- supply box: the template's on its stage, else a GU quest's of that board, star (and rank class) and stage
    st_id = tpl_id if not restaged else next((q for q, d in sorted(G.qd.items()) if d[0x12] == star and
                                               d[0x14] == stage and G.regular(q)), tpl_id)
    st = G.arc(st_id) if st_id != tpl_id else tpl
    supp = st['quest\\supp\\' + link_names(st, st_id)[1][13]][1]
    qd[0x58:0x60] = G.qd.get(st_id, qd)[0x58:0x60] if st_id != tpl_id else qd[0x58:0x60]
    supp = quest4u.night_drinks(G.R, qid, supp)   # a quest on the night Dunes (Apex Diablos' 11393): Hot Drinks
    if village:                     # GU's village boxes: 0 (Sanctuary) or 1 Map at the start, the hub's 4 (porting guide)
        slots = [struct.unpack_from('<HBB', supp, 8 + 4 * s) for s in range(40)]
        start = slots[:next((s for s in range(40) if slots[s][2]), 40)]
        assert sum(n for it, n, g in start if it == map_id) <= 1, (st_id, 'village box with more than one Map')

    # --- boss records
    recs, info, frenzy = [bytes(13)] * 5, [], []
    tiers = lambda m: ('multi', 'single', 'intruder') if m else ('single', 'multi', 'intruder')
    hp_of = {}
    for i, b in sorted(enumerate(bosses), key=lambda ib: spec['rows'][ib[0]][0] in ('partner', 'as', 'wave')):   # those last
        found = G.base_record(rid_of(b['em']), star, tiers(multi))
        base_q, base = found if found else (None, None)
        bytes_q, bytes_r = found if found else G.nearest_record(rid_of(b['em']), star)
        if i in spec.get('rows_from', {}):
            base_q = spec['rows_from'][i]
            d = G.qd[base_q]
            assert d[0x12] == star and G.regular(base_q) and G.slots(d)[0][2] == ('multi' if multi else 'single'), (
                m4, base_q, 'rows_from: a GU quest of the same kind at that star and rank class')
            own = base or bytes_r                       # no record of the species at that star: its nearest's bytes
            base = own[:4] + G.recs(d)[0][4:7] + own[7:]
        r4 = stats_block(q4, b['block'])
        how = spec['rows'][i]
        hp, atk, other = (base[4], base[5], base[6]) if base else (None, None, None)
        note = 'base q%s' % base_q + (' (record bytes of q%d)' % bytes_q if i in spec.get('rows_from', {}) else '')
        if how[0] == 'ref':
            rq = quest_4u(how[1])
            rb = next(j for j, s in enumerate(spawns_4u(rq)) if s[0] == b['em'])
            rr = stats_block(rq, rb)
            r_hp, r_atk = row4u(exe, r4[1])[0] / row4u(exe, rr[1])[0], row4u(exe, r4[2])[1] / row4u(exe, rr[2])[1]
            hp = pick(nando, 0, nando[base[4]][0] * r_hp, nando[base[4]][0])
            atk = pick(nando, 1, nando[base[5]][1] * r_atk, nando[base[5]][1])
            note += ', 4U %.2f / %.2f of m%05d' % (r_hp, r_atk, how[1])
        elif how[0] == 'partner':
            p = bosses[how[1]]
            pr4 = stats_block(q4, p['block'])
            r_hp, r_atk = row4u(exe, r4[1])[0] / row4u(exe, pr4[1])[0], row4u(exe, r4[2])[1] / row4u(exe, pr4[2])[1]
            php, patk, poth = hp_of[how[1]]
            hp = pick(nando, 0, nando[php][0] * r_hp, nando[base[4]][0] if base else 0)
            atk = pick(nando, 1, nando[patk][1] * r_atk, nando[base[5]][1] if base else 0)
            other = other if base else poth
            note += ', 4U %.2f / %.2f of boss %d' % (r_hp, r_atk, how[1])
        elif how[0] == 'as':
            hp, atk, other = hp_of[how[1]]
            note += ', rows of boss %d' % how[1]
        elif how[0] == 'wave':
            pr4 = stats_block(q4, bosses[how[1]]['block'])
            r_hp, r_atk = row4u(exe, r4[1])[0] / row4u(exe, pr4[1])[0], row4u(exe, r4[2])[1] / row4u(exe, pr4[2])[1]
            php, patk, other = hp_of[how[1]]
            hp = php if r_hp == 1 else pick(nando, 0, nando[php][0] * r_hp, 0)
            atk = patk if r_atk == 1 else pick(nando, 1, nando[patk][1] * r_atk, 0)
            note = 'rows of boss %d, 4U %.2f / %.2f of it' % (how[1], r_hp, r_atk)
        elif how[0] == 'rows':                          # rows the maintainer chose from a comparison (QUESTS note)
            hp, atk = how[1], how[2]
            note += ', rows chosen by the maintainer'
        else:
            assert how == ('none',) and base, (m4, i, how)
        hp_of[i] = (hp, atk, other)
        if hp_table is not None: hp = hp_table
        restore = bytes_r[3]
        if thon:
            restore = THON_RESTORE
        elif companion(b):
            restore = restore if restore > 1 else COMPANION_RESTORE
        size = r4[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', b['gid'], 0, 0, restore, hp, atk, other, bytes_r[7], size,
                                      bytes_r[9], bytes_r[10])
        info.append('slot %d %#x %d/%d/%d restore %d size %d round %d (%s%s)' % (
            b['slot'], b['gid'], hp, atk, other, restore, size, b['round'], note,
            '' if found else '; record bytes of q%d' % bytes_q))
        if b['state']: frenzy.append((b['slot'], tid_of(b['em']), b['state']))
    info.sort()                                             # slot order
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    intr_info = []
    if intr:
        chance, minute, start = quest4u.intrude_4u(q4)
        qd[QD_INTRUDE:QD_INTRUDE + 10] = bytes([chance, minute, start, 0, 0, 0] + [e['weight'] for e in intr] +
                                               [0] * (3 - len(intr)) + [0])
        flags |= INTRUDER_FLAG
        for slot, e in zip(quest4u.INTRUDER_SLOTS, intr):
            gid = gid_of(e['em'])
            rid = rid_of(e['em'])
            found = G.base_record(rid, star, ('intruder',))
            src = G if any(r[0] == rid and not r[2] for d in G.qd.values() for r in G.recs(d)) else H   # no village
            bq, br = found or src.nearest_record(rid, star)     # record (Savage Deviljho, 4U m00807): the hub's bytes
            rows4, rq = ((br[4], br[5], br[6]), bq) if found else G.intruder_rows(star)
            size = stats_block(q4, e['block'])[0] or 100
            recs[slot] = struct.pack('<HBBBBBBBHBB', gid, 0, 0, 1, *rows4, br[7], size, br[9], br[10])
            bosses.append(dict(em=e['em'], gid=gid, count=1, area=e['area'], pos=e['pos'] + (quest4u.degrees(e['angle']),),
                               round=0, state=e['state'], slot=slot, intruder=True))
            intr_info.append('slot %d %#x weight %d state %d rows %d/%d/%d size %d (q%d%s)' % (
                slot, gid, e['weight'], e['state'], *rows4, size, rq,
                '' if found else ": GU's common intruder rows at that star"))
            if e['state']: frenzy.append((slot, tid_of(e['em']), e['state']))
        intr_info.insert(0, '%d %% from minute %d at %d %%' % (chance, minute, start))
    else:
        qd[QD_INTRUDE:QD_INTRUDE + 10] = bytes(10)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    qd[0x64:0x64 + 65] = b''.join(recs)
    icons = spec.get('icons', {})
    shown = ([quest4u.deliver_icon(H.R, targets[0][1])] if kind == 'deliver' else   # GU shows the item, no boss
             [icons.get(b['em']) or H.icon(b['gid']) for b in bosses if not b.get('intruder')])
    quest4u.board_icons(qd, shown, q4)
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = link_names(tpl, tpl_id)
    first = next(n for n in tnames[:5] if n != 'b_m00em000_00')
    base_set = tpl['quest\\boss\\setEmMain\\' + first][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:
        se = bytearray(base_set)
        x, y, z, rot = b['pos']
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = 'b_m%02dem%03d_%d%02d' % (stage, b['gid'] & 0xff, b['slot'], k)
        assert len(n) < 16 and not any(n in p for p in G.files), n
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        res.append(('quest\\boss\\setEmMain\\' + n, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    empty = 'quest\\boss\\setEmMain\\b_m00em000_00'   # a hunt-all template with 5 bosses has none: another quest's
    res.append((empty, T_SET, tpl[empty][1] if empty in tpl else next(G.arc(q)[empty][1] for q in sorted(G.qd)
                                                                       if empty in G.arc(q))))
    zak, gone = [], set()
    for r in zako_4u(q4):
        nm = names4[r[0]] if r[0] < len(names4) else 'em%d' % r[0]    # 4U names none (em 123 of m62207)
        if nm in em_gu and em_gu[nm] & 0x1000: zak.append((em_gu[nm],) + r[1:])
        else: gone.add(nm)
    esl_name = 'z_m%02dd_%d' % (stage, qid)
    assert not any(esl_name in p for p in G.files), esl_name
    esl = [esl_name if zak else 'z_m00d_000', 'z_m00d_000', 'z_m00d_000']
    if zak: res.append(('quest\\zako\\emSetList\\' + esl_name, T_ESL, esl_gu(zak)))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if sub[0] and ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, tnames[10], tnames[11], sub_name]
    if 'rem_from' in spec:
        rems = {}
        for i, rq in spec['rem_from'].items():
            d, rf = G.qd[rq], G.arc(rq)
            assert G.regular(rq) and d[0x13] == qd[0x13] and G.recs(d)[0][0] == bosses[i]['gid'], (
                m4, rq, 'rem_from: a GU quest of that rank class whose first boss is boss %d' % i)
            rem[i] = link_names(rf, rq)[1][8]
            rems[rem[i]] = rf['quest\\rem\\' + rem[i]][1]
            if len(bosses) == 1:            # one boss: its GU quest's rows A and B, as GU's one-boss quests (914)
                rem[1] = link_names(rf, rq)[1][9]
                rems[rem[1]] = rf['quest\\rem\\' + rem[1]][1]
        rem[2] = rem[3] = 'rem_000000'
        sq = spec['rem_sub']
        sf = G.arc(sq)
        rem[4] = link_names(sf, sq)[1][12]
        assert sub[0] and rem[4] != 'rem_000000', (m4, sq, 'rem_sub: a subquest and a GU subquest row')
        rems[rem[4]] = sf['quest\\rem\\' + rem[4]][1]
    for r in sorted(set(rem)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r] if r in rems else tpl['quest\\rem\\' + r][1]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in setrefs) + b''.join(ref(T_ESL, n) for n in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    # --- text (4U, 5 languages) + arc layout + files
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    print('quest %d = 4U %s (tpl q%d%s): star %d class %d stage %d, %d min, %s %s rule %d, sub %s; bosses %s; '
          'intruders %s; icons %s; box q%d; small monsters %d%s; "%s"' % (
              qid, m4, tpl_id, ', re-staged' if restaged else '', qd[0x12], qd[0x13], stage, qd[0x16], kind,
              qd[0x1F:0x29].hex(' '), qd[0x1D], qd[0x29:0x2E].hex(' '), info, intr_info or 'none',
              list(qd[0xD6:0xDB]), st_id, len(zak), ' (4U species GU lacks, left out: %s)' % sorted(gone) if gone else '',
              t4['eng'][0]))
    ids = [b['gid'] for b in bosses]
    assert not any(ids.count(guests[e][0]) > sum(b['em'] == e for b in bosses) for e in guests), (
        m4, 'a guest named by the ID of another monster of the quest (the core would swap that one too)')
    for slot, gid, state in frenzy:
        print('quest %d: frenzy row { %d, 0x%x, %d, %d }   /* 4U %s slot %d */' % (
              qid, qid, gid, state, slot + 1, m4, slot))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='boss vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(PKG, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    H, V = GU(R), GU(R, village=True)
    exe = open(EXE, 'rb').read()
    items_gu, items4u_eng = gear4u.gu_item_names(R, []), text_4u('eng')[0]
    gu_item = lambda k: items_gu.get(items4u_eng[k])
    em_gu = tour4u.gu_ems(R)
    nando = nando_gu(R)
    qs = paths.package_toml(NAME).get('quest', [])
    assert sorted(q['from_4u'] for q in qs) == sorted(QUESTS), 'package.toml [[quest]] against QUESTS'
    assert [q['quest'] for q in qs] == next(e['quests'] for e in alloc.shared() if e['name'] == NAME)
    for k, q in enumerate(qs):
        if a.only in (None, q['quest']):
            build(V if q['quest'] < 10000 else H, H, exe, nando, gu_item, items_gu['Map'], em_gu, a.out, k, q, a.hp_table)


if __name__ == '__main__':
    main()

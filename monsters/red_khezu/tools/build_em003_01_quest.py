"""build_em003_01_quest.py : Red Khezu's 4U quests for MHGU (one caravan quest for the village, four guild quests for
the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Black Diablos' (the Desert Seltas' readers, monsters/desert_seltas/tools/
build_seltas_quest.py; two-target hunts, standin_alt, a dropped intruder's weight scaled) and Blue Yian Kut-Ku's (the
village quest: the 4U box with one Map at the start, the gate, tools/quest_gates.py section QGAT), the intruders as GU's
own (tools/tour4u.py: 4U's weights, chance and timing in questData +0xCC..), the Sunken Hollow on its stage alias as
Berserk Tetsucabra's quests (allocations.toml stage_alias, maps/sunken_hollow).

  build_em003_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/red_khezu/romfs), per quest: the quest arc, loose questData / questLink and the 7 GMDs
(tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 37; scratch q4u.py): caravan -> village, guild -> hub
(the user, 2026-11-08), no Arena or event quests:
  842    m00810 caravan 8 (High Rank) "Snowbound Showdown", Frozen Seaway: hunt a Lagombi and a Red Khezu (both at the
         start); subquest wound the Lagombi's head; no intruders
  10549  m10511 guild 5 "The Red Menace", Sunken Hollow: hunt a Red Khezu; intruders Deviljho 30, Savage Deviljho 2,
         Gendrome 68 (4U weights; 4U's emName calls em 43 "Deviljho" too), 30 % from minute 8, the first check 30 %;
         subquest wound his head
  10550  m10516 guild 5 "Electrifying Encounter", Frozen Seaway: hunt a Khezu and a Red Khezu (he comes second: spawn
         byte +0xC 1); subquest deliver a Large Wyvern Tear
  11256  m10823 guild 8 = G1 "Hunter In Green and Red", Sunken Hollow: hunt a Rathian and a Red Khezu (both at the
         start); subquest deliver a Large Wyvern Tear
  11259  m10836 guild G1 "La Vie en Rose", Frozen Seaway: hunt a Red Khezu; intruders Tetsucabra 40, Tidal Najarala 40,
         Apex Rajang 20, 30 % from minute 10, the first check 10 %; subquest wound his head
  Left out: m10512 (guild 5, with Pink Rathian: no GU monster, not ported).
Placement (README: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species, C over
both games' quest lists): 4U Khezu's High Rank caravan quest m00802 is caravan 8 (4U caravan 7 up is High Rank: m00702 /
m00708 rows 28 / 46, m00609 18 / 19) and GU's High Rank village Khezu quests (q805 / q823 / q831) are village 8 -> 842
on village 8; 4U Khezu's lowest High Rank guild hunt m10516 is guild 5 (m10504, a guild 5 Harvest Tour, has him as its
intruder) and GU's lowest High Rank hub Khezu quests (his hunt q10515, q10514, q10541) hub 5 -> 10549 /
10550 on hub 5; 4U Khezu's lowest G quest m10835 is G1 and GU's lowest G Khezu quests (q11207 / q11208 / q11236) hub G2
-> 11256 / 11259 on hub G2 (their 112NN IDs: G2 by the ID too). 10549 / 11256 run on the Sunken Hollow map (stage
alias 13, package.toml requires maps/sunken_hollow), 842 / 10550 / 11259 on GU's Frozen Seaway (stage 14, 4U's
geometry: S, Stygian's notes/quests.md 2).

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board and star and the same kind, board 10, not urgent,
               no Hyper record: stars / rank bytes, entry level +0x1A, start area, flags, money, small-monster rows
               (+0xA5..), questPlus, GMD unk word. Among several, the one whose fee is 4U's:
                 842    q838 (village 8 two-target hunt, rule 1; fee / reward 800 / 7500 = m00810's own), re-staged 6 ->
                        14 (GU has no village 8 two-target hunt on the Frozen Seaway)
                 10549  q10511 (hub 5 hunt on stage 13 with three intruder slots; fee 900 = m10511's)
                 10550  q10516 (hub 5, the Frozen Seaway, two bosses with the second in round 1, as m10516's; GU's hub 5
                        two-boss hunts all hunt two of one species: its one objective becomes two, rule 1, below)
                 11256  q11229 (GU's only G2 hunt of two different targets, rule 1), re-staged 1 -> 13
                 11259  q11236 (GU's own G2 Khezu hunt, three intruder slots; fee 1200 = m10836's), re-staged 7 -> 14
  Money        the nine money words (+0x31 fee .. +0x51 sub HRP): the template's, unless they would turn 4U's order of
               his quests' pay around. Then (QUESTS money) all nine come from GU's closest quest of the same kind (type,
               board, star, rank tier, board family; no Hyper record), its subquest of the same kind too (asserted),
               so its sub money comes with it: 10550's template q10516 (two Lagombi) pays 600 / 6000, under his single
               hunt 10549's 900 / 8100, while 4U pays the double hunt more (m10516 1200 / 11400, m10511 900 / 8400).
               10550 takes q10525's 1000 / 9900 (sub 2700 / 270 / 60): hub 5, board 10, two Malfestio with the second
               in round 1 (setEmMain +8 = 1, as q10516's), the same "deliver 1 Large Wyvern Tear" subquest. GU's other
               hub 5 quests of two bosses are hunts of two at once that pay 400 .. 800 on smaller boards, or two-monster
               quests (type 5, both in round 0) that pay 1400 .. 1700 without this subquest (C, scratch hub5_money.py /
               rounds.py over GU's hub 5 quests).
  Boss records the role's record in a GU quest (restore, HP / attack / other rows, byte 7 difficulty: QUESTS roles), the
               species' size table / stamina bytes 9 / 10 (species_bytes: the most common over GU's records of the
               species on the same board family and rank tier; Red Khezu takes Khezu's) and 4U's size % (4U 0 -> 100,
               G). Every 4U row here is 4U's standard row of its kind (scratch rows4u.py): caravan 8 two-boss 27 / 22
               by slot (m00808 the same), guild 5 one-boss 37 (m10518 / m10519 / m10520 / m10524) and two-boss 24 / 24
               (m10512 / m10523), G1 one-boss 60 / 100 / 82 and two-boss 42 / 100 / 56 (m10802 / m10813 / m10817 ..).
               So each takes GU's standard record of that kind at its star:
                 842    both q838's (21 / 46 / 15, byte 7 0: every non-bird two-target record of GU's village 8 hunts,
                        q834 / q838 / q839; GU gives its 23 to the bird wyverns, q829 / q840, by species, S). 4U's
                        27 / 22 split by slot has no GU form (GU splits by species): a DEVIATION, logged.
                 10549  Red Khezu = q10515's Khezu (GU's own hub 5 Khezu hunt: 34 / 46 / 55, byte 7 2); intruders GU's
                        hub records of the species as intruders: Deviljho q10515 slot 4 (40 / 72 / 56 = m10511's own
                        block 2), Savage Deviljho q10610 slot 4 (hub 6: GU has none at hub 5; 41 / 74 / 56 = m10511's own
                        block 3), Gendrome q10510 slot 3 (29 / 46 / 51)
                 10550  both q10516's second record (27 / 47 / 51, byte 7 0, restore 1; its first holds restore 0)
                 11256  both q11229's first (59 / 89 / 85, byte 7 0; its second 61 / 89 / 92 is GU's Great Maccao row)
                 11259  Red Khezu = q11236's Khezu (67 / 86 / 85, byte 7 2); Tetsucabra q11235 slot 2 and Najarala q11205
                        slot 4 (both 56 / 86 / 85, GU's G2 intruder row of both)
  Names        Red Khezu = the stand-in Khezu (allocations.toml standin_id 0x3), swapped to 0x103 at spawn by
               module/main.c. 10550 holds a real Khezu: there he is named by Velocidrome 0x0e (allocations.toml
               standin_alt; GU has no second ID of the Khezu class, C: registry pairs 0x1597ea4; the choice is argued
               there and in notes/quests.md). Tidal Najarala (4U em 93, ported) = a guest of 11259 named by her
               stand-in Najarala 0x44 (allocations.toml tidal_najarala guest_in): swapped to her 0x144 while her
               package is installed (module/main.c standin_swap). GU's Najarala has no area data for the Frozen
               Seaway (C: no GU quest holds Najarala on stage 14; her package brings map 14 for her only,
               monsters/tidal_najarala/tools/routes_em068_01.py), so without her package her slot is left out of GU's
               roll (her guest_no_standin, module/main.c port_intruder_strip) and the Tetsucabra takes its share; the
               quest file is the same either way. Every other partner
               is GU's own monster by English name (tour4u.gu_ems; 4U em 43 = Savage Deviljho 0x52b, NAME_4U).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them. +0xCF..+0xD1 = each slot's requirement (C, GU's roll 0x3ab588: slot i takes part only
               when the u16 table 0x162a73c at that byte is not above the u16 +0x554 of the object 0x275a30 returns,
               a value of the hunter's progress, G; a skipped slot's share goes to the others by the roll's scaling;
               GU gives its Deviljho slots 4 at hub 5 and 10 at G2, Savage Deviljho 5 / 14, Rajang 10): 0 here (entry
               0 of the table is 0: always), as tour4u and the earlier ports, and as 4U, whose pick 0x69e0cc walks
               the weights only (S: no other test in it). Apex Rajang (4U em 112: emName "Rajang", but
               its arc is em019's files plus extra effects, the Apex pattern of em119 / em120 on em099 / em093, S) is
               no GU monster and not ported: left out, the other weights scaled to 100 (Tetsucabra 50, Tidal Najarala
               50; Black Diablos' rule), a DEVIATION (logged).
  Subquest     4U 0x204 {em, part 2} (4U's text: the head, C) -> GU type 8 {spawn ID, code 1}: Lagombi's head = code 1
               (C: GU q321 / q11108 "wound Lagombi's head"); Khezu's head = code 1 (C: a code's decimal digits are
               break groups, GU 0x3a6f54 (the Gogmazios / Dalamadur builders); GU's code 2 = his body, q805 /
               q10215, and code 12 = head and body, q10660 / q11331, so group 1 = the head; GU has no plain Khezu
               head subquest itself). 4U 2 {item 826 Large Wyvern Tear, 1}
               -> GU type 5 {2129, 1}. Sub money (+0x3D reward, +0x49 academy, +0x51 HRP): the money quest's (the
               template, or Money's quest) where its subquest is of the same kind (10549; 10550 q10525's, with its
               money: 2700 / 270 / 60), else (sub_money) GU's quest of the star with that subquest: 842 q804 (village
               8, Frozen Seaway, wound: 1800 / 180 / 30), 11256 q11206 (G2, the same delivery: 2700 / 270 / 60), 11259
               q11207 (G2, Frozen Seaway, wound: 3300 / 330 / 60).
  Supply box   village: the 4U quest's (quest4u.supp_4u) with one Map at the start (map_only_start), as the earlier
               ports' village quests. Hub: a GU hub box of the same star, rank, objective type and stage (supp_tpl) with
               its delivery groups (+0x58): 4 Maps, Hot Drinks on the Frozen Seaway (10549 q10511, 10550 q10516, 11256
               q11209, 11259 q11207).
  Rewards      his own materials (items_em003_01.py, appended IDs) and the other 4U items as its OTHER_4U_GU, else by
               English name (REWARD_SUBST for the 4U items GU names otherwise); a 4U item GU lacks is left out, logged.
               Reward slots 3 / 4 = GU's empty row rem_000000.
  Gate         842 (village): its GU monster met once (tools/quest_gates.py: Lagombi's intro cutscene, GU q321). Hub
               quests none (the user's rule, 2026-11-10).
  Frenzy       m10836's intruders' spawn byte +0xF 1 (Tetsucabra, Tidal Najarala): GU has no frenzy, left out (logged).
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw in degrees, +0x14 x / y / z) = its 4U spawn record's area
               (+9), position (+0x10) and yaw (+0x20, 16-bit: tour4u.boss_angles_4u -> degrees; GU's own boss sets
               hold degrees, -179..289 over its 1619, C). Until 2026-11-30 the targets took spawns_4u's fourth float
               (+0x1C, 0 in every 4U boss record) as the yaw, so all faced 0; the intruders' were right (tour4u). 4U
               spawns a boss at its record's area and point (C: 0x91e360 reads area, position and angle from it,
               spawn type +0xA 0 in every record here, no random area); GU at its setEmMain's (S: a start boss by
               its spawn entry at the creation 0x5fa14, a later one, spawn kind 1 / 5, by the reset 0xb8c54's entry
               case and then the class's slot 137, where GU Khezu's d1360c puts its own fixed point on stages 7 / 14:
               10550's second round; module/em003_01.c point 6 keeps the spawn for him, and in his quests for GU's
               Khezu should it enter). The other classes here read no stage there or not 13 / 14 (Rathian 1 / 7,
               Seltas 15; scratch rk/t1/entry137.py). Rounds: GU's mRoundNo (setEmMain +8) = the rank of 4U's
               (list, +0xC): 10550's Red Khezu round 1 (4U +0xC 1); when 4U spawns its +0xC 1 boss is not traced
               (S: after the first, as GU).
  setEmMain    b_mSSemNNN_VV with VV = 70 + 5 k + slot, one content per name over this builder's quests AND every other
               package's built quest arcs (other_sets: asserted, so a later builder on the same stage and em fails here
               or there instead of sharing a name; GU's own names on these stages stay below 60, C).
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/red_khezu
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em003_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402  the Desert Seltas' readers (4U quest files, GU records, small monsters)
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U  # noqa: E402
from romfs import RomFS             # noqa: E402

NAME = 'red_khezu'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x103; Khezu 0x3, swapped at spawn
ALT, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]   # Velocidrome 0x0e where a real Khezu is
EM_4U, KHEZU = 37, 0x3
STAGE_GU = {2: ALLOC['stage_alias'][0], 4: 14}   # 4U Sunken Hollow -> its alias (13), Frozen Seaway -> GU's 14
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: his cell (module/icons.c; 4U +0xE8 = 39)
ICON_GU = {0x3d: 10516, 0x3: 10515, 0x1: 10508}   # GU quests whose first boss is that monster: its board icon (C)
INTRUDER_ICON = 106                 # GU's board icon of intruders (C: q10511 / q11236 [main, 106])
INTRUDER_SLOTS = tour4u.INTRUDER_SLOTS
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
NAME_4U = {43: 'Savage Deviljho', 112: 'Apex Rajang'}   # 4U emName names both like their base ("Deviljho", "Rajang")
NO_GU = {112}                       # 4U intruders with no GU or ported monster: left out (docstring: Intruders)
GUEST = {93: 'tidal_najarala'}      # 4U ems of another port, named by its standin_id (allocations.toml guest_in)
GATE_SKIP = {0x52b}                 # Savage Deviljho: never a gate condition (Blue Yian Kut-Ku's rule; hub quests have
                                    # no gate anyway)
LARGE_WYVERN_TEAR = (826, 2129)     # 4U / GU item (items_em003_01 OTHER_4U_GU, C by English name)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
REWARD_SUBST = {}                   # 4U reward items GU names otherwise (none in his rows: every other one goes by name)
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template (tpl_stage: its stage when re-staged); star /
# tier = GU star / rank tier (+0x12 / +0x13); roles = per boss in spawn order (GU quest, slot, the GU em that record
# holds) whose record gives restore / rows / byte 7; intruders = the same per kept 4U intruder em; sub = ('break', 4U em,
# 4U part, GU code) | ('deliver', 4U item); money = the GU quest whose nine money words it takes instead of the
# template's (docstring: Money); sub_money = the GU quest whose sub money it takes where the money quest's subquest is
# of another kind; supp_tpl = the GU hub quest whose box it takes (hub only); gate = the village rule (QGAT)
QUESTS = [
    dict(k=0, num=810, tpl=838, tpl_stage=6, star=8, tier=3, roles=[(838, 0, 0x4f), (838, 1, 0x42)],
         sub=('break', 47, 2, 1), sub_money=804, gate=True),
    dict(k=1, num=10511, tpl=10511, star=5, tier=3, roles=[(10515, 0, 0x3)],
         intruders={42: (10515, 4, 0x2b), 43: (10610, 4, 0x52b), 13: (10510, 3, 0xf)},
         sub=('break', 37, 2, 1), supp_tpl=10511, gate=False),
    dict(k=2, num=10516, tpl=10516, star=5, tier=3, roles=[(10516, 1, 0x3d), (10516, 1, 0x3d)],
         sub=('deliver', 826), money=10525, supp_tpl=10516, gate=False),
    dict(k=3, num=10823, tpl=11229, tpl_stage=1, star=12, tier=5, roles=[(11229, 0, 0x3e), (11229, 0, 0x3e)],
         sub=('deliver', 826), sub_money=11206, supp_tpl=11209, gate=False),
    dict(k=4, num=10836, tpl=11236, tpl_stage=7, star=12, tier=5, roles=[(11236, 0, 0x3)],
         intruders={21: (11235, 2, 0x42), 93: (11205, 4, 0x44)},
         sub=('break', 37, 2, 1), sub_money=11207, supp_tpl=11207, gate=False),
]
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
        return (ALT if qid in ALT_QUESTS else BOSS_ID), EM_ID
    if em in GUEST:                        # another port's monster: its stand-in (the core swaps it while installed)
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['standin_id']
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    # a GU boss must not hold the ID that names him in this quest (the core would swap it to him too)
    assert gid != (ALT if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with his stand-in ID')
    return gid, gid


def set_name(stage, gid, k, slot):
    """setEmMain names: b_mSSemNNN_VV with VV = 70 + 5 k + slot (docstring: setEmMain)"""
    assert k < 6 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 70 + 5 * k + slot)


def other_sets():
    """{setEmMain path: {data, ...}} of every other package's built quest arcs (monsters/*/romfs, maps/*/romfs)"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    return out


def gu_icon(R, gid):
    d = DS.quest_data(R, ICON_GU[gid])
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', ICON_GU[gid])
    return d[0xD6]


def build(R, ems, gu_item, names, zmap, others, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']) == ('supp_tpl' not in spec), (qid, 'the village quest has the gate and the 4U box')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    angs = tour4u.boss_angles_4u(q4)       # docstring: Spawns (the yaw at +0x20; spawns_4u's fourth float is 0)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 and not b['frenzy'] for b in bosses) and \
        EM_4U in [b['em'] for b in bosses] and len({s[4] for s in sp}) == 1, (m4, sp)   # no frenzy, one spawn list (C)
    # intruders (tools/tour4u.py readers): weights, 4U's chance / minute / first check; NO_GU ones dropped, the others'
    # weights scaled to 100; entry i of 4U's list has stat block 2 + i (C: m10511 / m10836 blocks 2..4, the Berserk
    # Tetsucabra builder's m10803 / m10917)
    intr, dropped = [], []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        for i, (w, em, area, pos, ang) in enumerate(tour4u.intruders_4u(q4)):
            if not w: continue
            (dropped if em in NO_GU else intr).append((w, em, area, pos, ang, 2 + i))
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    if intr:
        tot = sum(w for w, *_ in intr)
        weights = [round(100 * w / tot) for w, *_ in intr]
        weights[0] += 100 - sum(weights)
        assert len(intr) <= len(INTRUDER_SLOTS) and len(bosses) <= INTRUDER_SLOTS[0], (m4, intr)
        for (w, em, area, pos, ang, block), slot, gw in zip(intr, INTRUDER_SLOTS, weights):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=0, block=block, slot=slot,
                               role=spec['intruders'][em], weight=gw, weight4=w))
    frenzy_intr = intruder_frenzy(q4)
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], 0) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (the Desert Seltas' rule)
    # objectives: hunt (1) each 4U target by its spawn ID; two targets: rule 1, both (GU's q838 / q11229). 4U +0xA0 = 3
    # on every hunt here (8 = hunt all, the earlier builders)
    assert q4[0xA0] == 3 and all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
    assert sorted(e for _, e, _ in objs) == sorted(b['em'] for b in bosses if 'weight' not in b), (m4, objs)
    qd[0x1D] = len(objs) - 1
    qd[0x1F:0x29] = bytes(10)
    for i, (t, e, n) in enumerate(objs):
        struct.pack_into('<BHH', qd, 0x1F + 5 * i, 1, gu_of(e, qid, ems)[1], n)
    # subquest
    sub = spec['sub']
    if sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    else:
        assert sub[0] == 'deliver' and sub4[:2] == (2, sub[1]) and sub[1] == LARGE_WYVERN_TEAR[0], (m4, sub4)
        item = gu_item(sub[1])
        assert item == LARGE_WYVERN_TEAR[1], (m4, item)
        struct.pack_into('<BHH', qd, 0x29, 5, item, sub4[2])
    money_q = spec.get('money', tpl_id)    # the money quest (docstring: Money)
    if money_q != tpl_id:                  # every money word of GU's closest quest of the same kind
        mq = DS.quest_data(R, money_q)
        assert (mq[0x10], mq[0x11], mq[0x12], mq[0x13]) == (qd[0x10], qd[0x11], qd[0x12], qd[0x13]) and \
            (money_q < 10000) == village, ('money quest of another type / board / star / rank', money_q)
        assert len([r for r in DS.boss_records(mq) if r[0]]) == len([b for b in bosses if 'weight' not in b]), (
            'money quest with another boss count', money_q)
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('money of a Hyper quest', money_q)
        assert mq[0x29] == qd[0x29] and (qd[0x29] != 5 or mq[0x2A:0x2E] == qd[0x2A:0x2E]), (
            'money quest with another subquest', money_q)
        qd[0x31:0x55] = mq[0x31:0x55]
        tsub = mq[0x29]
    else:
        tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
    if tsub == qd[0x29]:
        assert 'sub_money' not in spec, (money_q, 'the money quest has this kind of subquest: its own sub money')
        sub_money = 'the template\'s' if money_q == tpl_id else 'GU q%d\'s' % money_q
    else:                                  # the sub money of a GU quest of this star with this kind of subquest
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], qd[0x13], qd[0x29]) and \
            (spec['sub_money'] < 10000) == village, ('sub money quest of another star / rank / kind', spec['sub_money'])
        assert qd[0x29] != 5 or mq[0x2A:0x2E] == qd[0x2A:0x2E], ('sub money quest delivers something else',)
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
    if village:                            # the 4U box with one Map at the start (GU's village boxes)
        supp, groups = quest4u.supp_4u(q4, text_4u('eng')[0], names)
        qd[0x58:0x60] = groups or bytes(8)
        supp = DS.map_only_start(supp, names['Map'][0], m4)
        box = 'the 4U box, one Map at the start'
    else:                                  # a GU hub box (4 players) with its delivery groups (Black Diablos' rule)
        st_id = spec['supp_tpl']
        st = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % st_id))
        supp = st['quest\\supp\\' + DS.link_names(st, st_id)[1][13]][1]
        sq = st['loc\\quest\\questData\\questData_%07d' % st_id][1]
        assert (sq[0x12], sq[0x13], sq[0x1F], sq[0x14]) == (qd[0x12], qd[0x13], qd[0x1F], stage), (
            'supp_tpl of another star / rank / objective type / map', st_id)
        qd[0x58:0x60] = sq[0x58:0x60]
        box = 'GU q%d' % st_id

    # --- boss records: the role's record (restore, rows, byte 7), the species' bytes 9 / 10, 4U's size %
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, KHEZU if b['em'] == EM_4U else spawn, not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size, f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d (4U %d)' % (b['weight'], b['weight4']) if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        chance, minute, start = tour4u.intrude_4u(q4)
        ws = [b['weight'] for b in bosses if 'weight' in b]
        assert sum(ws) == 100, ws
        qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
        flags |= INTRUDER_FLAG
    else:
        assert not dropped, m4
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    icons = []
    for b in bosses:                       # the bosses' icons in spawn order, one intruder icon (4U +0xE8 likewise)
        if 'weight' in b:
            if INTRUDER_ICON not in icons: icons.append(INTRUDER_ICON)
        else:
            icons.append(ICON if b['em'] == EM_4U else gu_icon(R, gu_of(b['em'], qid, ems)[1]))
    qd[0xD6:0xDB] = bytes((icons + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain, 4U's area, position, yaw, the round
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])     # 16-bit angle -> GU's degrees (docstring: Spawns)
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another package\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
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
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    hp4 = [DS.stats_block(q4, b['block'])[1] for b in bosses if 'weight' not in b]   # 4U HP rows of the targets
    print('quest %d = 4U %s (tpl q%d): star %d class %d stage %d, %d min, hunt %s rule %d, money q%d\'s %s, sub %s '
          '(money %s); box %s; '
          'bosses %s; icons %s; small monsters %d%s%s%s%s%s; gate %s; "%s"' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], stage, qd[0x16], qd[0x1F:0x29].hex(' '), qd[0x1D], money_q,
              list(struct.unpack_from('<9I', qd, 0x31)), qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '',
              '; 4U intruders with no GU monster LEFT OUT (deviation): %s' % [(w, NAME_4U.get(e, names4[e]))
                                                                             for w, e, *_ in dropped] if dropped else '',
              '; 4U frenzy of %s DROPPED (deviation)' % ', '.join(frenzy_intr) if frenzy_intr else '',
              '; 4U HP rows %s by slot, GU one row for both (deviation)' % hp4 if len(set(hp4)) > 1 else '',
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)', t4['eng'][0]))
    return qid, conds


def intruder_frenzy(q4):
    """names of the 4U intruders (weight > 0, kept or not) whose spawn byte +0xF is set (frenzy; GU has none)"""
    o, out = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0], []
    names4 = msg4u('eng')['emName']
    while o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        w, em = struct.unpack_from('<II', q4, o)
        if w and em not in NO_GU and q4[o + 4 + 0xF]:
            out.append('%s %d' % (NAME_4U.get(em, names4[em]), q4[o + 4 + 0xF]))
        o += 0x2C
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em003_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em003_01.ITEMS_4U)}
    ours.update(items_em003_01.OTHER_4U_GU)
    ours.update(REWARD_SUBST)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em003_01.ITEMS_4U[0]) == ALLOC['items'][0]
    assert ours[LARGE_WYVERN_TEAR[0]] == LARGE_WYVERN_TEAR[1]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    others = other_sets()
    gates = {}
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c = build(R, ems, gu_item, names, zmap, others, a.out, spec, a.hp_table)
            if c: gates[q] = c
    if a.only is None:                     # QGAT records only for gated (village) quests
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
